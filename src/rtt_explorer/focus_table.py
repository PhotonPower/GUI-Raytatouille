"""Table of the foci per wavelength for the view "Farbfehler" (pure, no Streamlit, no library)."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd


def focus_table(wavelength_um: Sequence[float], paraxial_z: Sequence[float], real_z: Sequence[float],
                best_z: Sequence[float], best_rms_mm: Sequence[float], reference: int, sign: float) -> pd.DataFrame:
    """One row per wavelength: paraxial focus, focus of the real zone ray, best focus (z in mm, global),
    RMS spot radius in the best focus (µm) and the best focus relative to the wavelength at position
    ``reference`` in µm, counted along the propagation (``sign`` = +1 towards +z, -1 towards -z)."""
    best = np.asarray(best_z, dtype=float)
    return pd.DataFrame({
        "Wellenlänge (µm)": list(wavelength_um),
        "Fokus paraxial (mm)": list(paraxial_z),
        "Fokus real (mm)": list(real_z),
        "Bestfokus geometrisch (mm)": list(best),
        "RMS-Spot (µm)": list(1000.0 * np.asarray(best_rms_mm, dtype=float)),
        "Bestfokus geometrisch − Referenz (µm)": list(1000.0 * sign * (best - best[reference])),
    })


def add_wavefront_columns(table: pd.DataFrame, found: Sequence, reference: int) -> pd.DataFrame:
    """``table`` plus the wavefront best focus per wavelength (``found``: objects with ``dz``, ``z``, ``sigma``,
    ``strehl``, ``dz_min_rms``, ``sigma_min_rms``; ``None`` = not available, shown as NaN).

    Z4 = 0 columns: z of the image plane (mm), its distance to the reference wavelength (µm, difference of the
    focus shifts ``dz``), the RMS wavefront error (waves) and the Strehl ratio there. If any entry carries
    variant B (``dz_min_rms``), two columns for the plane of the smallest RMS wavefront error follow."""
    nan = float("nan")

    def value(x):
        return nan if x is None else x

    def relative(attribute: str) -> list[float]:
        ref = getattr(found[reference], attribute)
        return [nan if ref is None or getattr(f, attribute) is None else 1000.0 * (getattr(f, attribute) - ref)
                for f in found]

    out = table.copy()
    out["Bestfokus Wellenfront Z4=0 (mm)"] = [value(f.z) for f in found]
    out["Wellenfront − Referenz (µm)"] = relative("dz")
    out["RMS-Wellenfront (λ)"] = [value(f.sigma) for f in found]
    out["Strehl im Wellenfront-Bestfokus"] = [value(f.strehl) for f in found]
    if any(f.dz_min_rms is not None for f in found):
        out["Bestfokus Wellenfront min. RMS (mm)"] = [
            nan if f.z is None or f.dz_min_rms is None else f.z - f.dz + f.dz_min_rms for f in found]
        out["Min. RMS − Referenz (µm)"] = relative("dz_min_rms")
    return out
