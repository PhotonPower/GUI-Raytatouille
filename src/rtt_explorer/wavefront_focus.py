"""Best focus from the wavefront: pure helpers (no Streamlit, no library).

The best focus of a wavelength is the shift ``dz`` of the image plane at which the Zernike defocus
coefficient Z4 (Noll) of the wavefront is zero (variant A), or at which the RMS wavefront error is
smallest (variant B). Tilt (Z2, Z3) and piston are not part of the condition. The library computes
the wavefront and the fit; this module only finds the zero and the minimum of a function of ``dz``.

``scipy`` is not a dependency of the explorer, so the root (Illinois variant of regula falsi, same
bracketing idea as ``scipy.optimize.brentq``) and the bounded minimum (golden section, as
``minimize_bounded`` of scipy for a unimodal function) are written out here.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence

# Marechal criterion: an RMS wavefront error of lambda / 14 (about 0.07 lambda) is the limit of a
# diffraction-limited system (Strehl about 0.8). Below it the geometric best focus (smallest RMS spot)
# is not meaningful, because the spot is dominated by the marginal zone and not by the wave optics.
MARECHAL_SIGMA = 0.07


def _illinois(f: Callable[[float], float], a: float, fa: float, b: float, fb: float, xtol: float) -> float:
    """Root of ``f`` in [a, b] with ``fa * fb < 0`` (regula falsi with the Illinois correction)."""
    side = 0
    c = a
    for _ in range(200):
        previous = c
        c = (a * fb - b * fa) / (fb - fa)
        fc = f(c)
        if fc == 0.0 or abs(c - previous) < xtol:
            return c
        if fc * fb > 0.0:  # the root is between a and c: replace b
            b, fb = c, fc
            if side == -1:
                fa *= 0.5
            side = -1
        else:
            a, fa = c, fc
            if side == 1:
                fb *= 0.5
            side = 1
    return c


def find_zero(f: Callable[[float], float], half_width: float, max_half_width: float = 0.1,
              xtol: float = 1e-9) -> float | None:
    """Zero of ``f`` in [-w, +w], starting with ``w = half_width`` and doubling ``w`` (at most
    ``max_half_width``) until ``f`` changes its sign; ``None`` if it does not. The arguments are
    focus shifts in mm. ``f`` is called once per new point, a nearly linear Z4(dz) needs only a few."""
    width = half_width
    while True:
        fa, fb = f(-width), f(width)
        if fa == 0.0:
            return -width
        if fb == 0.0:
            return width
        if fa * fb < 0.0:
            return _illinois(f, -width, fa, width, fb, xtol)
        if width >= max_half_width:
            return None
        width = min(2.0 * width, max_half_width)


def minimize_bounded(f: Callable[[float], float], lower: float, upper: float, xatol: float = 1e-7) -> float:
    """Minimum of the unimodal function ``f`` in [lower, upper] by golden-section search."""
    inv_phi = (math.sqrt(5.0) - 1.0) / 2.0
    a, b = lower, upper
    c, d = b - inv_phi * (b - a), a + inv_phi * (b - a)
    fc, fd = f(c), f(d)
    while abs(b - a) > xatol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - inv_phi * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + inv_phi * (b - a)
            fd = f(d)
    return 0.5 * (a + b)


def diffraction_limited(sigmas: Sequence[float | None]) -> bool:
    """True if every RMS wavefront error (waves) is known and below the Marechal limit ``MARECHAL_SIGMA``."""
    return bool(sigmas) and all(s is not None and s < MARECHAL_SIGMA for s in sigmas)


def aperture_reading_note(aperture: dict) -> str | None:
    """Warning text for an ``object_na`` aperture that is not read as ``real`` (None otherwise).

    The default reading is paraxial: the marginal ray then meets only a smaller real NA at a high NA
    (e.g. 0.88 instead of 0.95), and every focus position shifts (schema 0.8, ADR 0040)."""
    if aperture.get("type") != "object_na" or aperture.get("reading", "paraxial") == "real":
        return None
    return ("Die Apertur „object_na“ ist paraxial gelesen. Bei großer NA trifft der Pupillenrand dann nur eine "
            "kleinere reale NA, und alle Fokuslagen verschieben sich. Für die echte NA "
            "„reading“: „real“ setzen (ab Schema 0.8).")
