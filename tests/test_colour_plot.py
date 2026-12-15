"""Plot of the foci per wavelength: the three classic curves can be switched off together."""

from __future__ import annotations

from types import SimpleNamespace as NS

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from rtt_explorer.colour_plot import draw_foci  # noqa: E402

LC = NS(foci=NS(paraxial_z=[1.0, 1.1], real_z=[1.2, 1.3], wavelength=[0, 1]))
BEST = [NS(z=1.15, wavelength=0), NS(z=1.16, wavelength=1)]
WAVEFRONT = [NS(z=1.05, wavelength=0, dz=0.0, dz_min_rms=None), NS(z=None, wavelength=1, dz=None, dz_min_rms=None)]


def labels(show_classic, best=BEST, wavefront=WAVEFRONT):
    fig, ax = plt.subplots()
    draw_foci(ax, LC, best, wavefront, show_classic)
    result = [line.get_label() for line in ax.get_lines()]
    plt.close(fig)
    return result


def test_all_curves_are_drawn_by_default():
    assert labels(True) == ["paraxial", "real zone ray", "Best-Fokus (min. RMS-Spot)",
                            "Best-Fokus Wellenfront (Z4=0)"]


def test_one_switch_removes_paraxial_real_and_min_rms_spot_together():
    assert labels(False) == ["Best-Fokus Wellenfront (Z4=0)"]


def test_a_wavelength_without_a_wavefront_best_focus_is_left_out():
    fig, ax = plt.subplots()
    draw_foci(ax, LC, None, WAVEFRONT, False)
    assert list(ax.get_lines()[0].get_ydata()) == [0]
    plt.close(fig)


def test_nothing_to_draw_does_not_fail():
    assert labels(False, best=None, wavefront=None) == []


def test_the_x_axis_is_in_micrometres_relative_to_the_paraxial_focus_of_the_reference_wavelength():
    fig, ax = plt.subplots()
    draw_foci(ax, LC, BEST, WAVEFRONT, True, reference=1)
    lines = {line.get_label(): list(line.get_xdata()) for line in ax.get_lines()}
    assert [round(x, 6) for x in lines["paraxial"]] == [-100.0, 0.0]  # (1.0, 1.1) - 1.1 mm, in um
    assert [round(x, 6) for x in lines["real zone ray"]] == [100.0, 200.0]
    assert [round(x, 6) for x in lines["Best-Fokus Wellenfront (Z4=0)"]] == [-50.0]
    assert "µm" in ax.get_xlabel() and "Referenz" in ax.get_xlabel()
    assert not ax.xaxis.get_major_formatter().get_useOffset()  # no "1e-5 + 1.7e2" on the axis
    plt.close(fig)
