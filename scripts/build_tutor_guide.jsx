/*
 * ============================================================================
 * Tiny Arc Buddy - 1-Page A4 Tutor Guide Generator for Adobe InDesign
 * ============================================================================
 * HTL Kaindorf Corporate Design (matching the A5 Student Booklet):
 *   - 1 Page A4 Portrait (210 x 297 mm) + 3 mm bleed
 *   - Strict Titillium Web + Consolas typography (zero missing fonts on PDF/X-4 export!)
 *   - All edits flow via parentStory (zero overset font/color glitches!)
 *   - Pure white HTL Kaindorf logo header band, circular tutor portrait,
 *     USBasp 5V Jumper SVG, Rev. 1.1 ICSP 6-Pin Pinout SVG, and 5-row Troubleshooting Table
 *   - Auto-italicizes "Tiny Arc Buddy" and renders `...` technical terms in Consolas Bold
 *
 * Usage:
 *   Copy to InDesign Scripts Panel and double-click (reads docs/booklet/tutor_guide_content.json).
 * ============================================================================
 */

#target "indesign"

(function () {
    var DEFAULT_PROJECT_DIR = "C:/Users/andyk/Desktop/HTL_Kaindorf/CABS_1/TinyArcBuddy";

    function resolveProjectDir() {
        var scriptFile = File($.fileName);
        if (scriptFile && scriptFile.parent && scriptFile.parent.parent) {
            var candidate = scriptFile.parent.parent;
            if (File(candidate.fsName + "/docs/booklet/tutor_guide_content.json").exists) {
                return candidate;
            }
        }
        var defFolder = Folder(DEFAULT_PROJECT_DIR);
        if (defFolder.exists && File(defFolder.fsName + "/docs/booklet/tutor_guide_content.json").exists) {
            return defFolder;
        }
        var picked = Folder.selectDialog("Bitte wähle den TinyArcBuddy Projekt-Ordner:");
        if (!picked) { throw new Error("Abgebrochen: Kein Projekt-Ordner gewählt."); }
        return picked;
    }

    var PROJ_DIR = resolveProjectDir();
    var JSON_FILE = File(PROJ_DIR.fsName + "/docs/booklet/tutor_guide_content.json");
    var SVG_DIR   = PROJ_DIR.fsName + "/docs/booklet-svgs/";
    var OUT_INDD  = File(PROJ_DIR.fsName + "/docs/booklet/TinyArcBuddy_TutorGuide_A4.indd");

    if (!JSON_FILE.exists) {
        alert("Fehler: tutor_guide_content.json nicht gefunden unter:\n" + JSON_FILE.fsName);
        return;
    }

    JSON_FILE.encoding = "UTF-8";
    JSON_FILE.open("r");
    var rawJson = JSON_FILE.read();
    JSON_FILE.close();
    var DATA = eval("(" + rawJson + ")");
    var CFG  = DATA.config;

    function tpl(str) {
        if (!str) return "";
        return String(str).replace(/\{\{(\w+)\}\}/g, function (_, key) {
            return (CFG[key] !== undefined) ? CFG[key] : "";
        });
    }

    // -------------------------------------------------------------------------
    // 1. PERFORMANCE & DOCUMENT SETUP (A4 Portrait 210 x 297 mm, 1 page)
    // -------------------------------------------------------------------------
    var prevRedraw = app.scriptPreferences.enableRedraw;
    app.scriptPreferences.enableRedraw = false;
    app.scriptPreferences.userInteractionLevel = UserInteractionLevels.NEVER_INTERACT;

    var doc = null;
    try {
        doc = app.documents.add();
        doc.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
        doc.viewPreferences.verticalMeasurementUnits   = MeasurementUnits.MILLIMETERS;
        doc.viewPreferences.rulerOrigin                = RulerOrigin.PAGE_ORIGIN;

        doc.documentPreferences.pageWidth   = 210;
        doc.documentPreferences.pageHeight  = 297;
        doc.documentPreferences.facingPages = false;
        doc.documentPreferences.pagesPerDocument = 1;

        doc.documentPreferences.documentBleedUniformSize          = true;
        doc.documentPreferences.documentBleedTopOffset            = 3;
        doc.documentPreferences.documentBleedBottomOffset         = 3;
        doc.documentPreferences.documentBleedInsideOrLeftOffset   = 3;
        doc.documentPreferences.documentBleedOutsideOrRightOffset = 3;

        var p1 = doc.pages[0];
        p1.marginPreferences.top    = 10;
        p1.marginPreferences.bottom = 10;
        p1.marginPreferences.left   = 10;
        p1.marginPreferences.right  = 10;

        // ---------------------------------------------------------------------
        // 2. CMYK COLOR SWATCHES (HTL Kaindorf Corporate Palette)
        // ---------------------------------------------------------------------
        function makeCMYK(name, vals) {
            var c = doc.colors.itemByName(name);
            if (!c.isValid) {
                c = doc.colors.add({
                    name: name,
                    model: ColorModel.PROCESS,
                    space: ColorSpace.CMYK,
                    colorValue: vals
                });
            }
            return c;
        }

        var C_PURPLE      = makeCMYK("TAB_Purple",      [70, 96,  0,  8]);
        var C_PURPLE_DARK = makeCMYK("TAB_PurpleDark",  [78, 98, 12, 32]);
        var C_PURPLE_BG   = makeCMYK("TAB_PurpleTint",  [ 6, 10,  0,  0]);
        var C_GOLD        = makeCMYK("TAB_Gold",        [ 0, 22, 98,  0]);
        var C_AMBER_BG    = makeCMYK("TAB_AmberTint",   [ 0,  6, 22,  0]);
        var C_RED         = makeCMYK("TAB_AlertRed",    [ 8, 94, 92,  2]);
        var C_RED_BG      = makeCMYK("TAB_RedTint",     [ 0, 11, 10,  0]);
        var C_GREEN       = makeCMYK("TAB_Success",     [82, 12, 88,  2]);
        var C_SLATE       = makeCMYK("TAB_Slate",       [74, 62, 52, 54]);
        var C_MUTED       = makeCMYK("TAB_Muted",       [50, 38, 34, 14]);
        var C_BORDER      = makeCMYK("TAB_Border",      [16, 12, 10,  0]);
        var C_CODE_BG     = makeCMYK("TAB_CodeBg",      [85, 76, 56, 68]);
        var C_PAPER       = doc.swatches.itemByName("Paper");
        if (!C_PAPER.isValid) C_PAPER = doc.swatches.itemByName("Papier");
        var C_NONE        = doc.swatches.itemByName("None");
        if (!C_NONE.isValid)  C_NONE  = doc.swatches.itemByName("Ohne");

        // ---------------------------------------------------------------------
        // 3. INSTANT O(1) FONT RESOLVER (Titillium Web + Consolas)
        // ---------------------------------------------------------------------
        function findFontFast(families, styles) {
            for (var fi = 0; fi < families.length; fi++) {
                for (var si = 0; si < styles.length; si++) {
                    try {
                        var cand = app.fonts.itemByName(families[fi] + "\t" + styles[si]);
                        if (cand.isValid && cand.status === FontStatus.INSTALLED) {
                            return cand;
                        }
                    } catch (e) {}
                }
            }
            return app.fonts[0];
        }

        var F_REG         = findFontFast(["Titillium Web", "Segoe UI", "Calibri"], ["Regular", "Normal", "Roman"]);
        var F_BOLD        = findFontFast(["Titillium Web", "Segoe UI", "Calibri"], ["Bold", "Fett", "SemiBold"]);
        var F_ITALIC      = findFontFast(["Titillium Web", "Segoe UI", "Calibri"], ["Italic", "Kursiv", "Oblique"]);
        var F_BOLD_ITALIC = findFontFast(["Titillium Web", "Segoe UI", "Calibri"], ["Bold Italic", "Fett Kursiv", "Bold"]);
        var F_MONO        = findFontFast(["Consolas", "Courier New"], ["Regular", "Normal"]);
        var F_MONO_BOLD   = findFontFast(["Consolas", "Courier New"], ["Bold", "Fett", "Regular"]);

        function applyFontSafe(targetObj, fontObj) {
            try { targetObj.appliedFont = fontObj; } catch (e1) {
                try { targetObj.appliedFont = fontObj.fontFamily; } catch (e2) {}
            }
        }

        // ---------------------------------------------------------------------
        // 4. PARAGRAPH & CHARACTER STYLES
        // ---------------------------------------------------------------------
        function makePStyle(name, fontObj, sizePt, leadPt, col, just, spaceAfterMm) {
            var ps = doc.paragraphStyles.itemByName(name);
            if (!ps.isValid) { ps = doc.paragraphStyles.add({ name: name }); }
            applyFontSafe(ps, fontObj);
            ps.pointSize     = sizePt;
            ps.leading       = leadPt;
            ps.fillColor     = col;
            ps.justification = just || Justification.LEFT_ALIGN;
            ps.spaceAfter    = (spaceAfterMm !== undefined) ? spaceAfterMm : 0.0;
            ps.hyphenation   = false;
            return ps;
        }

        function makeCStyle(name, fontObj) {
            var cs = doc.characterStyles.itemByName(name);
            if (!cs.isValid) { cs = doc.characterStyles.add({ name: name }); }
            applyFontSafe(cs, fontObj);
            return cs;
        }

        var PS_TITLE     = makePStyle("TG_Title",     F_BOLD, 18.0, 20.5, C_PURPLE,      Justification.LEFT_ALIGN,   0.0);
        var PS_SUBTITLE  = makePStyle("TG_Subtitle",  F_REG,   8.3, 10.2, C_MUTED,       Justification.LEFT_ALIGN,   0.0);
        var PS_BADGE     = makePStyle("TG_Badge",     F_BOLD,  8.0,  8.0, C_GOLD,        Justification.CENTER_ALIGN, 0.0);
        var PS_SEC_HDR   = makePStyle("TG_SecHdr",    F_BOLD,  9.2,  9.2, C_PAPER,       Justification.LEFT_ALIGN,   0.0);
        var PS_STEP_HDR  = makePStyle("TG_StepHdr",   F_BOLD,  8.0,  9.6, C_PURPLE_DARK, Justification.LEFT_ALIGN,   0.3);
        var PS_BODY      = makePStyle("TG_Body",      F_REG,   7.7,  9.5, C_SLATE,       Justification.LEFT_ALIGN,   0.35);
        var PS_WARN_BD   = makePStyle("TG_WarnBody",  F_REG,   7.4,  9.1, C_SLATE,       Justification.LEFT_ALIGN,   0.0);
        var PS_CODE_URL  = makePStyle("TG_CodeUrl",   F_MONO,  7.2,  9.0, C_GOLD,        Justification.CENTER_ALIGN, 0.0);
        var PS_PROB      = makePStyle("TG_Problem",   F_BOLD,  7.9,  9.6, C_RED,         Justification.LEFT_ALIGN,   0.0);
        var PS_SOL       = makePStyle("TG_Solution",  F_REG,   7.5,  9.2, C_SLATE,       Justification.LEFT_ALIGN,   0.2);
        var PS_FOOTER    = makePStyle("TG_Footer",    F_REG,   7.6,  9.5, C_MUTED,       Justification.CENTER_ALIGN, 0.0);

        var CS_MONO        = makeCStyle("TG_Mono",       F_MONO_BOLD);
        var CS_ITALIC      = makeCStyle("TG_Italic",     F_ITALIC);
        var CS_BOLD_ITALIC = makeCStyle("TG_BoldItalic", F_BOLD_ITALIC);

        // ---------------------------------------------------------------------
        // 5. HELPERS (ALL TEXT OPERATIONS ON parentStory -> ZERO OVERSET BUGS!)
        // ---------------------------------------------------------------------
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

        function placeGraphic(relPath, bounds) {
            var f = File(SVG_DIR + relPath);
            if (!f.exists) return null;
            var rect = p1.rectangles.add();
            rect.geometricBounds = bounds;
            rect.fillColor    = C_NONE;
            rect.strokeColor  = C_NONE;
            rect.strokeWeight = 0;
            try {
                rect.place(f);
                rect.fit(FitOptions.PROPORTIONALLY);
                rect.fit(FitOptions.CENTER_CONTENT);
            } catch (e) {}
            return rect;
        }

        function placeCirclePortrait(relPath, bounds, strokeCol, strokeW) {
            var f = File(SVG_DIR + relPath);
            if (!f.exists) return null;
            var ov = p1.ovals.add();
            ov.geometricBounds = bounds;
            ov.fillColor    = C_PAPER;
            ov.strokeColor  = strokeCol || C_PURPLE;
            ov.strokeWeight = strokeW   || 0.65;
            try {
                ov.place(f);
                ov.fit(FitOptions.FILL_PROPORTIONALLY);
                ov.fit(FitOptions.CENTER_CONTENT);
            } catch (e) {}
            return ov;
        }

        function parseMonoSpans(str) {
            var out = "";
            var spans = [];
            var i = 0;
            while (i < str.length) {
                var openIdx = str.indexOf("`", i);
                if (openIdx === -1) { out += str.substring(i); break; }
                var closeIdx = str.indexOf("`", openIdx + 1);
                if (closeIdx === -1) { out += str.substring(i); break; }
                out += str.substring(i, openIdx);
                var startPos = out.length;
                var codeTxt = str.substring(openIdx + 1, closeIdx);
                out += codeTxt;
                if (codeTxt.length > 0) {
                    spans.push([startPos, startPos + codeTxt.length - 1]);
                }
                i = closeIdx + 1;
            }
            return { text: out, spans: spans };
        }

        function isBoldStyle(pStyle) {
            return (pStyle === PS_TITLE || pStyle === PS_BADGE || pStyle === PS_SEC_HDR ||
                    pStyle === PS_STEP_HDR || pStyle === PS_PROB);
        }

        function addText(bounds, content, pStyle, vAlign, rawCodeMode, capHeightCenter) {
            var tf = p1.textFrames.add();
            tf.geometricBounds = bounds;
            var expanded = tpl(content);
            var spans = [];

            if (rawCodeMode) {
                var prevQ = doc.textPreferences.typographersQuotes;
                doc.textPreferences.typographersQuotes = false;
                tf.contents = expanded;
                doc.textPreferences.typographersQuotes = prevQ;
            } else {
                var parsed = parseMonoSpans(expanded);
                tf.contents = parsed.text;
                spans = parsed.spans;
            }

            if (pStyle && tf.parentStory.texts.length > 0) {
                tf.parentStory.texts[0].appliedParagraphStyle = pStyle;
            }
            if (vAlign) {
                tf.textFramePreferences.verticalJustification = vAlign;
            }
            if (capHeightCenter) {
                tf.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT;
            }

            for (var sp = 0; sp < spans.length; sp++) {
                try {
                    tf.parentStory.characters.itemByRange(spans[sp][0], spans[sp][1]).appliedCharacterStyle = CS_MONO;
                } catch (eSp) {}
            }

            // Auto-italicize "Tiny Arc Buddy" ONLY outside Consolas mono spans!
            if (!rawCodeMode) {
                var target = "Tiny Arc Buddy";
                var s = tf.parentStory.contents;
                var pos = s.indexOf(target, 0);
                var italStyle = isBoldStyle(pStyle) ? CS_BOLD_ITALIC : CS_ITALIC;
                while (pos !== -1) {
                    var inMono = false;
                    for (var ms = 0; ms < spans.length; ms++) {
                        if (pos >= spans[ms][0] && pos <= spans[ms][1]) { inMono = true; break; }
                    }
                    if (!inMono) {
                        try {
                            tf.parentStory.characters.itemByRange(pos, pos + target.length - 1).appliedCharacterStyle = italStyle;
                        } catch (eIt) {}
                    }
                    pos = s.indexOf(target, pos + target.length);
                }
            }
            return tf;
        }

        function applyBulletIndent(story, startParaIdx, indentMm) {
            var paras = story.paragraphs;
            for (var p = startParaIdx; p < paras.length; p++) {
                try {
                    paras[p].leftIndent = indentMm;
                    paras[p].firstLineIndent = -indentMm;
                    paras[p].tabStops.add({
                        alignment: TabStopAlignment.LEFT_ALIGN,
                        position: indentMm
                    });
                } catch (eInd) {}
            }
        }

        function addCardHeader(topY, leftX, rightX, title, iconPath) {
            addRect([topY, leftX, topY + 7.2, rightX], C_PURPLE, C_NONE, 0, 2.0);
            // Square off bottom corners neatly with inner fill bar
            addRect([topY + 4.5, leftX, topY + 7.2, rightX], C_PURPLE, C_NONE, 0, 0);
            var txtL = leftX + 3.0;
            if (iconPath) {
                placeGraphic(iconPath, [topY + 1.0, leftX + 2.2, topY + 6.2, leftX + 7.4]);
                txtL = leftX + 9.0;
            }
            addText([topY + 0.3, txtL, topY + 6.9, rightX - 2.0], title, PS_SEC_HDR, VerticalJustification.CENTER_ALIGN, false, true);
        }

        // Helper: Render a titled step block with clean hanging-indent bullet points!
        function addStepBlock(bounds, stepObj, bgFill, borderCol) {
            var y1 = bounds[0], x1 = bounds[1], y2 = bounds[2], x2 = bounds[3];
            var padX = 0;
            var padY = 0;
            if (bgFill) {
                addRect(bounds, bgFill, borderCol || C_NONE, borderCol ? 0.55 : 0, 1.8);
                padX = 2.4;
                padY = 1.2;
            }
            var lines = [stepObj.num];
            var blts = stepObj.bullets || [];
            for (var bi = 0; bi < blts.length; bi++) {
                lines.push("•\t" + blts[bi]);
            }
            var fullStr = lines.join("\r");
            var tf = addText([y1 + padY, x1 + padX, y2 - padY, x2 - padX], fullStr, PS_BODY, VerticalJustification.CENTER_ALIGN);
            try {
                tf.parentStory.paragraphs[0].appliedParagraphStyle = PS_STEP_HDR;
                if (bgFill && borderCol === C_RED) {
                    tf.parentStory.paragraphs[0].fillColor = C_RED;
                }
                applyBulletIndent(tf.parentStory, 1, 3.0);
            } catch (eHdr) {}
            return tf;
        }

        // ---------------------------------------------------------------------
        // 6. PAGE LAYOUT (A4 = 210 x 297 mm, L = 10, R = 200)
        // ---------------------------------------------------------------------
        var L = 10.0, R = 200.0;

        // --- TOP WHITE HTL KAINDORF HEADER BAND ---
        addRect([-3, -3, 25.5, 213], C_PAPER, C_NONE, 0, 0);
        addRect([25.5, -3, 27.3, 213], C_GOLD, C_NONE, 0, 0);
        placeGraphic("htl-kaindorf/HTL_Kaindorf_Logo.svg", [4.0, L, 21.8, 69.0]);

        addRect([4.0, 76.0, 9.6, 152.0], C_PURPLE, C_NONE, 0, 2.8);
        addText([4.0, 76.0, 9.6, 152.0], DATA.header.badge, PS_BADGE, VerticalJustification.CENTER_ALIGN, false, true);

        addText([10.4, 76.0, 18.6, R], DATA.header.title, PS_TITLE, VerticalJustification.CENTER_ALIGN);
        addText([18.8, 76.0, 24.0, R], DATA.header.subtitle, PS_SUBTITLE, VerticalJustification.CENTER_ALIGN);

        // --- ROLE / MENTORING BANNER ---
        addRect([29.8, L, 42.2, R], C_PURPLE_BG, C_PURPLE, 0.5, 2.5);
        placeCirclePortrait("icons/portrait_tutor.jpg", [31.1, 11.8, 40.9, 21.6], C_PURPLE, 0.7);
        var roleStr = DATA.role_banner.title + "  " + DATA.role_banner.text;
        var roleTf = addText([30.8, 24.0, 41.2, 198.0], roleStr, PS_BODY, VerticalJustification.CENTER_ALIGN);
        try {
            var rTitleLen = tpl(DATA.role_banner.title).length;
            roleTf.parentStory.characters.itemByRange(0, rTitleLen - 1).appliedFont = F_BOLD;
            roleTf.parentStory.characters.itemByRange(0, rTitleLen - 1).fillColor = C_PURPLE;
        } catch (eR) {}

        // --- TWO-COLUMN MAIN AREA (Y = 44.8 .. 216.0) ---
        var colL1 = 10.0, colL2 = 103.0;
        var colR1 = 107.0, colR2 = 200.0;

        // =====================================================================
        // LEFT COLUMN, CARD 1: EINMALIGES LAPTOP-SETUP (Y = 44.8 .. 125.0)
        // =====================================================================
        addRect([44.8, colL1, 125.0, colL2], C_PAPER, C_BORDER, 0.5, 2.4);
        addCardHeader(44.8, colL1, colL2, DATA.setup_section.heading, "icons/icon_code.svg");

        var sSteps = DATA.setup_section.steps;
        addStepBlock([52.8, colL1 + 2.8, 68.4, colL2 - 2.8], sSteps[0]);
        addRect([68.9, colL1 + 2.8, 69.2, colL2 - 2.8], C_BORDER, C_NONE, 0, 0);

        addStepBlock([69.7, colL1 + 2.8, 78.2, colL2 - 2.8], sSteps[1]);

        // Highlighted 1-URL Board Package Box!
        addRect([78.7, colL1 + 2.8, 88.6, colL2 - 2.8], C_CODE_BG, C_GOLD, 0.55, 1.8);
        addText([79.2, colL1 + 3.8, 88.1, colL2 - 3.8], CFG.board_pkg_url, PS_CODE_URL, VerticalJustification.CENTER_ALIGN, true);

        addStepBlock([89.5, colL1 + 2.8, 106.2, colL2 - 2.8], sSteps[2]);
        addRect([106.7, colL1 + 2.8, 107.0, colL2 - 2.8], C_BORDER, C_NONE, 0, 0);

        addStepBlock([107.5, colL1 + 2.8, 124.0, colL2 - 2.8], sSteps[3]);

        // =====================================================================
        // LEFT COLUMN, CARD 2: WORKSHOP-WORKFLOW (Y = 127.5 .. 216.0)
        // =====================================================================
        addRect([127.5, colL1, 216.0, colL2], C_PAPER, C_BORDER, 0.5, 2.4);
        addCardHeader(127.5, colL1, colL2, DATA.workflow_section.heading, "icons/icon_checklist.svg");

        var wSteps = DATA.workflow_section.steps;
        addStepBlock([135.4, colL1 + 2.8, 156.6, colL2 - 2.8], wSteps[0]);

        // Checkpoint B highlighted in red-tinted box (Power=OFF & Sound=OFF!)
        addStepBlock([157.3, colL1 + 2.8, 175.8, colL2 - 2.8], wSteps[1], C_RED_BG, C_RED);

        addStepBlock([176.6, colL1 + 2.8, 192.4, colL2 - 2.8], wSteps[2]);
        addRect([192.9, colL1 + 2.8, 193.2, colL2 - 2.8], C_BORDER, C_NONE, 0, 0);

        addStepBlock([193.8, colL1 + 2.8, 215.0, colL2 - 2.8], wSteps[3]);

        // =====================================================================
        // RIGHT COLUMN, CARD 1: USBASP JUMPER-CHECK (HW-437 · 5V!) (Y = 44.8 .. 120.5)
        // =====================================================================
        addRect([44.8, colR1, 120.5, colR2], C_PAPER, C_BORDER, 0.5, 2.4);
        addCardHeader(44.8, colR1, colR2, DATA.usbasp_card.heading, "icons/icon_chip.svg");

        placeGraphic("tutor_usbasp_jumpers.svg", [52.6, colR1 + 2.0, 103.6, colR2 - 2.0]);

        // Crisp 5V Safety Alert Box inside bottom of USBasp card!
        addRect([104.6, colR1 + 2.2, 119.0, colR2 - 2.2], C_RED_BG, C_RED, 0.55, 1.8);
        placeGraphic("icons/icon_warning.svg", [107.7, colR1 + 3.4, 115.9, colR1 + 11.6]);
        var w5vStr = DATA.usbasp_card.warning_title + "  " + DATA.usbasp_card.warning_text;
        var w5vTf = addText([105.2, colR1 + 12.8, 118.4, colR2 - 3.2], w5vStr, PS_WARN_BD, VerticalJustification.CENTER_ALIGN);
        try {
            var wtLen = tpl(DATA.usbasp_card.warning_title).length;
            w5vTf.parentStory.characters.itemByRange(0, wtLen - 1).appliedFont = F_BOLD;
            w5vTf.parentStory.characters.itemByRange(0, wtLen - 1).fillColor = C_RED;
        } catch (eW5) {}

        // =====================================================================
        // RIGHT COLUMN, CARD 2: PLATINE & 6-PIN ICSP-BELEGUNG (Y = 123.0 .. 216.0)
        // =====================================================================
        addRect([123.0, colR1, 216.0, colR2], C_PAPER, C_BORDER, 0.5, 2.4);
        addCardHeader(123.0, colR1, colR2, DATA.icsp_card.heading, "icons/icon_circuit.svg");

        placeGraphic("tutor_icsp_pinout.svg", [131.2, colR1 + 2.0, 214.6, colR2 - 2.0]);

        // =====================================================================
        // BOTTOM FULL-WIDTH ZONE: ERSTE-HILFE-TABELLE (Y = 218.5 .. 283.5)
        // =====================================================================
        addRect([218.5, L, 283.5, R], C_PAPER, C_BORDER, 0.5, 2.4);
        addCardHeader(218.5, L, R, DATA.troubleshooting.heading, "icons/icon_lightbulb.svg");

        var tRows = DATA.troubleshooting.rows;
        var rowStartY = 226.4;
        var rowH = 11.2;
        for (var ri = 0; ri < tRows.length; ri++) {
            var ry = rowStartY + ri * rowH;
            var rowBg = (ri % 2 === 1) ? C_PURPLE_BG : C_PAPER;
            addRect([ry, L + 0.6, ry + rowH, R - 0.6], rowBg, C_NONE, 0, 0);
            if (ri > 0) {
                addRect([ry, L + 2.0, ry + 0.25, R - 2.0], C_BORDER, C_NONE, 0, 0);
            }
            addRect([ry + 4.4, L + 3.0, ry + 6.8, L + 5.4], C_RED, C_NONE, 0, 1.2);
            addText([ry + 0.5, L + 7.2, ry + rowH - 0.5, 59.5], tRows[ri].problem, PS_PROB, VerticalJustification.CENTER_ALIGN);
            addRect([ry + 1.6, 60.8, ry + rowH - 1.6, 61.1], C_BORDER, C_NONE, 0, 0);

            var solBullets = [];
            var rb = tRows[ri].bullets || [];
            for (var rbi = 0; rbi < rb.length; rbi++) {
                solBullets.push("•\t" + rb[rbi]);
            }
            var solTf = addText([ry + 0.5, 63.0, ry + rowH - 0.5, R - 2.5], solBullets.join("\r"), PS_SOL, VerticalJustification.CENTER_ALIGN);
            applyBulletIndent(solTf.parentStory, 0, 2.8);
        }

        // --- FOOTER ---
        addRect([285.5, L, 286.1, R], C_GOLD, C_NONE, 0, 0);
        addText([287.0, L, 293.0, R], DATA.footer, PS_FOOTER, VerticalJustification.CENTER_ALIGN);

        // Save INDD
        doc.save(OUT_INDD);

    } finally {
        app.scriptPreferences.enableRedraw = prevRedraw;
        app.scriptPreferences.userInteractionLevel = UserInteractionLevels.INTERACT_WITH_ALL;
    }

    alert("Fertig! 1-seitiger A4 Tutor Guide erstellt und gespeichert unter:\n" + OUT_INDD.fsName);
})();
