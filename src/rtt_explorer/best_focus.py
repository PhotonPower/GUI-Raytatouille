"""Best focus of a ray bundle: the plane z with the smallest RMS spot radius (pure geometry, no library).

Every ray is a straight line in the image space. A ray with position ``p`` and unit direction ``d``
meets the plane ``z`` at ``p_xy + (z - p_z) d_xy / d_z``; this is linear in ``z``:
``a + z m`` with ``a = p_xy - p_z m`` and ``m = d_xy / d_z``. The mean square distance of the points
from their weighted centroid is therefore a parabola in ``z``, and its minimum has the closed form

    z* = - sum w (a - a_bar) . (m - m_bar) / sum w |m - m_bar|^2

(``_bar``: weighted mean). No search over a grid of focus shifts is needed, and the result does not
depend on where along its line a ray is given. The spot is measured about its centroid, so a lateral
shift of the whole bundle (a tilted chief ray) is not counted as defocus.

This is the geometric best focus (smallest RMS spot radius). It is an approximation of the diffraction
focus: it ignores the wave nature and the Strehl ratio (Rayleigh and Marechal), see docs/bedienung.md.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# The planes are planes of constant z. A bundle whose mean direction is more than 60 degrees away from the
# z axis (folded system, tilted image space) is refused instead of giving a wrong number.
_MIN_MEAN_DZ = 0.5


@dataclass(frozen=True)
class BestFocus:
    """Best focus of a bundle: ``z`` in mm (same coordinates as the positions), ``rms`` the RMS spot
    radius there in mm, ``sign`` +1 if the bundle propagates towards +z and -1 towards -z."""

    z: float
    rms: float
    sign: float


def _prepare(pos: np.ndarray, direction: np.ndarray, weight: np.ndarray | None):
    pos = np.asarray(pos, dtype=float).reshape(-1, 3)
    direction = np.asarray(direction, dtype=float).reshape(-1, 3)
    w = np.ones(len(pos)) if weight is None else np.asarray(weight, dtype=float).reshape(-1)
    keep = w > 0.0
    pos, direction, w = pos[keep], direction[keep], w[keep]
    if len(pos) < 2:
        raise ValueError("Best-Fokus: weniger als zwei Strahlen erreichen die Bildfläche.")
    mean_dz = float(np.average(direction[:, 2], weights=w))
    if abs(mean_dz) < _MIN_MEAN_DZ:
        raise ValueError("Best-Fokus: Das Bündel läuft nicht entlang der z-Achse (gefaltetes oder gekipptes "
                         "System); die Ebenen konstanten z passen nicht.")
    sign = 1.0 if mean_dz > 0 else -1.0
    slope = direction[:, :2] / direction[:, 2:3]
    intercept = pos[:, :2] - pos[:, 2:3] * slope
    return intercept, slope, w, sign


def best_focus(pos: np.ndarray, direction: np.ndarray, weight: np.ndarray | None = None) -> BestFocus:
    """Plane z of the smallest RMS spot radius of rays with positions ``pos`` (N, 3) and unit directions
    ``direction`` (N, 3); rays with weight 0 are ignored. ``ValueError`` with a message if there is no
    best focus (fewer than two rays, parallel rays, a bundle not along z)."""
    a, m, w, sign = _prepare(pos, direction, weight)
    total = w.sum()
    da = a - np.average(a, axis=0, weights=w)
    dm = m - np.average(m, axis=0, weights=w)
    denominator = float((w * (dm * dm).sum(axis=1)).sum() / total)
    if denominator <= 1e-24:
        raise ValueError("Best-Fokus: Die Strahlen sind parallel, es gibt keinen Fokus.")
    z = -float((w * (da * dm).sum(axis=1)).sum() / total) / denominator
    return BestFocus(z=z, rms=_rms(a, m, w, z), sign=sign)


def rms_at(pos: np.ndarray, direction: np.ndarray, z: float, weight: np.ndarray | None = None) -> float:
    """RMS spot radius (about the centroid, mm) in the plane ``z``."""
    a, m, w, _ = _prepare(pos, direction, weight)
    return _rms(a, m, w, z)


def _rms(a: np.ndarray, m: np.ndarray, w: np.ndarray, z: float) -> float:
    xy = a + z * m
    d = xy - np.average(xy, axis=0, weights=w)
    return float(np.sqrt(np.average((d * d).sum(axis=1), weights=w)))
