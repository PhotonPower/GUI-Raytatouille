"""Wavefront columns of the focus table (pure)."""

from __future__ import annotations

import math
from types import SimpleNamespace as NS

import pytest

from rtt_explorer.focus_table import add_wavefront_columns, focus_table


def base():
    return focus_table([0.4358, 0.48, 0.5461], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0],
                       [0.001, 0.001, 0.001], reference=2, sign=1.0)


def found(**extra):
    return [NS(dz=0.000098, z=170.000098, sigma=0.05, strehl=0.78, dz_min_rms=None, sigma_min_rms=None),
            NS(dz=0.000034, z=170.000034, sigma=0.02, strehl=0.99, dz_min_rms=None, sigma_min_rms=None),
            NS(dz=0.000013, z=170.000013, sigma=0.02, strehl=0.99, dz_min_rms=None, sigma_min_rms=None)]


def test_the_wavefront_columns_are_appended_and_the_geometric_ones_stay():
    df = add_wavefront_columns(base(), found(), reference=2)
    assert list(df.columns)[:6] == list(base().columns)
    assert list(df.columns)[6:] == ["Bestfokus Wellenfront Z4=0 (mm)", "Wellenfront − Referenz (µm)",
                                    "RMS-Wellenfront (λ)", "Strehl im Wellenfront-Bestfokus"]
    assert df["Bestfokus Wellenfront Z4=0 (mm)"].tolist() == [170.000098, 170.000034, 170.000013]
    assert df["RMS-Wellenfront (λ)"].tolist() == [0.05, 0.02, 0.02]
    assert df["Strehl im Wellenfront-Bestfokus"].tolist() == [0.78, 0.99, 0.99]


def test_the_difference_to_the_reference_is_in_micrometres_of_dz():
    df = add_wavefront_columns(base(), found(), reference=2)
    assert df["Wellenfront − Referenz (µm)"].tolist() == pytest.approx([0.085, 0.021, 0.0])


def test_a_wavelength_without_a_zero_is_not_available_and_does_not_break_the_others():
    data = found()
    data[0] = NS(dz=None, z=None, sigma=None, strehl=None, dz_min_rms=None, sigma_min_rms=None)
    df = add_wavefront_columns(base(), data, reference=2)
    assert math.isnan(df["Bestfokus Wellenfront Z4=0 (mm)"][0])
    assert math.isnan(df["Wellenfront − Referenz (µm)"][0])
    assert df["Wellenfront − Referenz (µm)"][1] == pytest.approx(0.021)


def test_without_a_reference_zero_all_differences_are_not_available():
    data = found()
    data[2] = NS(dz=None, z=None, sigma=None, strehl=None, dz_min_rms=None, sigma_min_rms=None)
    df = add_wavefront_columns(base(), data, reference=2)
    assert df["Wellenfront − Referenz (µm)"].isna().all()


def test_variant_b_adds_two_more_columns_only_when_it_was_computed():
    data = found()
    for item, dzb, sb in zip(data, [0.00007, 0.000034, 0.000013], [0.04, 0.02, 0.02]):
        item.dz_min_rms, item.sigma_min_rms = dzb, sb
    df = add_wavefront_columns(base(), data, reference=2)
    assert df["Bestfokus Wellenfront min. RMS (mm)"].tolist() == pytest.approx([170.00007, 170.000034, 170.000013])
    assert df["Min. RMS − Referenz (µm)"].tolist() == pytest.approx([0.057, 0.021, 0.0])
    assert "Bestfokus Wellenfront min. RMS (mm)" not in add_wavefront_columns(base(), found(), reference=2).columns
