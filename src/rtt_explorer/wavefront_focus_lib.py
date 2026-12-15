"""Best focus from the wavefront, computed with the library (no Streamlit).

Per wavelength and field: the shift ``dz`` of the image plane (mm, along the axis) at which the Zernike
defocus coefficient Z4 (Noll j = 4, index 3 of ``ZernikeFit.coefficients``) of the pupil function is zero,
the RMS wavefront error (``ZernikeFit.sigma``, waves, piston removed) and the Strehl ratio of the PSF
there; optionally variant B, the shift with the smallest RMS wavefront error near the Z4 zero.
The pupil function is evaluated with ``mapping_limit = 1`` (the check of the pupil mapping is switched
off; it would stop the analysis for a system that does not meet the sine condition, as a high-NA objective)."""

from __future__ import annotations

import inspect
import warnings
from dataclasses import dataclass

import numpy as np
import raytatouille as rt
from raytatouille import analysis as an

from .detector_rays import _path_events
from .wavefront_focus import find_zero, minimize_bounded

GRID = 64  # cells across the pupil for the wavefront and the fit
PSF_GRID = 128  # cells across the pupil for the Strehl ratio
TERMS = 37  # Noll terms of the fit
START_HALF_WIDTH = 0.01  # mm, first search interval of the Z4 zero (doubled up to MAX_HALF_WIDTH)
MAX_HALF_WIDTH = 0.1  # mm
MIN_RMS_WINDOW = 0.0003  # mm, window of variant B around the Z4 zero
Z4_INDEX = 3  # j = 4 at index j - 1


@dataclass(frozen=True)
class WavefrontFocus:
    """Wavefront best focus of one wavelength index.

    ``dz`` (mm) is the Z4 = 0 shift and ``z`` the global z of the image plane there; both ``None`` if Z4 has
    no zero within +-``MAX_HALF_WIDTH``. ``sigma`` (waves) and ``strehl`` belong to that plane. ``dz_min_rms``
    and ``sigma_min_rms`` are variant B (only if asked for)."""

    wavelength: int
    dz: float | None
    z: float | None
    sigma: float | None
    strehl: float | None
    dz_min_rms: float | None = None
    sigma_min_rms: float | None = None


def _accepted(func, **options):
    """The options the Python wrapper ``func`` has a parameter for (older libraries lack ``mapping_limit``)."""
    names = inspect.signature(func).parameters
    return {k: v for k, v in options.items() if k in names}


def image_plane_z(comp, path: str, field: int, wavelength: int) -> float:
    """Global z of the image surface (vertex) of ``path``."""
    image = _path_events(comp, path, field, wavelength, rt.trace.Aiming.REAL)[-1]
    return float(np.asarray(rt.layout.surfaces(comp)[image].translation)[2])


def wavefront_focus_per_wavelength(comp, path: str, field: int, wavelengths, variant_b: bool = False,
                                   aiming=None) -> list[WavefrontFocus]:
    """Wavefront best focus of ``field`` for each wavelength index (see the module text)."""
    aiming = rt.trace.Aiming.REAL if aiming is None else aiming
    pupil_options = _accepted(an.pupil_function, aiming=aiming, mapping_limit=1.0)
    psf_options = _accepted(an.psf, aiming=aiming, mapping_limit=1.0)

    def fit(w: int, dz: float):
        pupil = an.pupil_function(comp, path, field, w, grid=GRID, focus_shift=dz, **pupil_options)
        return an.zernike_fit(pupil, terms=TERMS)

    found = []
    with warnings.catch_warnings():
        # The pupil mapping warnings (switched off check) come with every call; the view says it once.
        warnings.simplefilter("ignore", rt.RaytatouilleWarning)
        for w in wavelengths:
            w = int(w)
            dz = find_zero(lambda s, w=w: float(fit(w, s).coefficients[Z4_INDEX]), START_HALF_WIDTH, MAX_HALF_WIDTH)
            if dz is None:
                found.append(WavefrontFocus(w, None, None, None, None))
                continue
            z = image_plane_z(comp, path, field, w) + dz
            strehl = float(an.psf(comp, path, field, wavelengths=[w], grid=PSF_GRID, focus_shift=dz,
                                  **psf_options).strehl)
            dz_b = sigma_b = None
            if variant_b:
                dz_b = minimize_bounded(lambda s, w=w: float(fit(w, s).sigma), dz - MIN_RMS_WINDOW,
                                        dz + MIN_RMS_WINDOW, xatol=1e-7)
                sigma_b = float(fit(w, dz_b).sigma)
            found.append(WavefrontFocus(w, dz, z, float(fit(w, dz).sigma), strehl, dz_b, sigma_b))
    return found
