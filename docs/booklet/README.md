# Tiny Arc Buddy – Druck- & Workshop-Unterlagen (HTL Kaindorf · Rev. 1.1)

Dieses Verzeichnis enthält alle druckfertigen PDFs, InDesign-Quelldateien (`.indd`) und **editierbaren JSON-Konfigurationen** für den Girls' Day / MINT-Workshop an der HTL Kaindorf. Alle Dokumente nutzen durchgängig **`Titillium Web`** und **`Consolas`** (CMYK, 0 fehlende Schriften beim PDF/X-4-Export).

## Übersicht der Dokumente

| Dokument | Format | Editierbare Texte | InDesign-Generator | Fertiges PDF |
| :--- | :--- | :--- | :--- | :--- |
| **Schülerinnen-Booklet** | A5 Hochformat, 16 Seiten (`3 mm` Beschnitt) | [`booklet_content.json`](booklet_content.json) | [`scripts/build_booklet.jsx`](../../scripts/build_booklet.jsx) | [`TinyArcBuddy_Booklet_A5.pdf`](TinyArcBuddy_Booklet_A5.pdf) |
| **Tutor Guide** | A4 Hochformat, 1 Seite (`3 mm` Beschnitt) | [`tutor_guide_content.json`](tutor_guide_content.json) | [`scripts/build_tutor_guide.jsx`](../../scripts/build_tutor_guide.jsx) | [`TinyArcBuddy_TutorGuide_A4.pdf`](TinyArcBuddy_TutorGuide_A4.pdf) |
| **Box-Deckel-Etiketten** | A4 Hochformat, 12× `64 × 64 mm` (für `7,5 × 7,5 × 3 cm` Boxen) | [`box_labels_content.json`](box_labels_content.json) | [`scripts/build_box_labels.jsx`](../../scripts/build_box_labels.jsx) | [`TinyArcBuddy_BoxLabels_A4.pdf`](TinyArcBuddy_BoxLabels_A4.pdf) |

Passende **1:1 Lasercut-Schaumstoff-Inlays** (`72 × 72 mm` für 15–20 mm EVA-/PE-Schaumstoff, 12er-Platte) liegen unter [`docs/booklet-svgs/inlay_72x72_lasercut_12up.svg`](../booklet-svgs/inlay_72x72_lasercut_12up.svg).

Die früheren Rev.-1.0-Word-Dokumente sind unter [`docs/legacy/`](../legacy/) archiviert.

## So aktualisierst du ein Dokument in Adobe InDesign

1. **Texte oder Event anpassen (optional):**
   Öffne die jeweilige `.json`-Datei und ändere z. B. `event_title`, `student_role` (`"Chef-Ingenieurin"` → `"Chef-Ingenieur:in"`), `tutor_role` oder `default_date`.
2. **InDesign-Skript ausführen:**
   * Kopiere das gewünschte `scripts/build_*.jsx` ins InDesign Scripts Panel (*Fenster → Hilfsprogramme → Skripte → Benutzer → Im Explorer anzeigen*).
   * **Doppelklick** auf das Skript → InDesign baut das Dokument in wenigen Sekunden vollautomatisch neu auf und speichert die `.indd`-Datei direkt in diesem Ordner.
3. **Druckfertiges PDF exportieren:**
   * **Datei → Exportieren → Adobe PDF (Druck)** → Vorgabe **`PDF/X-4:2008`**
   * **Einzelseiten** (keine Druckbögen), **Anschnittseinstellungen des Dokuments verwenden (`3 mm`)** (bei den A4-Etiketten bei **100 % Skalierung** drucken!).
   * Empfohlenes Papier für das A5-Booklet: **135–170 g/m² Bilderdruck matt** (Rückstichheftung, blendet am Lötplatz nicht).

## Vektor-Grafiken (SVGs) neu erzeugen

Alle 1:1-Platinengrafiken, Löt-/Biege-Anleitungen, Icons, USBasp-/ICSP-Diagramme und Lasercut-Inlays werden reproduzierbar per Python erzeugt:

```powershell
python scripts\export_booklet_svgs.py
python scripts\export_booklet_extras_svg.py
python scripts\export_soldering_guide_svg.py
python scripts\export_prep_guides_svg.py
python scripts\export_booklet_icons_svg.py
python scripts\export_tutor_svgs.py
python scripts\export_box_inlay_svg.py
```
