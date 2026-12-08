/*
 * ============================================================================
 * Tiny Arc Buddy - A4 Box-Lid Sticker Sheet Generator for Adobe InDesign
 * ============================================================================
 * Generates 12x square 64 x 64 mm HTL Kaindorf box lid labels (3 cols x 4 rows)
 * on a single A4 Portrait sheet (210 x 297 mm) for 7.5 x 7.5 x 3 cm black boxes!
 *   - Leaves an elegant 5.5 mm matte-black box border around every label
 *   - 7.0 mm safe left/right printer margins (prints cleanly on any A4 laser printer)
 *   - Crisp outer crop marks for fast, accurate cutting on A4 full-sheet sticker paper
 *   - Strict Titillium Web typography (zero missing fonts), HTL Kaindorf Logo on pure white
 *
 * Output: docs/booklet/TinyArcBuddy_BoxLabels_A4.indd
 * ============================================================================
 */

#target "indesign"

(function () {
    var DEFAULT_PROJECT_DIR = "C:/Users/andyk/Desktop/HTL_Kaindorf/CABS_1/TinyArcBuddy";

    function resolveProjectDir() {
        var scriptFile = File($.fileName);
        if (scriptFile && scriptFile.parent && scriptFile.parent.parent) {
            var candidate = scriptFile.parent.parent;
            if (File(candidate.fsName + "/docs/booklet/box_labels_content.json").exists) {
                return candidate;
            }
        }
        var defFolder = Folder(DEFAULT_PROJECT_DIR);
        if (defFolder.exists && File(defFolder.fsName + "/docs/booklet/box_labels_content.json").exists) {
            return defFolder;
        }
        var picked = Folder.selectDialog("Bitte wähle den TinyArcBuddy Projekt-Ordner:");
        if (!picked) { throw new Error("Abgebrochen: Kein Projekt-Ordner gewählt."); }
        return picked;
    }

    var PROJ_DIR  = resolveProjectDir();
    var JSON_FILE = File(PROJ_DIR.fsName + "/docs/booklet/box_labels_content.json");
    var SVG_DIR   = PROJ_DIR.fsName + "/docs/booklet-svgs/";
    var OUT_INDD  = File(PROJ_DIR.fsName + "/docs/booklet/TinyArcBuddy_BoxLabels_A4.indd");

    if (!JSON_FILE.exists) {
        alert("Fehler: box_labels_content.json nicht gefunden unter:\n" + JSON_FILE.fsName);
        return;
    }

    JSON_FILE.encoding = "UTF-8";
    JSON_FILE.open("r");
    var DATA = eval("(" + JSON_FILE.read() + ")");
    JSON_FILE.close();
    var CFG = DATA.config;

    var prevRedraw = app.scriptPreferences.enableRedraw;
    app.scriptPreferences.enableRedraw = false;
    app.scriptPreferences.userInteractionLevel = UserInteractionLevels.NEVER_INTERACT;

    try {
        var doc = app.documents.add();
        doc.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
        doc.viewPreferences.verticalMeasurementUnits   = MeasurementUnits.MILLIMETERS;
        doc.viewPreferences.rulerOrigin                = RulerOrigin.PAGE_ORIGIN;

        doc.documentPreferences.pageWidth   = 210;
        doc.documentPreferences.pageHeight  = 297;
        doc.documentPreferences.facingPages = false;
        doc.documentPreferences.pagesPerDocument = 1;

        var p1 = doc.pages[0];
        p1.marginPreferences.top    = 5;
        p1.marginPreferences.bottom = 5;
        p1.marginPreferences.left   = 5;
        p1.marginPreferences.right  = 5;

        // CMYK Swatches (HTL Kaindorf Corporate Palette)
        function makeCMYK(name, vals) {
            var c = doc.colors.itemByName(name);
            if (!c.isValid) {
                c = doc.colors.add({ name: name, model: ColorModel.PROCESS, space: ColorSpace.CMYK, colorValue: vals });
            }
            return c;
        }
        var C_PURPLE      = makeCMYK("TAB_Purple",     [70, 96,  0,  8]);
        var C_PURPLE_DARK = makeCMYK("TAB_PurpleDark", [78, 98, 12, 32]);
        var C_GOLD        = makeCMYK("TAB_Gold",       [ 0, 22, 98,  0]);
        var C_BORDER      = makeCMYK("TAB_Border",     [16, 12, 10,  0]);
        var C_CROP        = makeCMYK("TAB_Crop",       [ 0,  0,  0, 45]);
        var C_PAPER       = doc.swatches.itemByName("Paper");
        if (!C_PAPER.isValid) C_PAPER = doc.swatches.itemByName("Papier");
        var C_NONE        = doc.swatches.itemByName("None");
        if (!C_NONE.isValid)  C_NONE  = doc.swatches.itemByName("Ohne");

        // Instant O(1) Font Resolver
        function findFontFast(families, styles) {
            for (var fi = 0; fi < families.length; fi++) {
                for (var si = 0; si < styles.length; si++) {
                    try {
                        var cand = app.fonts.itemByName(families[fi] + "\t" + styles[si]);
                        if (cand.isValid && cand.status === FontStatus.INSTALLED) return cand;
                    } catch (e) {}
                }
            }
            return app.fonts[0];
        }
        var F_REG         = findFontFast(["Titillium Web", "Segoe UI", "Calibri"], ["Regular", "Normal", "Roman"]);
        var F_BOLD        = findFontFast(["Titillium Web", "Segoe UI", "Calibri"], ["Bold", "Fett", "SemiBold"]);
        var F_BOLD_ITALIC = findFontFast(["Titillium Web", "Segoe UI", "Calibri"], ["Bold Italic", "Fett Kursiv", "Bold"]);

        function makePStyle(name, fontObj, sizePt, leadPt, col, just) {
            var ps = doc.paragraphStyles.itemByName(name);
            if (!ps.isValid) ps = doc.paragraphStyles.add({ name: name });
            try { ps.appliedFont = fontObj; } catch (e) {}
            ps.pointSize     = sizePt;
            ps.leading       = leadPt;
            ps.fillColor     = col;
            ps.justification = just || Justification.CENTER_ALIGN;
            ps.spaceAfter    = 0;
            ps.hyphenation   = false;
            return ps;
        }

        var PS_BADGE = makePStyle("LBL_Badge", F_BOLD,        6.2,  6.2, C_PURPLE_DARK, Justification.CENTER_ALIGN);
        var PS_TITLE = makePStyle("LBL_Title", F_BOLD_ITALIC, 13.0, 14.5, C_PAPER,      Justification.CENTER_ALIGN);
        var PS_NAME  = makePStyle("LBL_Name",  F_BOLD,        7.0,  8.0, C_PURPLE,      Justification.LEFT_ALIGN);
        var PS_URL   = makePStyle("LBL_Url",   F_REG,         6.6,  7.5, C_GOLD,        Justification.CENTER_ALIGN);
        var PS_NOTE  = makePStyle("LBL_Note",  F_REG,         7.5,  9.0, C_CROP,        Justification.CENTER_ALIGN);

        function addRect(bounds, fillCol, strokeCol, strokeW, cornerR) {
            var r = p1.rectangles.add();
            r.geometricBounds = bounds;
            r.fillColor    = fillCol   || C_NONE;
            r.strokeColor  = strokeCol || C_NONE;
            r.strokeWeight = strokeW   || 0;
            if (cornerR && cornerR > 0) {
                r.topLeftCornerOption     = CornerOptions.ROUNDED_CORNER;
                r.topRightCornerOption    = CornerOptions.ROUNDED_CORNER;
                r.bottomLeftCornerOption  = CornerOptions.ROUNDED_CORNER;
                r.bottomRightCornerOption = CornerOptions.ROUNDED_CORNER;
                r.topLeftCornerRadius     = cornerR;
                r.topRightCornerRadius    = cornerR;
                r.bottomLeftCornerRadius  = cornerR;
                r.bottomRightCornerRadius = cornerR;
            }
            return r;
        }

        function placeSVG(relPath, bounds) {
            var f = File(SVG_DIR + relPath);
            if (!f.exists) return null;
            var r = p1.rectangles.add();
            r.geometricBounds = bounds;
            r.fillColor = C_NONE;
            r.strokeColor = C_NONE;
            r.strokeWeight = 0;
            try {
                r.place(f);
                r.fit(FitOptions.PROPORTIONALLY);
                r.fit(FitOptions.CENTER_CONTENT);
            } catch (e) {}
            return r;
        }

        function addText(bounds, txt, ps, capCenter) {
            var tf = p1.textFrames.add();
            tf.geometricBounds = bounds;
            tf.contents = txt;
            tf.parentStory.texts[0].appliedParagraphStyle = ps;
            tf.textFramePreferences.verticalJustification = VerticalJustification.CENTER_ALIGN;
            if (capCenter) tf.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT;
            return tf;
        }

        function addCropLine(x1, y1, x2, y2) {
            var ln = p1.graphicLines.add();
            ln.paths[0].entirePath = [[x1, y1], [x2, y2]];
            ln.strokeColor = C_CROP;
            ln.strokeWeight = 0.2;
        }

        // Grid math: 3 x 4 of 64x64 mm labels with 2.0 mm gap -> centered on A4 (210 x 297 mm)
        var lw   = CFG.label_width_mm;   // 64.0
        var lh   = CFG.label_height_mm;  // 64.0
        var cols = CFG.cols;             // 3
        var rows = CFG.rows;             // 4
        var gap  = CFG.gap_mm;           // 2.0

        var gridW = cols * lw + (cols - 1) * gap; // 196.0 mm
        var gridH = rows * lh + (rows - 1) * gap; // 262.0 mm
        var startX = (210.0 - gridW) / 2.0;       // 7.0 mm
        var startY = (297.0 - gridH) / 2.0;       // 17.5 mm

        // Subtle sheet info caption in top margin
        addText([6.0, startX, 12.0, startX + gridW],
            "Tiny Arc Buddy · 12× Deckel-Etiketten (" + lw + " × " + lh + " mm) für 7,5 × 7,5 × 3 cm Boxen · 100 % Skalierung drucken",
            PS_NOTE, false);

        // Crisp outer crop marks along all 4 sides of the 3x4 grid!
        for (var c = 0; c < cols; c++) {
            var cx1 = startX + c * (lw + gap);
            var cx2 = cx1 + lw;
            addCropLine(cx1, startY - 4.0, cx1, startY - 1.0);
            addCropLine(cx2, startY - 4.0, cx2, startY - 1.0);
            addCropLine(cx1, startY + gridH + 1.0, cx1, startY + gridH + 4.0);
            addCropLine(cx2, startY + gridH + 1.0, cx2, startY + gridH + 4.0);
        }
        for (var r = 0; r < rows; r++) {
            var ry1 = startY + r * (lh + gap);
            var ry2 = ry1 + lh;
            addCropLine(startX - 4.0, ry1, startX - 1.0, ry1);
            addCropLine(startX - 4.0, ry2, startX - 1.0, ry2);
            addCropLine(startX + gridW + 1.0, ry1, startX + gridW + 4.0, ry1);
            addCropLine(startX + gridW + 1.0, ry2, startX + gridW + 4.0, ry2);
        }

        // Render all 12 labels
        for (var row = 0; row < rows; row++) {
            for (var col = 0; col < cols; col++) {
                var x = startX + col * (lw + gap);
                var y = startY + row * (lh + gap);

                // 1. Full purple base card with subtle crisp border
                addRect([y, x, y + lh, x + lw], C_PURPLE, C_BORDER, 0.25, 0);

                // 2. Pure white top band for HTL Kaindorf logo (keeps violet tower crisp!)
                addRect([y, x, y + 14.5, x + lw], C_PAPER, C_NONE, 0, 0);
                addRect([y + 14.5, x, y + 15.6, x + lw], C_GOLD, C_NONE, 0, 0);
                placeSVG("htl-kaindorf/HTL_Kaindorf_Logo.svg", [y + 2.0, x + 9.0, y + 12.6, x + lw - 9.0]);

                // 3. Golden Girls' Day badge pill
                addRect([y + 17.6, x + 7.0, y + 21.6, x + lw - 7.0], C_GOLD, C_NONE, 0, 2.0);
                addText([y + 17.6, x + 7.0, y + 21.6, x + lw - 7.0], CFG.event_title, PS_BADGE, true);

                // 4. Cute Tiny Arc Buddy Retro Icon + Bold Italic Title!
                placeSVG("icons/icon_tiny_arc_buddy.svg", [y + 23.6, x + 26.5, y + 34.6, x + 37.5]);
                addText([y + 35.0, x + 3.0, y + 41.2, x + lw - 3.0], CFG.product_title, PS_TITLE, false);

                // 5. Crisp White Name Box ("Chef-Ingenieurin:")
                addRect([y + 42.6, x + 4.5, y + 57.2, x + lw - 4.5], C_PAPER, C_GOLD, 0.45, 1.8);
                addText([y + 43.8, x + 6.5, y + 47.8, x + lw - 6.5], CFG.student_role + ":", PS_NAME, false);
                addRect([y + 54.0, x + 6.5, y + 54.35, x + lw - 6.5], C_BORDER, C_NONE, 0, 0);

                // 6. Subtle HTL URL footer
                addText([y + 58.6, x + 4.0, y + 62.6, x + lw - 4.0], CFG.school_url, PS_URL, false);
            }
        }

        doc.save(OUT_INDD);

    } finally {
        app.scriptPreferences.enableRedraw = prevRedraw;
        app.scriptPreferences.userInteractionLevel = UserInteractionLevels.INTERACT_WITH_ALL;
    }

    alert("Fertig! 12× Deckel-Etiketten (64 × 64 mm) auf A4 gespeichert unter:\n" + OUT_INDD.fsName);
})();
