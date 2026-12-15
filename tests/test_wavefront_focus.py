"""Wavefront best focus, pure parts: root of Z4(dz), bounded minimum, validity notes."""

from __future__ import annotations

import pytest

from rtt_explorer.wavefront_focus import (
    MARECHAL_SIGMA,
    aperture_reading_note,
    diffraction_limited,
    find_zero,
    minimize_bounded,
)


def test_zero_of_a_linear_function_inside_the_start_interval():
    root = find_zero(lambda dz: 370.0 * dz - 0.0362, 0.01)
    assert root == pytest.approx(0.0362 / 370.0, abs=1e-9)


def test_zero_of_a_curved_function_is_found_to_the_tolerance():
    root = find_zero(lambda dz: 300.0 * dz + 4000.0 * dz**3 - 0.02, 0.01)
    residual = 300.0 * root + 4000.0 * root**3 - 0.02
    assert abs(residual) / 300.0 < 2e-9  # the tolerance is in dz (mm); f has a slope of about 300 there


def test_the_interval_is_doubled_until_the_sign_changes():
    calls = []

    def z4(dz):
        calls.append(dz)
        return dz - 0.07  # the root lies outside +-0.01, +-0.02, +-0.04

    assert find_zero(z4, 0.01, max_half_width=0.1) == pytest.approx(0.07, abs=1e-9)
    assert max(abs(c) for c in calls) >= 0.08


def test_no_sign_change_up_to_the_largest_interval_gives_none():
    assert find_zero(lambda dz: dz - 0.5, 0.01, max_half_width=0.1) is None
    assert find_zero(lambda dz: 1.0 + dz * dz, 0.01, max_half_width=0.1) is None


def test_a_root_exactly_at_zero_or_at_an_end_point_is_accepted():
    assert find_zero(lambda dz: dz, 0.01) == pytest.approx(0.0, abs=1e-12)
    assert find_zero(lambda dz: dz - 0.01, 0.01) == pytest.approx(0.01, abs=1e-9)


def test_the_function_is_not_called_more_often_than_needed_for_a_nearly_linear_function():
    n = 0

    def z4(dz):
        nonlocal n
        n += 1
        return 370.0 * dz - 0.0362 + 50.0 * dz**2

    find_zero(z4, 0.01)
    assert n <= 25  # every call is a pupil function and a fit


def test_bounded_minimum_of_a_parabola():
    x = minimize_bounded(lambda t: (t - 0.00012) ** 2 + 0.3, 0.00012 - 0.0003, 0.00012 + 0.0003, xatol=1e-9)
    assert x == pytest.approx(0.00012, abs=1e-8)


def test_bounded_minimum_at_the_edge_when_the_function_falls_monotonically():
    x = minimize_bounded(lambda t: -t, -1.0, 2.0, xatol=1e-9)
    assert x == pytest.approx(2.0, abs=1e-6)


def test_marechal_limit_is_a_seventh_of_a_wavelength():
    assert MARECHAL_SIGMA == 0.07


def test_diffraction_limited_needs_every_known_sigma_below_the_limit():
    assert diffraction_limited([0.02, 0.05, 0.069])
    assert not diffraction_limited([0.02, 0.071])
    assert not diffraction_limited([0.02, None])  # a wavelength without a wavefront best focus
    assert not diffraction_limited([])


def test_object_na_with_the_paraxial_reading_gets_a_note():
    note = aperture_reading_note({"type": "object_na", "value": 0.95})
    assert note is not None and "real" in note
    assert aperture_reading_note({"type": "object_na", "value": 0.95, "reading": "paraxial"}) is not None


def test_no_note_for_the_real_reading_or_another_aperture_type():
    assert aperture_reading_note({"type": "object_na", "value": 0.95, "reading": "real"}) is None
    assert aperture_reading_note({"type": "stop_size"}) is None
    assert aperture_reading_note({}) is None
