"""Smoke test of the view "Farbfehler": best focus as metric, marks in the plot and table."""

from __future__ import annotations

import pytest

from test_app import metric, start, widget

pytestmark = pytest.mark.library


def test_colour_view_shows_the_best_focus_difference_and_the_table(rtt_repo, monkeypatch):
    at = start(rtt_repo, monkeypatch)
    at = widget(at, "radio", "Analyse").set_value("Farbfehler").run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    assert abs(metric(at, "Farblängsfehler Best-Fokus")) < 1e4  # µm, a finite number of a sensible size
    columns = [list(df.value.columns) for df in at.dataframe]
    assert any("Bestfokus geometrisch (mm)" in c for c in columns)


def test_fewer_rings_still_give_a_best_focus(rtt_repo, monkeypatch):
    at = start(rtt_repo, monkeypatch)
    at = widget(at, "radio", "Analyse").set_value("Farbfehler").run()
    at = widget(at, "slider", "Ringe (Best-Fokus)").set_value(3).run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error
    assert any(m.label == "Farblängsfehler Best-Fokus" for m in at.metric)
