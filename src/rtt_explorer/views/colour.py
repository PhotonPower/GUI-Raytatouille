"""View "Farbfehler"."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from raytatouille import analysis as an

from ..best_focus_rays import focus_per_wavelength
from ..colour_plot import draw_foci
from ..context import AppContext
from ..focus_table import add_wavefront_columns, focus_table
from ..ui.common import STRETCH, run, show
from ..wavefront_focus import MARECHAL_SIGMA, aperture_reading_note, diffraction_limited
from ..wavefront_focus_lib import wavefront_focus_per_wavelength

TITLE = "Farbfehler"


WAVEFRONT_COLUMNS = ["Bestfokus Wellenfront Z4=0 (mm)", "Wellenfront − Referenz (µm)", "RMS-Wellenfront (λ)",
                     "Strehl im Wellenfront-Bestfokus", "Bestfokus Wellenfront min. RMS (mm)",
                     "Min. RMS − Referenz (µm)"]


def _longitudinal(ctx: AppContext, lc, first: int, second: int) -> None:
    """Metrics, plot and table of the longitudinal colour: paraxial, real zone ray, geometric best focus
    (smallest RMS spot) and best focus from the wavefront (Z4 = 0, optionally the smallest RMS wavefront)."""
    comp, path_choice = ctx.comp, ctx.path_choice
    m = st.columns(4)
    m[0].metric("Farblängsfehler paraxial", f"{1000 * lc.paraxial:.2f} µm")
    m[1].metric("Farblängsfehler real", f"{1000 * lc.real:.2f} µm")
    b1, b2 = st.columns(2)
    bf_field = b1.selectbox("Feld (Best-Fokus)", ctx.field_ids, format_func=ctx.field_label, key="colour_bf_field")
    bf_rings = b2.slider("Ringe (Best-Fokus)", 3, 30, 12, key="colour_bf_rings")
    best = run("Best-Fokus", focus_per_wavelength, comp, path_choice, bf_field, ctx.wl_ids, bf_rings)
    if best is not None:
        by_wl = {b.wavelength: b for b in best}
        diff = by_wl[first].sign * (by_wl[first].z - by_wl[second].z)
        m[2].metric("Farblängsfehler Best-Fokus", f"{1000 * diff:.2f} µm",
                    help="Fokus = kleinster RMS-Spotradius (geometrisch, Näherung), je Wellenlänge; "
                         "Differenz erste − zweite Wellenlänge wie bei den anderen.")

    wavefront = None
    if ctx.features.wavefront and ctx.features.diffraction:
        w1, w2 = st.columns(2)
        use_wavefront = w1.checkbox("Best-Fokus aus der Wellenfront (Z4 = 0)", True, key="colour_wf",
                                    help="Verschiebung der Bildebene, bei der der Defokus-Koeffizient Z4 (Noll) "
                                         "der Wellenfront null ist; Kipp und Piston gehen nicht ein.")
        variant_b = w2.checkbox("Variante B: kleinster RMS-Wellenfrontfehler", False, key="colour_wf_minrms",
                                disabled=not use_wavefront)
        if use_wavefront:
            wavefront = run("Wellenfront-Bestfokus", wavefront_focus_per_wavelength, comp, path_choice, bf_field,
                            ctx.wl_ids, variant_b)
    else:
        st.caption("Der Best-Fokus aus der Wellenfront braucht Pupillenfunktion, Zernike-Fit und PSF der "
                   "Bibliothek (ab 0.8); sie fehlen in dieser Version.")
    if wavefront is not None:
        i, j = ctx.wl_ids.index(first), ctx.wl_ids.index(second)
        if wavefront[i].dz is None or wavefront[j].dz is None:
            m[3].metric("Farblängsfehler Wellenfront (Z4=0)", "n/a")
        else:
            m[3].metric("Farblängsfehler Wellenfront (Z4=0)", f"{1000 * (wavefront[i].dz - wavefront[j].dz):.2f} µm",
                        help="Differenz der Bildebenenverschiebungen mit Z4 = 0, erste − zweite Wellenlänge.")

    show_classic = st.checkbox("Paraxial, real und min. RMS-Spot im Schaubild zeigen", True, key="colour_plot_classic")
    fig, ax = plt.subplots(figsize=(6, 4))
    draw_foci(ax, lc, best, wavefront, show_classic, ctx.ref_wl)
    show(fig)

    note = aperture_reading_note(ctx.system_dict.get("aperture", {}))
    if note:
        st.warning(note)
    sigmas = [f.sigma for f in wavefront] if wavefront is not None else []
    limited = diffraction_limited(sigmas)
    if limited:
        st.info(f"Der RMS-Wellenfrontfehler ist bei allen Wellenlängen kleiner als {MARECHAL_SIGMA} λ (Maréchal): "
                "Das System ist beugungsbegrenzt, der geometrische Best-Fokus ist nicht aussagekräftig (die "
                "äußerste Pupillenzone dominiert den Spot). Maßgeblich sind die hervorgehobenen "
                "Wellenfront-Spalten.")
    if best is not None:
        table = focus_table(ctx.wl_um, list(lc.foci.paraxial_z), list(lc.foci.real_z), [b.z for b in best],
                            [b.rms for b in best], ctx.ref_wl, best[ctx.ref_wl].sign)
        if wavefront is not None:
            table = add_wavefront_columns(table, wavefront, ctx.ref_wl)
        shown = table
        if limited:
            shown = table.style.set_properties(subset=[c for c in WAVEFRONT_COLUMNS if c in table.columns],
                                               **{"font-weight": "bold", "background-color": "rgba(46,160,67,0.18)"})
        st.dataframe(shown, hide_index=True, **STRETCH)
        st.caption("Best-Fokus geometrisch: Ebene mit dem kleinsten RMS-Spotradius des Bündels (Näherung des "
                   "Beugungsfokus). Best-Fokus Wellenfront: Bildebene mit Z4 = 0 (Variante B: kleinster RMS-"
                   "Wellenfrontfehler); „Wellenfront − Referenz“ in µm, Strehl aus der PSF dort. z in mm, global; "
                   "n/a: Z4 hat keine Nullstelle innerhalb ±0,1 mm. Die Wellenfront wird mit abgeschalteter "
                   "Abbildungsprüfung (`mapping_limit = 1`) berechnet, wie es bei großer NA nötig ist.")


def render(ctx: AppContext) -> None:
    """Render the view "Farbfehler"."""
    comp = ctx.comp
    path_choice = ctx.path_choice
    field_ids = ctx.field_ids
    wl_ids = ctx.wl_ids
    wl_um = ctx.wl_um
    field_label = ctx.field_label
    wl_label = ctx.wl_label
    if len(wl_ids) < 2:
        st.info("Für Farbfehler braucht das System mindestens zwei Wellenlängen.")
    else:
        c1, c2, c3 = st.columns(3)
        first = c1.selectbox("Erste Wellenlänge", wl_ids, index=0, format_func=wl_label)
        second = c2.selectbox("Zweite Wellenlänge", wl_ids, index=len(wl_ids) - 1, format_func=wl_label)
        zone = c3.slider("Pupillenzone (Realstrahl)", 0.1, 1.0, 1.0, step=0.05)
        lc = run("Farblängsfehler", an.longitudinal_colour, comp, path=path_choice,
                 pair=(first, second), zone=zone)
        if lc is not None:
            _longitudinal(ctx, lc, first, second)
        st.markdown("**Farbquerfehler**")
        f = st.selectbox("Feld", field_ids, format_func=field_label)
        lat_c = run("Farbquerfehler", an.lateral_colour, comp, path=path_choice, field=f)
        if lat_c is not None:
            st.dataframe(pd.DataFrame({
                "Wellenlänge (µm)": wl_um, "Hauptstrahl x (mm)": lat_c.chief.x,
                "Hauptstrahl y (mm)": lat_c.chief.y,
                "Versatz x (µm)": 1000 * np.asarray(lat_c.offset.x),
                "Versatz y (µm)": 1000 * np.asarray(lat_c.offset.y)}),
                hide_index=True, **STRETCH)
