"""Rays for the best focus: trace a hexapolar bundle per wavelength to the image surface (library)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import raytatouille as rt

from .best_focus import best_focus
from .detector_rays import _path_events


@dataclass(frozen=True)
class WavelengthFocus:
    """Best focus of one wavelength: ``wavelength`` index, ``z`` in mm (global), ``rms`` the RMS spot
    radius there in mm, ``sign`` the propagation direction along z (+1 / -1), ``arrived`` and
    ``launched`` the rays that reached the image surface and that were started."""

    wavelength: int
    z: float
    rms: float
    sign: float
    arrived: int
    launched: int


def collect_rays(comp, path: str, field: int, wavelength: int, rings: int, aiming=None):
    """Trace the hexapolar bundle (``rings`` rings) of ``field`` at ``wavelength`` and return position
    (N, 3), unit direction (N, 3) and weight (N) of the rays that arrived at the image surface, as
    global coordinates on that surface. ``ValueError`` with a message if no ray arrived."""
    aiming = rt.trace.Aiming.REAL if aiming is None else aiming
    rays = rt.trace.make_rays(comp, rt.trace.HexapolarPupil(rings=rings), path=path, fields=[field],
                              wavelength=wavelength, aiming=aiming)
    image = _path_events(comp, path, field, wavelength, aiming)[-1]
    rt.trace.trace(comp, rays, path=path)
    arrived = (np.asarray(rays.status) == int(rt.trace.RayStatus.ALIVE)) & (np.asarray(rays.last_surface) == image)
    if not arrived.any():
        raise ValueError("Kein Strahl erreicht die Bildfläche (Pfad „" + path + "“).")
    pos = np.column_stack([np.asarray(rays.pos_x), np.asarray(rays.pos_y), np.asarray(rays.pos_z)])[arrived]
    direction = np.column_stack([np.asarray(rays.dir_x), np.asarray(rays.dir_y), np.asarray(rays.dir_z)])[arrived]
    return pos, direction, np.asarray(rays.weight)[arrived].copy()


def focus_per_wavelength(comp, path: str, field: int, wavelengths, rings: int, aiming=None) -> list[WavelengthFocus]:
    """Best focus (smallest RMS spot radius, ``best_focus``) of ``field`` for each wavelength index."""
    found = []
    for w in wavelengths:
        pos, direction, weight = collect_rays(comp, path, field, int(w), rings, aiming)
        result = best_focus(pos, direction, weight)
        found.append(WavelengthFocus(int(w), result.z, result.rms, result.sign, len(pos), 1 + 3 * rings * (rings + 1)))
    return found
