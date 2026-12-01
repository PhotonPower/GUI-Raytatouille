# Changelog

Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/); Versionen nach SemVer.

## [Unreleased]

Angepasst an Raytatouille 0.8.0 (Tag `v0.8.0`, Commit `451ab4c`); läuft weiter mit 0.7.0 und älter.

### Geändert
- Getestet mit Raytatouille 1.1.0 (`main`, Commit `74c28e2`); Eintrag in `docs/kompatibilitaet.md`.

### Hinzugefügt
- Ansicht System-Datei: Aufklapper **JSON-Schema des Dateiformats** (`rt.schema`, Feature-Flag `schemas`) mit Download der
  vier Schemas und einer Prüfung der Datei gegen das Schema (reines Modul `schema_check`; optionales Paket
  `jsonschema`, Extra `schema`).
- Ansicht Modell: Unter den Kennzahlen steht, wenn die **Blende auf einer Fläche** liegt (`aperture.stop`), und bei
  einer objektseitigen NA, ob sie **paraxial oder real gelesen** wird (`aperture.reading`).
- Ansicht Modell: Das Objekt zeigt bei endlichem Abstand seinen **Bezug** (`object.reference`, Schema 0.8), z. B.
  „75 mm vor L1.S1“, und in der Hilfe das z des Objekts aus dem kompilierten System.
- **Bauteile ein- und ausschalten** (Bibliothek ab 0.10, Feature-Flag `inactive`): Ein Aufklapper über dem Systemnamen
  setzt `active: false` an Baugruppen und Elementen (reines Modul `active_nodes`). Alle Ansichten rechnen ohne die
  ausgeschalteten Bauteile; die Quelle bleibt unverändert. Eine Datei mit älterem Schema bekommt Schema 0.10.0.
- **Neue Flächentypen** (Bibliothek ab 0.10, Feature-Flag `surface_types`): Die Ansicht Modell benennt Biconic, Toroid,
  Zylinder, Odd Asphere, Axicon, Forbes Q-con und Q-bfs sowie Freiformterme (Zernike, XY-Polynom, Gitter); sie
  brach bei diesen Typen vorher mit einem Fehler ab. Die Kopfzeile zeigt bei anamorphen Systemen EFL, BFL und
  Bildebene je Schnitt (`paraxial.first_order_section`). Der Baukasten hat die Spalten Form und Form-Parameter
  (Schema 0.9.0), reines Modul `surface_shapes`. Im Layout zeichnet die Bibliothek diese Flächen schon selbst.
- Neue Ansicht **Bestrahlungsstärke** (Bibliothek ab 0.10, Feature-Flag `irradiance`): der Footprint auf jeder Fläche
  des Pfads aus `analysis.irradiance_map`, mit Wahl von Fläche und Besuch (Doppelpass), Bereich aus den Strahlen,
  der Apertur oder frei, bis 100 000 Strahlen für jede Fläche und bis 4 Mio. für die letzte, Liste der nicht
  gezählten Strahlen mit Grund und Export als CSV und JSON.
- Neue Ansicht **Toleranzen** (Bibliothek ab 0.9, Feature-Flag `tolerance`): die Items des Toleranzsatzes, die
  Sensitivität (Φ(±T), Anteile, RSS, vorhergesagte Streuung, Grenzen T′ der inversen Sensitivität) und Monte Carlo
  (Ausbeute mit Wilson-Intervall, Statistik, Histogramm, Prüflinge als CSV; bis 5000 Prüflinge, fester Seed).
  Beide Rechnungen zeigen einen Fortschrittsbalken; sie laufen in einem Thread (`progress_run`), den der
  Skript-Thread abfragt. Es gibt keinen Abbruchknopf.
- Layout: **Polygonaperturen und Obskurationen** (Feature-Flag `aperture_shapes`). Ein Polygon (regelmäßiges Vieleck
  oder freies Polygon) hat im Schnitt seine wirkliche Größe statt einer aus den Strahlen geschätzten Höhe.
  Obskurationen (Kreis, Rechteck, Ellipse) erscheinen als dicke schwarze Linie auf der Fläche, soweit die
  Schnittlinie durch die Achse sie trifft.
- Baukasten: **Konstruktionshelfer** (`rt.design`, Feature-Flag `design`). Ein Aufklapper baut ein Singlet, ein
  verkittetes Dublett oder ein Triplet aus Radien, Dicken, Gläsern und Abständen, oder eine Linse aus einem
  Linsenkatalog (JSON), und ersetzt damit die Flächentabelle. Die Bibliothek prüft das System; Fehler erscheinen
  als Meldung. Eine Blende auf einer Fläche kennt die Tabelle nicht.
- Optimierung: **Live-Verlauf.** Während des Laufs zeichnet die Ansicht nach jedem angenommenen Schritt die
  Merit-Funktion φ (Bibliothek ab 0.10, Feature-Flag `on_iteration`; Neuzeichnen höchstens alle 0,15 s).
- Erkennt die Funktionen von Raytatouille 0.9.0 und 0.10.0 und danach (`Features`): `tolerance`, `irradiance`,
  `design`, `surface_types`, `freeform`, `anamorphic_first_order`, `aperture_shapes`, `inactive`,
  `on_iteration`, `object_reference`, `stop_on_surface`, `schemas`. Sie stehen in der Seitenleiste; Ansichten,
  die sie nutzen, folgen.
- Neue Ansicht **Detektorbild**: die Bildfläche wie eine Kamera, mit bis zu 4 Mio. Strahlen und einem
  Pixelraster, dessen Auflösung in x und y frei wählbar ist; Quelle gleichmäßig je Pupillenpunkt oder
  isotrop (je Raumwinkel), Bildfeld automatisch oder frei, Skala linear oder logarithmisch, Farbtabelle.
  Die Pupillenpunkte liegen gleichmäßig in der Fläche (Sonnenblumenspirale, mit `PointListPupil`; ohne
  diese Bibliotheksfunktion hexapolar).
- Layout: **Objektraum einfärben.** Hat das Objekt ein eigenes Medium (`object.medium`, Schema 0.7), wird
  der Raum von der Quelle bis zur ersten Fläche hellblau gezeichnet und das Medium unter dem Bild genannt.
  Neues Feature-Flag `object_medium`.
- Layout: **„Verlorene Strahlen nur bis zur letzten Fläche“** (Standard aus): verlorene Strahlen enden an
  der letzten Fläche, die sie erreicht haben, statt am gedachten Verlustpunkt (z. B. der Verlängerung eines
  Spiegels); Widget-Schlüssel `layout_truncate_lost`.
- Layout: **Bildausschnitt** wählen. Knöpfe „Gesamtes System“, „Auf Quelle zoomen“ (Fenster ± mm um
  den Startpunkt der Strahlen) und „Auf Bildebene zoomen“ (ersetzt den Haken und den Schieberegler)
  sowie ein frei wählbarer Bereich in z und y (bzw. x) in mm.
- Layout: Der Zoom auf die Bildebene bricht nicht mehr mit „Axis limits cannot be NaN or Inf“ ab, wenn
  kein Strahl die Bildebene erreicht (z. B. alle Strahlen an einer Blende verloren); der Knopf ist dann aus.
- Layout: **Alle Pfade zeichnen** bei Systemen mit mehreren Pfaden (Standard an), z. B. beide Arme des
  Michelson-Interferometers; Farbe oder Linienart je Pfad, Pfadnamen in der Legende (#6).
- Layout: Strahlen, die die letzte Fläche eines Pfads verlassen (Spiegel, Totalreflexion), laufen
  blass in ihrer Austrittsrichtung weiter; nicht hinter einem Detektor (#9).

### Behoben
- Layout: Ringblenden (Blende oder dünnes Element mit Innenradius) wurden als Linie über den offenen
  Ring gezeichnet, die gesperrte Mitte blieb leer. Jetzt sind Mitte und Backen dicke Balken und der
  offene Ring eine dünne graue Linie.
- Layout: Blenden und Detektoren werden an ihrer Position und mit ihrer Verkippung gezeichnet statt
  immer auf der Achse (#7).
- Freies Bündel: Radius und Startebene folgen einem Systemwechsel. Vorher startete das Bündel nach
  dem Michelson beim TIR-Prisma hinter der Eintrittsfläche, und alle Strahlen gingen verloren.

### Hinzugefügt (0.8.0)
- Ansicht **Beugung** (M6): Beugungs-PSF mit Strehlzahl und Schnitten, MTF tangential und sagittal,
  eingeschlossene Energie mit den Radien für 50, 80 und 90 % und die Strehlzahl durch den Fokus;
  monochromatisch oder polychromatisch, Pupillengitter wählbar, mit Fokusverschiebung.
- OPD / Wellenfront: Fokusverschiebung der Referenzkugel, σ um den besten Fokus, Strehlzahl und
  Zernike-Koeffizienten (Noll, mit Namen) aus dem Zernike-Fit der Bibliothek.
- Funktionsflags `wavefront` und `diffraction`.
- **Ideale Linse:** Modell zeigt Brennweite, Objektabstand und Zylinderachse; das Layout zeichnet ein
  Linsensymbol; im Baukasten der Zeilentyp „Ideallinse“ (Brennweite in der Radius-Spalte, als Variable
  optimierbar, Schema 0.5.0).
- Polarisation: **Jones-Pupille** der Bibliothek mit Diattenuation, physikalischer Retardance (auch für
  fokussierte Strahlen), Jones-Matrix am Hauptstrahl und Stokes-Karte für polarisierte Quellen; mit
  dem freien Bündel auch für gefaltete Systeme.
- Pfade & Ghosts: **Interferogramm** zweier Pfade mit Streifen, Intensität, Streifenzahl und Scherung.
- Strahlenbündel: Pupillenraster **Punktliste** (px, py je Zeile).
- Funktionsflags `ideal_lens`, `jones`, `interferogram` und `point_list`.

### Geändert (0.8.0)
- OPD / Wellenfront: Die Strehlzahl kommt aus der Bibliothek statt aus der eigenen Maréchal-Formel.

### Hinzugefügt (0.7.0)
- **Konfigurationen:** Auswahl in der Seitenleiste für Systeme mit Parametertabelle (z. B. `m5/zoom`);
  kompiliert die gewählte Spalte, auch für die Ghost-Analyse. Die Ansicht System-Datei speichert die
  Konfiguration mit festen Werten (`System.resolved`).
- Ansicht **Optimierung** (M5): Merit-Funktion mit Startwerten, Variablen mit Grenzen, Optionen des
  Levenberg-Marquardt-Optimierers, Lauf mit Status, Verlauf, Variablen vorher/nachher und Beiträgen;
  Ergebnis übernehmen (alle Ansichten zeigen dann das optimierte System), als `.rtt.json`, JSON Patch
  oder Ergebnis-JSON speichern.
- Ansicht **Reports**: Abmessungen (Mitten- und Randdicke, Durchmesser), Systemdaten und Raytrace mit
  lokalen Koordinaten, jeweils als CSV und JSON.
- Strahlenbündel: Pupillenraster „Gauß-Quadratur“ mit den Quadraturgewichten in der CSV.
- **Optimieren im Baukasten:** Häkchen „R var“, „k var“, „d var“ in der Flächentabelle und eine
  Merit-Tabelle (EFL, BFL, Blendenzahl, Randstrahl im Fokus, RMS-Spot, RMS-Wellenfront); das Ergebnis
  lässt sich in die Tabelle zurückschreiben.
- Funktionsflags `configs`, `optim`, `reports` und `gauss`.

### Hinzugefügt (0.6.0)
- Ansicht **Prescription** (G5): paraxialer Rand- und Hauptstrahl je Fläche, Baulänge, Arbeitsblende,
  Bild-NA und Lagrange-Invariante; Export als CSV und JSON.
- Ansicht **Pfade & Ghosts**: Transmission je Pfad, optische Wegdifferenz zweier Pfade (z. B.
  Michelson) und Ghost-Ranking der Zwei-Reflexions-Ghosts. Systeme ohne Blende laufen mit dem freien
  kollimierten Bündel.
- Ansicht **Modell** (G3, nur lesen): Flächentabelle aus dem Modellbaum mit Baugruppen, Material,
  Form, Apertur, Wechselwirkung und Phase, dazu Pfade, Parametertabelle und Konfigurationen.
- Warnungen der Bibliothek erscheinen mit Diagnosecode und Flächenname (G10): beim Laden der
  Kataloge, beim Kompilieren und bei Spot, Ray Fans und OPD. Diese Ansichten zeigen außerdem die
  verlorenen Strahlen je Status mit der Fläche der meisten Verluste und bieten das Ergebnis als
  JSON an (Format `raytatouille-result`).
- Funktionsflags `diagnostics`, `prescription`, `model`, `path_eval`, `ghosts` und `results`.
- Windows-Bauanleitung der Bibliothek in `docs/installation.md`.

### Behoben
- Spot: Der Airy-Radius rechnete mit |EFL|/EPD und war für ein Objekt im Endlichen zu klein (bei
  `r2/ideal_lens` etwa um den Faktor 3); jetzt mit der paraxialen Arbeitsblende und der gewählten
  Wellenlänge.
- OPD / Wellenfront: Die Maréchal-Näherung für ältere Bibliotheken berücksichtigt jetzt λ_ref/λ; bei
  einer anderen Wellenlänge als der Referenz war die Strehlzahl falsch.
- Unter Windows startete die App mit `m0/feature_tour` statt mit dem Cooke-Triplet, weil die
  Beispielsystem-Labels dort Backslashes enthalten.

## [0.1.0] – Erste Veröffentlichung

### Hinzugefügt
- Paket `rtt_explorer` mit Befehl `rtt-explorer` und `streamlit_app.py`; aus dem Prototyp
  `rtt_explorer.py` in Module zerlegt (ADR 0003), Verhalten unverändert.
- Ansichten: Layout, Spot, Ray Fans, OPD / Wellenfront, Verzeichnung & Feldkrümmung, Farbfehler,
  Seidel, Strahlenbündel, Polarisation, Materialien, System-Datei.
- Systemquellen: Referenzsysteme, Upload, Baukasten mit Flächentabelle und Vorlagen.
- Funktionserkennung für optionale Funktionen der Bibliothek (ADR 0005).
- Tests: Unit-Tests der reinen Logik und App-Rauchtests mit `AppTest`.
- CI mit Lint, Unit-Tests (Python 3.10 und 3.12) und Bibliothekstest mit gebauter Raytatouille.
- Dokumentation unter `docs/` und Architekturentscheidungen.
