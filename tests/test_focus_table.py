"""Table of the foci per wavelength (paraxial, real zone ray, best focus)."""

from __future__ import annotations

import pytest

from rtt_explorer.focus_table import focus_table


def table():
    return focus_table(
        wavelength_um=[0.4861, 0.5876, 0.6563],
        paraxial_z=[110.6341, 110.6140, 110.6743],
        real_z=[111.2329, 111.0974, 111.1145],
        best_z=[111.0385, 110.9374, 110.9674],
        best_rms_mm=[0.011987, 0.00981, 0.008987],
        reference=1,
        sign=1.0,
    )


def test_one_row_per_wavelength_with_the_three_foci_and_the_spot():
    df = table()
    assert list(df.columns) == ["Wellenlänge (µm)", "Fokus paraxial (mm)", "Fokus real (mm)",
                                "Bestfokus geometrisch (mm)", "RMS-Spot (µm)",
                                "Bestfokus geometrisch − Referenz (µm)"]
    assert len(df) == 3
    assert df["Bestfokus geometrisch (mm)"].tolist() == [111.0385, 110.9374, 110.9674]
    assert df["RMS-Spot (µm)"].tolist() == pytest.approx([11.987, 9.81, 8.987])


def test_the_difference_to_the_reference_wavelength_is_in_micrometres_along_the_propagation():
    df = table()
    assert df["Bestfokus geometrisch − Referenz (µm)"].tolist() == pytest.approx([101.1, 0.0, 30.0])


def test_the_difference_changes_sign_for_a_bundle_running_towards_minus_z():
    df = focus_table([0.5, 0.6], [1.0, 1.0], [1.0, 1.0], [10.0, 10.5], [0.001, 0.001], reference=0, sign=-1.0)
    assert df["Bestfokus geometrisch − Referenz (µm)"].tolist() == pytest.approx([0.0, -500.0])
