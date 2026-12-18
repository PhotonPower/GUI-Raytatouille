"""Smoke test of the view "Farbfehler": best focus from the wavefront (Z4 = 0, variant B)."""

from __future__ import annotations

import pytest

from test_app import start, widget

pytestmark = pytest.mark.library


def colour_view(rtt_repo, monkeypatch):
    at = start(rtt_repo, monkeypatch)
    return widget(at, "radio", "Analyse").set_value("Farbfehler").run()


def columns(at):
    return [list(df.value.columns) for df in at.dataframe]


def test_wavefront_metric_and_columns_are_shown_by_default(rtt_repo, monkeypatch):
    at = colour_view(rtt_repo, monkeypatch)
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    assert any(m.label == "Farblängsfehler Wellenfront (Z4=0)" for m in at.metric)
    assert any("Strehl im Wellenfront-Bestfokus" in c and "Bestfokus geometrisch (mm)" in c for c in columns(at))
    assert not any("Bestfokus Wellenfront min. RMS (mm)" in c for c in columns(at))


def test_variant_b_adds_its_columns(rtt_repo, monkeypatch):
    at = colour_view(rtt_repo, monkeypatch)
    at = widget(at, "checkbox", "Variante B: kleinster RMS-Wellenfrontfehler").set_value(True).run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("Bestfokus Wellenfront min. RMS (mm)" in c for c in columns(at))


def test_the_wavefront_part_can_be_switched_off(rtt_repo, monkeypatch):
    at = colour_view(rtt_repo, monkeypatch)
    at = widget(at, "checkbox", "Best-Fokus aus der Wellenfront (Z4 = 0)").set_value(False).run()
    assert not at.exception, [e.value for e in at.exception]
    assert not any(m.label == "Farblängsfehler Wellenfront (Z4=0)" for m in at.metric)
    assert any("Bestfokus geometrisch (mm)" in c for c in columns(at))  # the geometric table stays


def test_one_switch_hides_the_classic_curves_in_the_plot_without_errors(rtt_repo, monkeypatch):
    at = colour_view(rtt_repo, monkeypatch)
    box = widget(at, "checkbox", "Paraxial, real und min. RMS-Spot im Schaubild zeigen")
    assert box.value is True
    at = box.set_value(False).run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error
    assert any("Bestfokus geometrisch (mm)" in c for c in columns(at))  # the table is not affected
