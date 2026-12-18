"""Best focus per wavelength from rays traced with the library (reference achromat)."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.library


@pytest.fixture(scope="module")
def achromat(rtt_repo):
    import raytatouille as rt

    path = rtt_repo / "tests" / "reference" / "m2" / "achromat.rtt.json"
    library = rt.MaterialLibrary()
    library.add_catalog_text((rtt_repo / "tests" / "catalogs" / "schott.agf").read_bytes(), "SCHOTT")
    return rt.compile(rt.System.from_json(path.read_text(encoding="utf-8")), library)


def test_best_focus_per_wavelength_lies_near_the_paraxial_focus_and_beats_it(achromat):
    from raytatouille import analysis as an

    from rtt_explorer.best_focus import rms_at
    from rtt_explorer.best_focus_rays import collect_rays, focus_per_wavelength

    comp = achromat
    lc = an.longitudinal_colour(comp, path="main")
    found = focus_per_wavelength(comp, "main", field=0, wavelengths=[0, 1, 2], rings=12)
    assert [f.wavelength for f in found] == [0, 1, 2]
    for f, paraxial_z in zip(found, lc.foci.paraxial_z):
        assert abs(f.z - paraxial_z) < 0.5  # mm; the achromat is slow, the spherical aberration small
        pos, direction, weight = collect_rays(comp, "main", field=0, wavelength=f.wavelength, rings=12)
        assert f.rms <= rms_at(pos, direction, paraxial_z, weight) + 1e-12
        assert f.rms == pytest.approx(rms_at(pos, direction, f.z, weight), rel=1e-9)


def test_best_focus_lies_between_the_paraxial_and_the_marginal_ray_focus(achromat):
    """Positive spherical aberration: the smallest spot is between the paraxial focus and the axis
    crossing of the marginal ray (zone 1). The same holds for the colour difference, so its sign
    and the order (first - second, along the propagation) are checked as well."""
    from raytatouille import analysis as an

    from rtt_explorer.best_focus_rays import focus_per_wavelength

    lc = an.longitudinal_colour(achromat, path="main", pair=(0, 2), zone=1.0)
    found = focus_per_wavelength(achromat, "main", field=0, wavelengths=[0, 1, 2], rings=12)
    for f, z_par, z_real in zip(found, lc.foci.paraxial_z, lc.foci.real_z):
        assert min(z_par, z_real) <= f.z <= max(z_par, z_real)
    best_difference = found[0].sign * (found[0].z - found[2].z)
    assert min(lc.paraxial, lc.real) <= best_difference <= max(lc.paraxial, lc.real)
