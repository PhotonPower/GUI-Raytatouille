"""Wavefront best focus (Z4 = 0 and minimum RMS wavefront) for the Zeiss 100x/0.95 objective (DE 103 16 415).

The systems and the glass catalogue are not part of this repository. Folder of the systems:
``RTT_ZEISS_DIR`` (default ``~/Documents/Beispiele/OptikDesign/Objektiv100x095``), catalogue:
``RTT_ZEISS_AGF`` (default ``~/Documents/Beispiele/Glaskataloge/de10316415.agf``). Without them the tests
are skipped. Reference values: the task description of the feature (tolerance 0.005 um in the focus
positions, 0.01 in the Strehl ratio)."""

from __future__ import annotations

import os
import warnings
from pathlib import Path

import pytest

pytestmark = pytest.mark.library

SYSTEM_DIR = Path(os.environ.get("RTT_ZEISS_DIR", "~/Documents/Beispiele/OptikDesign/Objektiv100x095")).expanduser()
AGF = Path(os.environ.get("RTT_ZEISS_AGF", "~/Documents/Beispiele/Glaskataloge/de10316415.agf")).expanduser()
NEEDS_FILES = pytest.mark.skipif(not (SYSTEM_DIR.is_dir() and AGF.is_file()),
                                 reason="Zeiss-Objektiv und Glaskatalog nicht gefunden (RTT_ZEISS_DIR, RTT_ZEISS_AGF)")

IMAGE_Z = 170.0  # mm, image surface OBJ
FOCUS_TOL_UM = 0.005
STREHL_TOL = 0.01


def compile_system(name: str):
    import raytatouille as rt

    library = rt.MaterialLibrary()
    library.add_catalog_text(AGF.read_bytes(), "DE10316415")
    return rt.compile(rt.System.from_json((SYSTEM_DIR / name).read_text(encoding="utf-8")), library)


@pytest.fixture(scope="module")
def objective():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return compile_system("de10316415_objektiv_NA_real.rtt.json")


@pytest.fixture(scope="module")
def compact():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return compile_system("Zeiss_100x095_kompakte_Tubuslinse.rtt.json")


def focus(comp, variant_b: bool = False):
    from rtt_explorer.wavefront_focus_lib import wavefront_focus_per_wavelength

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return wavefront_focus_per_wavelength(comp, "main", field=0, wavelengths=[0, 1, 2, 3],
                                              variant_b=variant_b)


@NEEDS_FILES
def test_z4_zero_focus_and_strehl_of_the_objective_reproduce_the_reference_values(objective):
    found = focus(objective)
    dz_um = [1000 * f.dz for f in found]
    assert dz_um == pytest.approx([0.098, 0.034, 0.013, -0.042], abs=FOCUS_TOL_UM)
    assert [1000 * (f.dz - found[2].dz) for f in found] == pytest.approx([0.085, 0.021, 0.0, -0.055], abs=FOCUS_TOL_UM)
    assert [f.strehl for f in found] == pytest.approx([0.78, 0.99, 0.99, 0.98], abs=STREHL_TOL)
    for f in found:
        assert f.z == pytest.approx(IMAGE_Z + f.dz, abs=1e-9)
        assert f.sigma < 0.07  # diffraction limited there: the wavefront column is the meaningful one


@NEEDS_FILES
def test_the_strehl_ratio_in_the_geometric_best_focus_is_below_0_06(objective):
    """The geometric best focus (smallest RMS spot, z in mm) is a poor focus for this objective."""
    import raytatouille as rt
    from raytatouille import analysis as an

    for w, z in enumerate([169.9964, 169.9986, 169.9993, 169.9987]):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", rt.RaytatouilleWarning)
            strehl = an.psf(objective, field=0, wavelengths=[w], grid=128, focus_shift=z - IMAGE_Z,
                            mapping_limit=1.0).strehl
        assert strehl < 0.06


@NEEDS_FILES
def test_compact_tube_lens_z4_zero_matches_the_reference(compact):
    found = focus(compact)
    assert [1000 * (f.dz - found[2].dz) for f in found] == pytest.approx([-0.015, -0.033, 0.0, 0.002],
                                                                         abs=FOCUS_TOL_UM)


@NEEDS_FILES
def test_compact_tube_lens_minimum_rms_wavefront_matches_variant_b(compact):
    found = focus(compact, variant_b=True)
    assert [1000 * (f.dz_min_rms - found[2].dz_min_rms) for f in found] == pytest.approx(
        [-0.029, -0.033, 0.0, -0.006], abs=FOCUS_TOL_UM)
    for f in found:  # the minimum has no larger RMS wavefront error than the Z4 = 0 plane
        assert f.sigma_min_rms <= f.sigma + 1e-9
