"""Best focus of a ray bundle (minimum RMS spot radius): pure geometry against closed formulas."""

from __future__ import annotations

import numpy as np
import pytest

from rtt_explorer.best_focus import best_focus, rms_at


def ring(height: float, focus_z: float, n: int = 8, plane_z: float = 0.0):
    """``n`` rays on a circle of radius ``height`` in the plane ``plane_z``, all aimed at (0, 0, focus_z)."""
    phi = 2.0 * np.pi * np.arange(n) / n
    pos = np.column_stack([height * np.cos(phi), height * np.sin(phi), np.full(n, plane_z)])
    d = np.array([0.0, 0.0, focus_z]) - pos
    return pos, d / np.linalg.norm(d, axis=1, keepdims=True)


def test_rays_through_one_point_have_their_best_focus_there_with_zero_spot():
    pos, d = ring(5.0, 10.0)
    result = best_focus(pos, d)
    assert result.z == pytest.approx(10.0, abs=1e-9)
    assert result.rms == pytest.approx(0.0, abs=1e-9)


def test_best_focus_of_two_zones_matches_the_closed_formula():
    # Ring i meets the axis at f_i; at the plane z the radius is h_i (1 - z / f_i) (planes at z0 = 0).
    h1, f1, h2, f2 = 2.0, 10.0, 6.0, 9.0
    p1, d1 = ring(h1, f1)
    p2, d2 = ring(h2, f2)
    result = best_focus(np.vstack([p1, p2]), np.vstack([d1, d2]))
    z_expected = (h1**2 / f1 + h2**2 / f2) / (h1**2 / f1**2 + h2**2 / f2**2)
    assert result.z == pytest.approx(z_expected, rel=1e-9)
    assert z_expected < f1  # between the two axis crossings, nearer to the outer ring's
    assert z_expected > f2
    # RMS radius there: sqrt(mean r^2) with the same closed form.
    r2 = 0.5 * (h1**2 * (1 - z_expected / f1) ** 2 + h2**2 * (1 - z_expected / f2) ** 2)
    assert result.rms == pytest.approx(np.sqrt(r2), rel=1e-9)
    assert rms_at(np.vstack([p1, p2]), np.vstack([d1, d2]), z_expected) == pytest.approx(result.rms, rel=1e-9)


def test_the_found_focus_is_the_minimum_of_the_rms_radius():
    p1, d1 = ring(2.0, 10.0)
    p2, d2 = ring(6.0, 9.0)
    pos, d = np.vstack([p1, p2]), np.vstack([d1, d2])
    result = best_focus(pos, d)
    for dz in (-0.5, -0.01, 0.01, 0.5):
        assert rms_at(pos, d, result.z + dz) > result.rms


def test_it_does_not_matter_where_along_its_line_a_ray_is_given():
    """A curved image surface gives every ray another start plane; the result must stay the same."""
    p1, d1 = ring(2.0, 10.0)
    p2, d2 = ring(6.0, 9.0)
    pos, d = np.vstack([p1, p2]), np.vstack([d1, d2])
    moved = pos + d * np.linspace(-3.0, 4.0, len(pos))[:, None]
    assert best_focus(moved, d).z == pytest.approx(best_focus(pos, d).z, rel=1e-12)
    assert best_focus(moved, d).rms == pytest.approx(best_focus(pos, d).rms, rel=1e-9)


def test_a_ray_with_zero_weight_does_not_count():
    p1, d1 = ring(2.0, 10.0)
    p2, d2 = ring(6.0, 9.0)
    pos, d = np.vstack([p1, p2]), np.vstack([d1, d2])
    weight = np.concatenate([np.ones(len(p1)), np.zeros(len(p2))])
    assert best_focus(pos, d, weight).z == pytest.approx(10.0, abs=1e-9)


def test_the_spot_is_measured_about_its_centroid():
    """A lateral shift of all rays (a tilted chief ray) is not a defocus error."""
    pos, d = ring(5.0, 10.0)
    result = best_focus(pos + np.array([1.5, -2.0, 0.0]), d)
    assert result.z == pytest.approx(10.0, abs=1e-9)
    assert result.rms == pytest.approx(0.0, abs=1e-9)


def test_rays_propagating_against_z_report_the_sign_of_the_propagation():
    pos, d = ring(5.0, -10.0)
    result = best_focus(pos, d)
    assert result.z == pytest.approx(-10.0, abs=1e-9)
    assert result.sign == -1.0
    assert best_focus(*ring(5.0, 10.0)).sign == 1.0


def test_parallel_rays_have_no_best_focus():
    pos = np.column_stack([np.linspace(-1, 1, 7), np.zeros(7), np.zeros(7)])
    d = np.tile([0.0, 0.0, 1.0], (7, 1))
    with pytest.raises(ValueError, match="Best-Fokus"):
        best_focus(pos, d)


def test_no_ray_gives_a_message():
    with pytest.raises(ValueError, match="Best-Fokus"):
        best_focus(np.empty((0, 3)), np.empty((0, 3)))


def test_a_bundle_across_the_axis_is_refused():
    """The planes are z planes; a bundle running mostly across z (folded system) is not supported."""
    pos, d = ring(5.0, 10.0)
    d = d[:, [2, 1, 0]]  # swap z and x: the mean direction now lies along x
    with pytest.raises(ValueError, match="z"):
        best_focus(pos, d)
