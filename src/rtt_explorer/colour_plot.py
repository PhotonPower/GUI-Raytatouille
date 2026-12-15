"""Plot of the foci per wavelength index (matplotlib only; no Streamlit, no library)."""

from __future__ import annotations


def draw_foci(ax, lc, best, wavefront, show_classic: bool = True, reference: int = 0) -> None:
    """Draw the foci (global z in mm) over the wavelength index into ``ax``.

    ``show_classic`` switches the three classic curves together: paraxial focus, focus of the real zone ray
    (both from ``lc.foci``) and the geometric best focus ``best`` (smallest RMS spot). The best focus from the
    wavefront (Z4 = 0, and variant B if present in ``wavefront``) is always drawn; wavelengths without one
    (``z`` is None) are left out. ``best`` and ``wavefront`` may be None.

    The z axis is the distance in µm to the paraxial focus of the wavelength at position ``reference``: the
    foci differ by micrometres at a z of many millimetres, which matplotlib would write as an offset."""
    foci = lc.foci
    origin = foci.paraxial_z[reference]

    def um(z):
        return [1000.0 * (v - origin) for v in z]

    if show_classic:
        ax.plot(um(foci.paraxial_z), foci.wavelength, "o-", label="paraxial")
        ax.plot(um(foci.real_z), foci.wavelength, "s-", label="real zone ray")
        if best is not None:
            ax.plot(um([b.z for b in best]), [b.wavelength for b in best], "^-", label="Best-Fokus (min. RMS-Spot)")
    if wavefront is not None:
        known = [f for f in wavefront if f.z is not None]
        ax.plot(um([f.z for f in known]), [f.wavelength for f in known], "D-", label="Best-Fokus Wellenfront (Z4=0)")
        known_b = [f for f in wavefront if f.dz_min_rms is not None and f.z is not None]
        if known_b:
            ax.plot(um([f.z - f.dz + f.dz_min_rms for f in known_b]), [f.wavelength for f in known_b], "v--",
                    label="Wellenfront (min. RMS)")
    ax.set_xlabel("Fokus z relativ zum paraxialen Fokus der Referenzwellenlänge / µm")
    ax.ticklabel_format(axis="x", useOffset=False)
    ax.set_ylabel("wavelength index")
    ax.set_title("Longitudinal colour")
    if ax.get_lines():
        ax.legend()
