/**
 * =========================================================================================
 * TINY ARC BUDDY - ADOBE INDESIGN 2027 BOOKLET GENERATOR (A5 Portrait, 16 Pages, 3mm Bleed)
 * =========================================================================================
 * HTL Kaindorf Edition (Iteration 5 - Final Polish: Descender-Safe Headers, Red Safety Box,
 * Icon-Aligned Intros, Page 3 Icons, Equal-Size Step 1 Board, Festive Page 15 + Glossary)
 *
 * HOW TO RUN IN ADOBE INDESIGN (2024 / 2025 / 2026 / 2027):
 *   1. Open Adobe InDesign.
 *   2. Copy this script into:
 *      C:\Users\<USER>\AppData\Roaming\Adobe\InDesign\Version 22.0\de_DE\Scripts\Scripts Panel\
 *   3. Double-click build_booklet.jsx in Window -> Utilities -> Scripts.
 *   4. InDesign generates docs/booklet/TinyArcBuddy_Booklet_A5.indd in ~5-15 seconds.
 * =========================================================================================
 */

#target "indesign"

var REPO_ROOT_OVERRIDE = "";

(function () {
    // -------------------------------------------------------------------------
    // 1. RESOLVE REPOSITORY PATH & LOAD JSON CONTENT (ES3-safe!)
    // -------------------------------------------------------------------------
    var scriptFile = File($.fileName);
    var repoFolder = (REPO_ROOT_OVERRIDE !== "")
        ? Folder(REPO_ROOT_OVERRIDE)
        : scriptFile.parent.parent;

    var jsonFile = File(repoFolder.fsName + "/docs/booklet/booklet_content.json");
    if (!jsonFile.exists) {
        var defaultFolder = Folder("C:/Users/andyk/Desktop/HTL_Kaindorf/CABS_1/TinyArcBuddy");
        if (defaultFolder.exists && File(defaultFolder.fsName + "/docs/booklet/booklet_content.json").exists) {
            repoFolder = defaultFolder;
            jsonFile = File(repoFolder.fsName + "/docs/booklet/booklet_content.json");
        }
    }
    if (!jsonFile.exists) {
        var picked = Folder.selectDialog("Bitte wähle den TinyArcBuddy-Projektordner aus:");
        if (!picked) { return; }
        repoFolder = picked;
        jsonFile = File(repoFolder.fsName + "/docs/booklet/booklet_content.json");
        if (!jsonFile.exists) {
            alert("booklet_content.json nicht gefunden unter:\n" + jsonFile.fsName);
            return;
        }
    }

    var svgBase = repoFolder.fsName + "/docs/booklet-svgs/";

    jsonFile.encoding = "UTF-8";
    jsonFile.open("r");
    var rawJson = jsonFile.read();
    jsonFile.close();

    var DATA = eval("(" + rawJson + ")");
    var CFG = DATA.config;

    function tpl(str) {
        if (!str) { return ""; }
        var out = String(str);
        for (var k in CFG) {
            if (CFG.hasOwnProperty(k)) {
                var re = new RegExp("\\{\\{" + k + "\\}\\}", "g");
                out = out.replace(re, CFG[k]);
            }
        }
        return out;
    }

    // -------------------------------------------------------------------------
    // 2. CREATE A5 PORTRAIT 16-PAGE DOCUMENT WITH 3 MM PRINT BLEED
    // -------------------------------------------------------------------------
    var prevRedraw = app.scriptPreferences.enableRedraw;
    var prevInteract = app.scriptPreferences.userInteractionLevel;
    app.scriptPreferences.enableRedraw = false;
    app.scriptPreferences.userInteractionLevel = UserInteractionLevels.NEVER_INTERACT;

    try {
    var doc = app.documents.add();

    doc.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
    doc.viewPreferences.verticalMeasurementUnits = MeasurementUnits.MILLIMETERS;
    doc.viewPreferences.rulerOrigin = RulerOrigin.PAGE_ORIGIN;

    with (doc.documentPreferences) {
        pageWidth = 148;
        pageHeight = 210;
        facingPages = true;
        pagesPerDocument = 16;
        documentBleedUniformSize = true;
        documentBleedTopOffset = 3;
        documentBleedBottomOffset = 3;
        documentBleedInsideOrLeftOffset = 3;
        documentBleedOutsideOrRightOffset = 3;
    }

    var L = 8.0;
    var R = 140.0;

    var master = doc.masterSpreads[0];
    for (var mp = 0; mp < master.pages.length; mp++) {
        with (master.pages[mp].marginPreferences) {
            top = 12; bottom = 11; left = L; right = L;
        }
    }
    for (var pi = 0; pi < doc.pages.length; pi++) {
        with (doc.pages[pi].marginPreferences) {
            top = 12; bottom = 11; left = L; right = L;
        }
    }

    // -------------------------------------------------------------------------
    // 3. PRINT-READY CMYK COLOR SWATCHES
    // -------------------------------------------------------------------------
    function makeCMYK(name, vals) {
        var sw = doc.colors.itemByName(name);
        if (!sw.isValid) {
            sw = doc.colors.add({
                name: name,
                model: ColorModel.PROCESS,
                space: ColorSpace.CMYK,
                colorValue: vals
            });
        }
        return sw;
    }

    var C_PURPLE      = makeCMYK("TAB_Purple",      [68, 95,  0, 12]);
    var C_PURPLE_DARK = makeCMYK("TAB_PurpleDark",  [76, 98, 12, 32]);
    var C_PURPLE_BG   = makeCMYK("TAB_PurpleBg",    [ 7, 11,  0,  0]);
    var C_GOLD        = makeCMYK("TAB_Gold",        [ 0, 22, 98,  0]);
    var C_AMBER_BG    = makeCMYK("TAB_AmberBg",     [ 0,  6, 20,  0]);
    var C_RED         = makeCMYK("TAB_Red",         [ 0, 92, 85,  5]);
    var C_RED_BG      = makeCMYK("TAB_RedBg",       [ 0,  8,  7,  0]);
    var C_GREEN       = makeCMYK("TAB_Green",       [76,  0, 86, 12]);
    var C_GREEN_BG    = makeCMYK("TAB_GreenBg",     [10,  0, 14,  0]);
    var C_SLATE       = makeCMYK("TAB_Slate",       [15, 10,  5, 78]);
    var C_MUTED       = makeCMYK("TAB_Muted",       [ 8,  4,  0, 48]);
    var C_BORDER      = makeCMYK("TAB_Border",      [10,  6,  4, 10]);
    var C_CODE_BG     = makeCMYK("TAB_CodeBg",      [82, 68, 52, 65]);
    var C_PAPER       = makeCMYK("TAB_White",       [ 0,  0,  0,  0]);
    var C_NONE        = doc.swatches.itemByName("None");
    if (!C_NONE.isValid) { C_NONE = doc.swatches.itemByName("Ohne"); }
    if (!C_NONE.isValid) { C_NONE = doc.swatches[0]; }

    // -------------------------------------------------------------------------
    // 4. INSTANT O(1) FONT DETECTION (Titillium Web + Consolas, matching all SVGs!)
    // -------------------------------------------------------------------------
    function findInstalledFont(familyCandidates, styleCandidates) {
        for (var c = 0; c < familyCandidates.length; c++) {
            var fam = familyCandidates[c];
            for (var s = 0; s < styleCandidates.length; s++) {
                var sty = styleCandidates[s];
                try {
                    var f = app.fonts.itemByName(fam + "\t" + sty);
                    if (f && f.isValid && f.status === FontStatus.INSTALLED) {
                        return f;
                    }
                } catch (e) {}
            }
        }
        return null;
    }

    var SANS_LIST    = ["Titillium Web", "Segoe UI", "Calibri", "Myriad Pro", "Verdana"];
    var MONO_LIST    = ["Consolas", "Courier New"];
    var REG_STYLES   = ["Regular", "Standard", "Normal", "Roman"];
    var ITAL_STYLES  = ["Italic", "Kursiv", "Oblique"];
    var BOLD_STYLES  = ["Bold", "Fett", "SemiBold", "Semibold", "Halbfett"];
    var BITAL_STYLES = ["Bold Italic", "Fett Kursiv", "BoldItalic", "SemiBold Italic"];

    var F_REG         = findInstalledFont(SANS_LIST, REG_STYLES);
    var F_ITALIC      = findInstalledFont(SANS_LIST, ITAL_STYLES)  || F_REG;
    var F_BOLD        = findInstalledFont(SANS_LIST, BOLD_STYLES)  || F_REG;
    var F_BOLD_ITALIC = findInstalledFont(SANS_LIST, BITAL_STYLES) || F_BOLD;
    var F_MONO        = findInstalledFont(MONO_LIST, REG_STYLES)   || F_REG;
    var F_MONO_BOLD   = findInstalledFont(MONO_LIST, BOLD_STYLES)  || F_MONO;

    // -------------------------------------------------------------------------
    // 5. PARAGRAPH & CHARACTER STYLES (Titillium Web + Consolas!)
    // -------------------------------------------------------------------------
    function applyFontSafe(styleObj, fontObj) {
        if (!fontObj) { return; }
        try {
            styleObj.appliedFont = fontObj;
        } catch (e1) {
            try {
                styleObj.appliedFont = fontObj.fontFamily;
                styleObj.fontStyle = fontObj.fontStyleName;
            } catch (e2) {}
        }
    }

    function makePStyle(name, fontObj, sizePt, leadingPt, colorObj, align, spaceAfterMm) {
        var ps = doc.paragraphStyles.itemByName(name);
        if (!ps.isValid) {
            ps = doc.paragraphStyles.add({ name: name });
        }
        applyFontSafe(ps, fontObj);
        ps.pointSize = sizePt;
        ps.leading = leadingPt;
        ps.fillColor = colorObj;
        ps.justification = align;
        ps.spaceAfter = spaceAfterMm;
        ps.hyphenation = false;
        return ps;
    }

    function makeCStyle(name, fontObj) {
        var cs = doc.characterStyles.itemByName(name);
        if (!cs.isValid) {
            cs = doc.characterStyles.add({ name: name });
        }
        applyFontSafe(cs, fontObj);
        return cs;
    }

    var PS_H1       = makePStyle("TAB_Heading1",  F_BOLD, 17.0, 20.0, C_PURPLE,      Justification.LEFT_ALIGN,   0.0);
    var PS_CELEB    = makePStyle("TAB_CelebBig",  F_BOLD, 13.5, 16.0, C_PURPLE,      Justification.LEFT_ALIGN,   0.0);
    var PS_H2       = makePStyle("TAB_Heading2",  F_BOLD, 11.0, 13.4, C_PURPLE,      Justification.LEFT_ALIGN,   0.8);
    var PS_BODY     = makePStyle("TAB_Body",      F_REG,   9.8, 13.0, C_SLATE,       Justification.LEFT_ALIGN,   1.0);
    var PS_SMALL    = makePStyle("TAB_Small",     F_REG,   9.0, 11.6, C_SLATE,       Justification.LEFT_ALIGN,   0.7);
    var PS_TECH       = makePStyle("TAB_TechInfo",  F_REG,   8.3, 10.4, C_PURPLE_DARK, Justification.LEFT_ALIGN,   0.3);
    var PS_GLOSS_DESC = makePStyle("TAB_GlossDesc", F_REG,   7.4,  9.0, C_SLATE,       Justification.LEFT_ALIGN,   0.0);
    var PS_WARN       = makePStyle("TAB_Warning",   F_BOLD,  8.1, 10.0, C_RED,         Justification.LEFT_ALIGN,   0.2);
    var PS_CAPTION  = makePStyle("TAB_Caption",   F_BOLD,  8.2, 10.0, C_MUTED,       Justification.CENTER_ALIGN, 0.0);
    var PS_CODE     = makePStyle("TAB_Code",      F_MONO,  8.8, 11.8, C_GOLD,        Justification.LEFT_ALIGN,   0.0);
    var PS_WHITE_H1 = makePStyle("TAB_CoverH1",   F_BOLD, 28.5, 31.5, C_PAPER,       Justification.CENTER_ALIGN, 1.5);
    var PS_WHITE_H2 = makePStyle("TAB_CoverSub",  F_BOLD, 13.5, 16.5, C_GOLD,        Justification.CENTER_ALIGN, 1.5);
    var PS_WHITE_BD = makePStyle("TAB_CoverBody", F_REG,  10.2, 14.0, C_PAPER,       Justification.CENTER_ALIGN, 1.2);

    var CS_MONO        = makeCStyle("TAB_Mono",       F_MONO_BOLD);
    var CS_ITALIC      = makeCStyle("TAB_Italic",     F_ITALIC);
    var CS_BOLD_ITALIC = makeCStyle("TAB_BoldItalic", F_BOLD_ITALIC);

    // -------------------------------------------------------------------------
    // 6. DRAWING, PLACEMENT, ICON-INTRO & AUTOMATIC ITALIC/MONO HELPERS
    // -------------------------------------------------------------------------
    function addRect(page, bounds, fillCol, strokeCol, strokeW, cornerR) {
        var r = page.rectangles.add();
        r.geometricBounds = bounds;
        r.fillColor = fillCol || C_NONE;
        r.strokeColor = strokeCol || C_NONE;
        r.strokeWeight = strokeW || 0;
        if (cornerR && cornerR > 0) {
            r.topLeftCornerOption = CornerOptions.ROUNDED_CORNER;
            r.topRightCornerOption = CornerOptions.ROUNDED_CORNER;
            r.bottomLeftCornerOption = CornerOptions.ROUNDED_CORNER;
            r.bottomRightCornerOption = CornerOptions.ROUNDED_CORNER;
            r.topLeftCornerRadius = cornerR;
            r.topRightCornerRadius = cornerR;
            r.bottomLeftCornerRadius = cornerR;
            r.bottomRightCornerRadius = cornerR;
        }
        return r;
    }

    function parseMonoSpans(rawStr) {
        var clean = "";
        var spans = [];
        var i = 0;
        while (i < rawStr.length) {
            if (rawStr.charAt(i) === "`") {
                var end = rawStr.indexOf("`", i + 1);
                if (end !== -1) {
                    var startIdx = clean.length;
                    var tok = rawStr.substring(i + 1, end);
                    clean += tok;
                    if (tok.length > 0) {
                        spans.push([startIdx, startIdx + tok.length - 1]);
                    }
                    i = end + 1;
                    continue;
                }
            }
            clean += rawStr.charAt(i);
            i++;
        }
        return { text: clean, spans: spans };
    }

    function isBoldStyle(pStyle) {
        return (pStyle === PS_H1 || pStyle === PS_H2 || pStyle === PS_WARN ||
                pStyle === PS_CAPTION || pStyle === PS_WHITE_H1 || pStyle === PS_WHITE_H2);
    }

    function addText(page, bounds, content, pStyle, insetMm, vAlign, rawCodeMode) {
        var tf = page.textFrames.add();
        tf.geometricBounds = bounds;
        var expanded = tpl(content);
        var spans = [];

        if (rawCodeMode) {
            var prevQuotes = doc.textPreferences.typographersQuotes;
            doc.textPreferences.typographersQuotes = false;
            tf.contents = expanded;
            doc.textPreferences.typographersQuotes = prevQuotes;
        } else {
            var parsed = parseMonoSpans(expanded);
            tf.contents = parsed.text;
            spans = parsed.spans;
        }

        if (pStyle && tf.parentStory.texts.length > 0) {
            tf.parentStory.texts[0].appliedParagraphStyle = pStyle;
        }
        if (insetMm && insetMm > 0) {
            tf.textFramePreferences.insetSpacing = [insetMm, insetMm, insetMm, insetMm];
        }
        if (vAlign) {
            tf.textFramePreferences.verticalJustification = vAlign;
        }

        for (var sp = 0; sp < spans.length; sp++) {
            try {
                tf.parentStory.characters.itemByRange(spans[sp][0], spans[sp][1]).appliedCharacterStyle = CS_MONO;
            } catch (eSpan) {}
        }

        // Automatically italicize every occurrence of "Tiny Arc Buddy" across the entire booklet!
        if (!rawCodeMode) {
            var target = "Tiny Arc Buddy";
            var txtStr = tf.parentStory.contents;
            var pos = txtStr.indexOf(target, 0);
            var italStyle = isBoldStyle(pStyle) ? CS_BOLD_ITALIC : CS_ITALIC;
            while (pos !== -1) {
                try {
                    tf.parentStory.characters.itemByRange(pos, pos + target.length - 1).appliedCharacterStyle = italStyle;
                } catch (eIt) {}
                pos = txtStr.indexOf(target, pos + target.length);
            }
        }
        return tf;
    }

    function applyHangingIndent(tf, indentMm) {
        var paras = tf.paragraphs;
        for (var p = 0; p < paras.length; p++) {
            try {
                paras[p].leftIndent = indentMm;
                paras[p].firstLineIndent = -indentMm;
                paras[p].tabStops.add({
                    alignment: TabStopAlignment.LEFT_ALIGN,
                    position: indentMm
                });
            } catch (eTab) {}
        }
    }

    function placeSVG(page, relPath, bounds) {
        var f = File(svgBase + relPath);
        var box = addRect(page, bounds, C_NONE, C_NONE, 0, 0);
        if (f.exists) {
            box.place(f);
            box.fit(FitOptions.PROPORTIONALLY);
            box.fit(FitOptions.CENTER_CONTENT);
        } else {
            box.strokeColor = C_RED;
            box.strokeWeight = 0.5;
            addText(page, bounds, "MISSING: " + relPath, PS_WARN, 1, VerticalJustification.CENTER_ALIGN);
        }
        return box;
    }

    function placeCirclePortrait(page, relPath, bounds, strokeCol, strokeW) {
        var f = File(svgBase + relPath);
        var ov = page.ovals.add();
        ov.geometricBounds = bounds;
        ov.fillColor = C_PAPER;
        ov.strokeColor = strokeCol || C_PURPLE;
        ov.strokeWeight = strokeW || 0.65;
        if (f.exists) {
            ov.place(f);
            ov.fit(FitOptions.FILL_PROPORTIONALLY);
            ov.fit(FitOptions.CENTER_CONTENT);
        }
        return ov;
    }

    // Ensures true optical vertical centering inside single- and multi-line callout/header frames
    function centerTextVertically(tf) {
        tf.textFramePreferences.verticalJustification = VerticalJustification.CENTER_ALIGN;
        tf.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT;
        try {
            var paras = tf.paragraphs;
            for (var p = 0; p < paras.length; p++) {
                paras[p].spaceBefore = 0;
                paras[p].spaceAfter = 0;
            }
        } catch (eC) {}
        return tf;
    }

    // Symmetrically aligned icon + text callout box (identical left/mid/right & top/bottom margins)
    function addIconCalloutBox(page, bounds, fillCol, strokeCol, strokeW, cornerR, iconPath, iconSize, textStr, pStyle, padX, padY) {
        var top = bounds[0], left = bounds[1], bot = bounds[2], right = bounds[3];
        var boxH = bot - top;
        addRect(page, bounds, fillCol, strokeCol, strokeW, cornerR);
        var iconY = top + (boxH - iconSize) / 2.0;
        placeSVG(page, iconPath, [iconY, left + padX, iconY + iconSize, left + padX + iconSize]);
        var tf = addText(page, [top + padY, left + padX + iconSize + padX, bot - padY, right - padX], textStr, pStyle, 0, VerticalJustification.CENTER_ALIGN);
        return centerTextVertically(tf);
    }

    // Mathematically centers left icon against its companion intro text block!
    function addIconIntro(page, iconPath, topY, heightMm, textStr, pStyle) {
        var iconSz = 11.5;
        var iconY = topY + (heightMm - iconSz) / 2.0;
        placeSVG(page, iconPath, [iconY, L, iconY + iconSz, L + iconSz]);
        var tf = addText(page, [topY, L + iconSz + 3.0, topY + heightMm, R], textStr, pStyle, 0, VerticalJustification.CENTER_ALIGN);
        return centerTextVertically(tf);
    }

    // Professional descender-safe page header:
    // Header hairline at Y=8.6 -> 4.2 mm air -> H1 TOP_ALIGN at Y=12.8..20.8 (descenders end ~20.5)
    // -> crisp 1.9 mm optical clearance -> gold accent bar at Y=22.4..23.2!
    function addPageHeader(page, titleText) {
        var tf = addText(page, [12.8, L, 20.8, R], titleText, PS_H1, 0, VerticalJustification.TOP_ALIGN);
        addRect(page, [22.4, L, 23.2, R], C_GOLD, C_NONE, 0, 0);
        return tf;
    }

    // -------------------------------------------------------------------------
    // 7. MASTER PAGE: RUNNING HEADER & AUTO PAGE NUMBERS
    // -------------------------------------------------------------------------
    for (var m = 0; m < master.pages.length; m++) {
        var mpObj = master.pages[m];
        var hdr = addText(mpObj, [4.0, L, 8.2, R],
            CFG.booklet_title + " · " + CFG.booklet_subtitle + " · " + CFG.school_name, PS_CAPTION, 0);
        hdr.texts[0].justification = (m === 0) ? Justification.LEFT_ALIGN : Justification.RIGHT_ALIGN;
        addRect(mpObj, [8.6, L, 8.85, R], C_BORDER, C_NONE, 0, 0);

        var ftr = mpObj.textFrames.add();
        ftr.geometricBounds = [200.8, L, 206.0, R];
        ftr.contents = "Seite ";
        ftr.insertionPoints[-1].contents = SpecialCharacters.AUTO_PAGE_NUMBER;
        ftr.texts[0].appliedParagraphStyle = PS_CAPTION;
    }

    // -------------------------------------------------------------------------
    // PAGE 1: COVER (SHARED HEADER/GOLD-BAR HEIGHT WITH PAGE 16 BACK COVER!)
    // -------------------------------------------------------------------------
    var COVER_HDR_BOT  = 28.0;
    var COVER_GOLD_BOT = 30.2;

    var p1 = doc.pages[0];
    p1.appliedMaster = NothingEnum.NOTHING;

    addRect(p1, [-3, -3, 213, 151], C_PURPLE, C_NONE, 0, 0);
    addRect(p1, [-3, -3, COVER_HDR_BOT, 151], C_PAPER, C_NONE, 0, 0);
    addRect(p1, [COVER_HDR_BOT, -3, COVER_GOLD_BOT, 151], C_GOLD, C_NONE, 0, 0);

    placeSVG(p1, "htl-kaindorf/HTL_Kaindorf_Logo.svg", [4.0, 9.0, 24.0, 62.0]);

    addRect(p1, [9.0, 74.0, 19.0, 140.0], C_PURPLE, C_NONE, 0, 4.8);
    var p1Badge = addText(p1, [9.0, 74.0, 19.0, 140.0], DATA.cover.badge, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    p1Badge.texts[0].fillColor = C_GOLD;
    p1Badge.texts[0].pointSize = 9.5;
    p1Badge.texts[0].leading = 9.5;
    p1Badge.texts[0].justification = Justification.CENTER_ALIGN;
    centerTextVertically(p1Badge);

    addText(p1, [33.5, L, 47.0, R], CFG.booklet_title, PS_WHITE_H1, 0);
    addText(p1, [47.0, L, 54.5, R], CFG.booklet_subtitle, PS_WHITE_H2, 0);
    addText(p1, [55.5, 14, 67.5, 134], DATA.cover.tagline, PS_WHITE_BD, 0);

    addRect(p1, [69.5, 20, 150.5, 128], C_PAPER, C_GOLD, 1.3, 5.0);
    placeSVG(p1, "master_pcb_top.svg", [74.0, 24.5, 146.0, 123.5]);

    addRect(p1, [158.0, 16, 184.5, 132], C_PAPER, C_NONE, 0, 3.0);
    var nameLbl = addText(p1, [161.0, 21, 168.5, 127], DATA.cover.name_label, PS_H2, 0);
    nameLbl.texts[0].fillColor = C_PURPLE;
    addRect(p1, [179.0, 21, 179.6, 127], C_BORDER, C_NONE, 0, 0);

    var covFtr = addText(p1, [191.5, L, 202.0, R], DATA.cover.footer, PS_WHITE_BD, 0);
    covFtr.texts[0].pointSize = 9.0;

    // -------------------------------------------------------------------------
    // PAGE 2: TEAM (YOUNGER BLONDE + LAB COAT TUTOR), RED SAFETY BOX + STOPP SIGN, 6 TOOLS
    // -------------------------------------------------------------------------
    var p2 = doc.pages[1];
    addPageHeader(p2, DATA.page2_welcome.heading);

    // Card 1: Lerne dein Team kennen
    addRect(p2, [25.8, L, 75.0, R], C_PURPLE_BG, C_PURPLE, 0.5, 3.0);
    addText(p2, [28.0, 11.5, 33.8, 136.5], DATA.page2_welcome.team_title, PS_H2, 0);

    placeCirclePortrait(p2, "icons/portrait_engineer.jpg", [35.5, 11.5, 52.0, 28.0], C_GOLD, 0.75);
    var t1 = addText(p2, [34.8, 30.5, 52.8, 136.5], DATA.page2_welcome.team_bullets[0], PS_SMALL, 0, VerticalJustification.CENTER_ALIGN);
    try {
        var c1 = t1.contents.indexOf(":");
        if (c1 > 0) { t1.characters.itemByRange(0, c1).appliedFont = F_BOLD; t1.characters.itemByRange(0, c1).fillColor = C_PURPLE_DARK; }
    } catch (eT1) {}

    placeCirclePortrait(p2, "icons/portrait_tutor.jpg", [55.5, 11.5, 72.0, 28.0], C_PURPLE, 0.75);
    var t2 = addText(p2, [54.8, 30.5, 72.8, 136.5], DATA.page2_welcome.team_bullets[1], PS_SMALL, 0, VerticalJustification.CENTER_ALIGN);
    try {
        var c2 = t2.contents.indexOf(":");
        if (c2 > 0) { t2.characters.itemByRange(0, c2).appliedFont = F_BOLD; t2.characters.itemByRange(0, c2).fillColor = C_PURPLE_DARK; }
    } catch (eT2) {}

    // Card 2: Highlighted Red Safety Box with Octagonal STOPP Sign (symmetrically aligned!)
    addRect(p2, [78.0, L, 145.0, R], C_RED_BG, C_RED, 0.75, 3.0);
    placeSVG(p2, "icons/icon_stop_sign.svg", [80.4, 11.5, 90.0, 21.1]);
    var safHdr = addText(p2, [80.4, 23.4, 90.0, 136.5], DATA.page2_welcome.safety_title, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    safHdr.texts[0].fillColor = C_RED;
    centerTextVertically(safHdr);
    var safInt = addText(p2, [91.0, 11.5, 99.8, 136.5], DATA.page2_welcome.safety_intro, PS_SMALL, 0);
    safInt.texts[0].pointSize = 8.6;
    safInt.texts[0].leading = 11.0;
    placeSVG(p2, "safety_rules.svg", [100.4, 11.5, 142.6, 136.5]);

    // Card 3: Workplace Tools (6 tools incl. light-blue soldering mat!)
    addRect(p2, [148.0, L, 198.0, R], C_AMBER_BG, C_GOLD, 0.55, 2.8);
    addText(p2, [150.5, 11.5, 156.3, 136.5], DATA.page2_welcome.tools_title, PS_H2, 0);
    var tInt = addText(p2, [156.8, 11.5, 166.4, 136.5], DATA.page2_welcome.tools_intro, PS_SMALL, 0);
    tInt.texts[0].pointSize = 8.7;
    tInt.texts[0].leading = 11.2;

    var tools = DATA.page2_welcome.tools;
    var tColW = 125.0 / tools.length;
    for (var ti = 0; ti < tools.length; ti++) {
        var txL = 11.5 + ti * tColW;
        var txCenter = txL + tColW / 2.0;
        placeSVG(p2, tools[ti].icon, [168.5, txCenter - 6.8, 182.1, txCenter + 6.8]);
        var tLbl = addText(p2, [183.2, txL + 0.2, 196.2, txL + tColW - 0.2], tools[ti].label, PS_CAPTION, 0);
        tLbl.texts[0].pointSize = 7.4;
        tLbl.texts[0].leading = 9.0;
        tLbl.texts[0].fillColor = C_SLATE;
    }

    // -------------------------------------------------------------------------
    // PAGE 3: WHAT IS TINY ARC BUDDY?
    // Order: Centered Icon-Intro -> Board Anatomy -> 4 Icon Boxes (No Numbers!) -> X-Ray
    // -------------------------------------------------------------------------
    var p3 = doc.pages[2];
    addPageHeader(p3, DATA.page3_computer.heading);
    addIconIntro(p3, "icons/icon_tiny_arc_buddy.svg", 24.8, 15.6, DATA.page3_computer.intro, PS_SMALL);

    // 1. Board Anatomy SVG FIRST!
    placeSVG(p3, "anatomy_board.svg", [41.2, L, 89.6, R]);

    // 2. 4 Developer's Guide Cards WITH matching icons & NO numbers!
    var blocks = DATA.page3_computer.blocks;
    var bW = 64.5;
    var bH = 22.8;
    var bGapX = 3.0;
    var bGapY = 2.2;
    for (var bi = 0; bi < blocks.length; bi++) {
        var br = Math.floor(bi / 2);
        var bc = bi % 2;
        var bx = L + bc * (bW + bGapX);
        var by = 91.8 + br * (bH + bGapY);
        addRect(p3, [by, bx, by + bH, bx + bW], C_PURPLE_BG, C_PURPLE, 0.4, 2.2);
        placeSVG(p3, blocks[bi].icon, [by + 2.2, bx + 2.4, by + 11.0, bx + 11.2]);
        var bHdr = addText(p3, [by + 1.8, bx + 12.8, by + 6.9, bx + bW - 2.0], blocks[bi].title, PS_H2, 0);
        bHdr.parentStory.texts[0].pointSize = 8.7;
        bHdr.parentStory.texts[0].leading = 10.2;
        var bTxt = addText(p3, [by + 7.1, bx + 12.8, by + bH - 1.0, bx + bW - 2.0], blocks[bi].text, PS_TECH, 0);
        bTxt.parentStory.texts[0].fillColor = C_SLATE;
        bTxt.parentStory.texts[0].pointSize = 7.6;
        bTxt.parentStory.texts[0].leading = 9.4;
    }

    // 3. ATtiny85 Inside Cutaway SVG at the bottom with generous 5.2 mm breathing room!
    placeSVG(p3, "attiny85_inside.svg", [144.8, L, 198.6, R]);

    // -------------------------------------------------------------------------
    // PAGE 4: VISUAL COMPONENT INVENTORY (BALANCED 3x5 GRID)
    // -------------------------------------------------------------------------
    var p4 = doc.pages[3];
    addPageHeader(p4, DATA.page4_inventory.heading);
    addIconIntro(p4, "icons/icon_kit_box.svg", 25.5, 12.0, DATA.page4_inventory.intro, PS_BODY);

    var inv = DATA.page4_inventory.items;
    var cols = 3;
    var cellW = 42.4;
    var cellH = 29.6;
    var gapX = 2.4;
    var gapY = 2.4;
    for (var ii = 0; ii < inv.length; ii++) {
        var rIdx = Math.floor(ii / cols);
        var cIdx = ii % cols;
        var xL = L + cIdx * (cellW + gapX);
        var yT = 39.8 + rIdx * (cellH + gapY);
        addRect(p4, [yT, xL, yT + cellH, xL + cellW], C_PAPER, C_BORDER, 0.4, 2.2);
        addRect(p4, [yT + 2.2, xL + 2.4, yT + 6.2, xL + 6.4], C_PAPER, C_PURPLE, 0.5, 0.7);
        var qTf = addText(p4, [yT + 1.7, xL + 7.8, yT + 6.7, xL + cellW - 2.0], inv[ii].qty, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
        qTf.texts[0].pointSize = 9.5;
        placeSVG(p4, inv[ii].svg, [yT + 6.6, xL + 2.2, yT + 22.8, xL + cellW - 2.2]);
        var nTf = addText(p4, [yT + 23.0, xL + 1.4, yT + cellH - 0.8, xL + cellW - 1.4], inv[ii].name, PS_CAPTION, 0, VerticalJustification.CENTER_ALIGN);
        nTf.texts[0].pointSize = 7.8;
        nTf.texts[0].fillColor = C_SLATE;
    }

    // 15th cell (Row 4, Col 2): Compact single-cell "Alles da?" summary box!
    var sumX = L + 2 * (cellW + gapX);
    var sumY = 39.8 + 4 * (cellH + gapY);
    addRect(p4, [sumY, sumX, sumY + cellH, sumX + cellW], C_GREEN_BG, C_GREEN, 0.55, 2.2);
    placeSVG(p4, "icons/icon_checklist.svg", [sumY + 2.4, sumX + 2.4, sumY + 10.0, sumX + 10.0]);
    var sumH = addText(p4, [sumY + 2.4, sumX + 11.2, sumY + 10.0, sumX + cellW - 2.0], DATA.page4_inventory.summary_title, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    sumH.parentStory.texts[0].fillColor = C_GREEN;
    sumH.parentStory.texts[0].pointSize = 9.6;
    sumH.parentStory.texts[0].spaceAfter = 0;
    var sumT = addText(p4, [sumY + 11.2, sumX + 2.6, sumY + cellH - 2.0, sumX + cellW - 2.6], DATA.page4_inventory.summary_text, PS_SMALL, 0, VerticalJustification.CENTER_ALIGN);
    sumT.parentStory.texts[0].pointSize = 7.8;
    sumT.parentStory.texts[0].leading = 10.0;

    // -------------------------------------------------------------------------
    // PAGE 5: TOOL TRAINING 1 (CENTERED ICON-INTRO + SINGLE-LINE CHECKLIST!)
    // -------------------------------------------------------------------------
    var p5 = doc.pages[4];
    addPageHeader(p5, DATA.page5_prep.heading);
    addIconIntro(p5, "icons/icon_bending_gauge.svg", 25.5, 16.5, DATA.page5_prep.intro, PS_BODY);

    placeSVG(p5, "bending_and_cutting_full.svg", [45.0, L, 137.0, R]);

    addRect(p5, [144.0, L, 183.5, R], C_PURPLE_BG, C_PURPLE, 0.5, 2.8);
    placeSVG(p5, "icons/icon_checklist.svg", [147.0, 11.5, 158.0, 22.5]);
    var p5Hdr = addText(p5, [147.0, 25.2, 158.0, 136.5], "Kurz-Checkliste vor jedem Lötschritt:", PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    centerTextVertically(p5Hdr);

    var p5Str = DATA.page5_prep.checklist.join("\r");
    var p5Lst = addText(p5, [160.2, 11.5, 181.2, 137.2], p5Str, PS_SMALL, 0, VerticalJustification.CENTER_ALIGN);
    p5Lst.parentStory.texts[0].pointSize = 8.6;
    p5Lst.parentStory.texts[0].leading = 11.5;
    p5Lst.parentStory.texts[0].spaceAfter = 2.0;
    applyHangingIndent(p5Lst, 4.5);

    // -------------------------------------------------------------------------
    // PAGE 6: TOOL TRAINING 2 (SILVER PADS + ENTLÖTPUMPE + ENCOURAGING TIP!)
    // -------------------------------------------------------------------------
    var p6 = doc.pages[5];
    addPageHeader(p6, DATA.page6_soldering.heading);
    addIconIntro(p6, "icons/icon_soldering_iron.svg", 25.5, 13.5, DATA.page6_soldering.intro, PS_BODY);

    placeSVG(p6, "soldering_guide_full.svg", [42.0, L, 131.5, R]);

    addRect(p6, [135.5, L, 197.5, R], C_AMBER_BG, C_GOLD, 0.55, 2.8);
    placeSVG(p6, "icons/icon_stopwatch.svg", [138.2, 11.5, 149.2, 22.5]);
    var p6Hdr = addText(p6, [138.2, 25.2, 149.2, 136.5], "Die 3-Sekunden-Regel für perfekte Lötstellen:", PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    centerTextVertically(p6Hdr);

    var p6Str = DATA.page6_soldering.rule3s.join("\r");
    var p6Lst = addText(p6, [151.2, 11.5, 186.2, 136.5], p6Str, PS_SMALL, 0);
    p6Lst.parentStory.texts[0].pointSize = 8.6;
    p6Lst.parentStory.texts[0].leading = 11.0;
    p6Lst.parentStory.texts[0].spaceAfter = 1.4;
    applyHangingIndent(p6Lst, 21.0);
    for (var rp = 0; rp < p6Lst.paragraphs.length; rp++) {
        try {
            var pTxt = p6Lst.paragraphs[rp].contents;
            var tabIdx = pTxt.indexOf("\t");
            if (tabIdx > 0) {
                p6Lst.paragraphs[rp].characters.itemByRange(0, tabIdx - 1).appliedFont = F_BOLD;
                p6Lst.paragraphs[rp].characters.itemByRange(0, tabIdx - 1).fillColor = C_PURPLE_DARK;
            }
        } catch (eR3) {}
    }

    // Warm encouraging pill inside bottom of Page 6 card
    if (DATA.page6_soldering.encourage_note) {
        addRect(p6, [188.0, 11.5, 195.2, 136.5], C_PAPER, C_GOLD, 0.4, 1.8);
        var encTf = addText(p6, [188.2, 13.0, 195.0, 135.0], DATA.page6_soldering.encourage_note, PS_CAPTION, 0, VerticalJustification.CENTER_ALIGN);
        encTf.texts[0].pointSize = 8.1;
        encTf.texts[0].fillColor = C_PURPLE_DARK;
    }

    // -------------------------------------------------------------------------
    // PAGES 7–11: ASSEMBLY STEPS 1–10 (INLINE MINI ICONS IN HEADER + UNIFORM BOARDS!)
    // -------------------------------------------------------------------------
    var STEP_MINI_ICONS = {
        "1":  { svg: "components/mini_resistor.svg",       w: 13.0, h: 5.0 },
        "2":  { svg: "components/mini_tactile_button.svg", w:  7.2, h: 7.2 },
        "3":  { svg: "components/mini_dil8_socket.svg",    w:  6.7, h: 7.4 },
        "4":  { svg: "components/mini_dip_switch.svg",     w: 11.6, h: 5.8 },
        "5":  { svg: "components/mini_cr2032_holder.svg",  w:  7.0, h: 7.7 },
        "6":  { svg: "components/mini_oled_096.svg",       w:  7.4, h: 7.4 },
        "7":  { svg: "components/mini_led_3mm.svg",        w:  4.6, h: 7.9 },
        "8":  { svg: "components/mini_slider_switch.svg",  w:  9.5, h: 6.6 },
        "9":  { svg: "components/mini_buzzer.svg",         w:  7.2, h: 7.2 },
        "10": { svg: "components/mini_cr2032_battery.svg", w:  7.2, h: 7.2 },
        "11": { svg: "components/mini_attiny85.svg",       w:  7.4, h: 7.4 }
    };

    function renderStepCard(page, step, topY) {
        var cardH = 84.5;
        var botY = topY + cardH;
        var innerL = 11.5;
        var innerR = 136.5;
        var hdrH = 10.2;
        var leftColR = 74.0;
        var boardL = 75.5;

        addRect(page, [topY, L, botY, R], C_PAPER, C_BORDER, 0.5, 3.0);

        // Header strip inside card (10.2 mm tall, clean frameless mini icon directly after title!)
        addRect(page, [topY, L, topY + hdrH, R], C_PURPLE_BG, C_NONE, 0, 2.5);
        addRect(page, [topY + 1.9, innerL, topY + 8.3, 36.5], C_PURPLE, C_NONE, 0, 2.2);
        var bTf = addText(page, [topY + 1.9, innerL, topY + 8.3, 36.5], "SCHRITT " + step.num, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
        bTf.texts[0].fillColor = C_PAPER;
        bTf.texts[0].pointSize = 8.5;
        bTf.texts[0].leading = 8.5;
        bTf.texts[0].justification = Justification.CENTER_ALIGN;
        centerTextVertically(bTf);

        var miniInfo = STEP_MINI_ICONS[String(step.num)];
        var miniW = miniInfo ? miniInfo.w : 7.4;
        var miniH = miniInfo ? miniInfo.h : 7.4;
        var cbLeft = innerR - 5.2;
        var titleMaxR = cbLeft - 2.4 - miniW - 3.0;
        var tTf = addText(page, [topY + 1.9, 38.5, topY + 8.3, titleMaxR], step.title, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
        tTf.texts[0].pointSize = 10.5;
        tTf.texts[0].leading = 11.0;
        centerTextVertically(tTf);

        // Place frameless, text-free mini component SVG directly right next to the title text!
        if (miniInfo) {
            var titleEnd = 0;
            try {
                tTf.recompose();
                if (tTf.characters.length > 0) {
                    var w1 = tTf.characters.lastItem().endHorizontalOffset - tTf.characters.firstItem().horizontalOffset;
                    if (w1 > 5.0 && w1 < 90.0) {
                        titleEnd = 38.5 + w1;
                    }
                }
            } catch (eEnd1) {}
            if (titleEnd <= 0) {
                try {
                    if (tTf.insertionPoints.length > 1) {
                        var w2 = tTf.insertionPoints.lastItem().horizontalOffset - tTf.insertionPoints.firstItem().horizontalOffset;
                        if (w2 > 5.0 && w2 < 90.0) {
                            titleEnd = 38.5 + w2;
                        }
                    }
                } catch (eEnd2) {}
            }
            if (titleEnd <= 0) {
                titleEnd = 38.5 + tpl(step.title).length * 1.85;
            }
            var iconX = titleEnd + 3.0;
            var maxIconX = cbLeft - 2.4 - miniW;
            if (iconX > maxIconX) { iconX = maxIconX; }
            if (iconX < 48.0) { iconX = 48.0; }
            var iconY = topY + (hdrH - miniH) / 2.0;
            placeSVG(page, miniInfo.svg, [iconY, iconX, iconY + miniH, iconX + miniW]);
        }

        // Right-aligned completion checkbox (vertically centered inside header strip)
        addRect(page, [topY + 2.5, cbLeft, topY + 7.7, innerR], C_PAPER, C_PURPLE, 0.6, 0.9);

        // LEFT COLUMN (Parts + Instructions + Symmetrical Warning/STOPP Box)
        var pSub = addText(page, [topY + 10.8, innerL, topY + 14.8, leftColR], step.parts, PS_CAPTION, 0);
        pSub.texts[0].justification = Justification.LEFT_ALIGN;
        pSub.texts[0].fillColor = C_PURPLE;
        pSub.texts[0].pointSize = 8.3;

        if (step.num === 1) {
            // STEP 1: Readable 3-resistor color code card in left column + uniform-size board on right
            var s1Txt = addText(page, [topY + 14.8, innerL, topY + 32.0, leftColR], step.instruction, PS_SMALL, 0);
            s1Txt.parentStory.texts[0].pointSize = 8.2;
            s1Txt.parentStory.texts[0].leading = 10.2;

            placeSVG(page, step.comp_svg, [topY + 32.2, innerL, topY + 46.6, leftColR]);

            var s1Warn = addIconCalloutBox(page, [topY + 47.2, innerL, topY + 56.4, leftColR],
                C_RED_BG, C_RED, 0.45, 1.8, "icons/icon_warning.svg", 6.6, step.warning, PS_WARN, 1.5, 0.9);
            s1Warn.parentStory.texts[0].pointSize = 7.9;
            s1Warn.parentStory.texts[0].leading = 9.4;
        } else {
            var hasWarn = (step.warning && step.warning !== "");
            var instrBot = hasWarn ? (topY + 41.0) : (topY + 56.2);
            var instrTf = addText(page, [topY + 15.0, innerL, instrBot, leftColR], step.instruction, PS_SMALL, 0);
            instrTf.parentStory.texts[0].pointSize = 8.7;
            instrTf.parentStory.texts[0].leading = 11.1;

            if (hasWarn) {
                var wTf = addIconCalloutBox(page, [topY + 41.6, innerL, topY + 56.4, leftColR],
                    C_RED_BG, C_RED, 0.45, 1.8, "icons/icon_warning.svg", 8.4, step.warning, PS_WARN, 1.6, 1.0);
                wTf.parentStory.texts[0].pointSize = 7.9;
                wTf.parentStory.texts[0].leading = 9.4;
            }
        }

        // UNIFORM FULL-SIZE BOARD SVG ON THE RIGHT (all 11 steps are 81.0x60.4 mm -> exact same PCB size & X/Y!)
        placeSVG(page, step.board_svg, [topY + 10.6, boardL, topY + 56.8, innerR]);

        // FULL-WIDTH BOTTOM "WOFÜR IST DAS?" DIDACTIC LEARNING BOX (symmetrically aligned!)
        var techTop = topY + 57.6;
        var techBot = botY - 2.0;
        var techTf = addIconCalloutBox(page, [techTop, innerL, techBot, innerR],
            C_PURPLE_BG, C_PURPLE, 0.35, 2.0, "icons/icon_lightbulb.svg", 11.2,
            "Wofür ist das?  " + step.tech_info, PS_TECH, 2.0, 1.5);
        try {
            techTf.characters.itemByRange(0, 13).appliedFont = F_BOLD;
            techTf.characters.itemByRange(0, 13).fillColor = C_PURPLE;
        } catch (eBold) {}
    }

    var steps = DATA.assembly_steps;
    for (var sIdx = 0; sIdx < 10; sIdx += 2) {
        var pageObj = doc.pages[6 + (sIdx / 2)];
        addPageHeader(pageObj, "Hardware-Montage · Schritt " + (sIdx + 1) + " & " + (sIdx + 2));
        renderStepCard(pageObj, steps[sIdx],     25.4);
        renderStepCard(pageObj, steps[sIdx + 1], 113.0);
    }

    // -------------------------------------------------------------------------
    // PAGE 12: ASSEMBLY STEP 11 (ATTINY85 WITH TUTOR) + ALIGNED QUALITY CHECK
    // -------------------------------------------------------------------------
    var p12 = doc.pages[11];
    addPageHeader(p12, "Endmontage & Qualitäts-Check");
    renderStepCard(p12, steps[10], 25.4);

    addRect(p12, [113.0, L, 197.5, R], C_GREEN_BG, C_GREEN, 0.65, 3.0);
    placeSVG(p12, "icons/icon_checklist.svg", [115.8, 11.5, 127.4, 23.1]);
    var chkHdr = addText(p12, [115.8, 25.6, 127.4, 136.5], DATA.page12_check.heading, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    chkHdr.texts[0].fillColor = C_GREEN;
    chkHdr.texts[0].pointSize = 11.8;
    centerTextVertically(chkHdr);

    var chkItems = DATA.page12_check.items;
    for (var ci = 0; ci < chkItems.length; ci++) {
        var rowTop = 130.0 + ci * 13.0;
        var rowH   = 11.4;
        var cbTop  = rowTop + (rowH - 5.2) / 2.0;
        addRect(p12, [cbTop, 11.5, cbTop + 5.2, 16.7], C_PAPER, C_GREEN, 0.55, 0.9);
        addText(p12, [rowTop, 19.5, rowTop + rowH, 136.5], chkItems[ci], PS_SMALL, 0, VerticalJustification.CENTER_ALIGN);
    }

    // -------------------------------------------------------------------------
    // PAGE 13: CHOOSE YOUR APP! (CENTERED ICON-INTRO + ALIGNED 3x2 CHECKBOXES)
    // -------------------------------------------------------------------------
    var p13 = doc.pages[12];
    addPageHeader(p13, DATA.page13_apps.heading);
    addIconIntro(p13, "icons/icon_gamepad.svg", 25.5, 15.5, DATA.page13_apps.intro, PS_BODY);

    placeSVG(p13, "app_previews.svg", [44.5, L, 136.5, R]);

    addRect(p13, [142.5, L, 192.5, R], C_AMBER_BG, C_GOLD, 0.6, 2.8);
    addText(p13, [146.0, 12.0, 153.5, 136.0], DATA.page13_apps.choice_title, PS_H2, 0);

    var appList = DATA.page13_apps.apps_list;
    var aColW = 41.3;
    for (var ai = 0; ai < appList.length; ai++) {
        var aRow = Math.floor(ai / 3);
        var aCol = ai % 3;
        var ax = 12.0 + aCol * aColW;
        var ay = 158.0 + aRow * 14.5;
        addRect(p13, [ay + 1.4, ax, ay + 6.6, ax + 5.2], C_PAPER, C_PURPLE, 0.6, 0.9);
        var aTf = addText(p13, [ay, ax + 7.2, ay + 8.0, ax + aColW - 1.5], appList[ai], PS_H2, 0, VerticalJustification.CENTER_ALIGN);
        aTf.texts[0].fillColor = C_SLATE;
        aTf.texts[0].pointSize = 10.0;
    }

    // -------------------------------------------------------------------------
    // PAGE 14: SOFTWARE ENGINEERING (TOGETHER WITH TUTOR! + CLEAN TITILLIUM WEB!)
    // -------------------------------------------------------------------------
    var p14 = doc.pages[13];
    addPageHeader(p14, DATA.page14_coding.heading);
    addIconIntro(p14, "icons/icon_code.svg", 25.5, 15.5, DATA.page14_coding.intro, PS_SMALL);

    placeSVG(p14, "flash_prep_diagram.svg", [41.5, L, 93.5, R]);

    var cSteps = DATA.page14_coding.steps;
    var stepStr = "";
    for (var cs = 0; cs < cSteps.length; cs++) {
        stepStr += (cs + 1) + ".\t" + cSteps[cs] + (cs < cSteps.length - 1 ? "\r" : "");
    }
    var p14St = addText(p14, [95.2, L, 139.5, R], stepStr, PS_SMALL, 0);
    p14St.parentStory.texts[0].pointSize = 8.7;
    p14St.parentStory.texts[0].leading = 11.2;
    p14St.parentStory.texts[0].spaceAfter = 1.2;
    applyHangingIndent(p14St, 5.0);

    addRect(p14, [141.0, L, 167.5, R], C_CODE_BG, C_PURPLE, 0.55, 2.5);
    addText(p14, [142.2, 11.5, 166.3, 136.5], DATA.page14_coding.code_snippet, PS_CODE, 0, VerticalJustification.CENTER_ALIGN, true);

    addIconCalloutBox(p14, [171.0, L, 197.5, R], C_AMBER_BG, C_GOLD, 0.55, 2.5,
        "icons/icon_lightbulb.svg", 12.0, DATA.page14_coding.tuning_tip, PS_SMALL, 3.0, 2.0);

    // -------------------------------------------------------------------------
    // PAGE 15: FESTIVE CELEBRATION + 4 COMPETENCY CARDS + "GOOD TO KNOW" GLOSSARY!
    // (No board SVG, no controls, no logbook -> True sense of achievement + STEM reference!)
    // -------------------------------------------------------------------------
    var p15 = doc.pages[14];
    addPageHeader(p15, DATA.page15_mission.heading);

    // 1. Festive Celebration Hero Card!
    addRect(p15, [25.5, L, 66.8, R], C_AMBER_BG, C_GOLD, 0.9, 3.2);
    placeSVG(p15, "icons/icon_celebration.svg", [36.5, 12.0, 55.5, 31.0]);

    var celIntro = addText(p15, [27.8, 33.5, 42.2, 136.5], DATA.page15_mission.intro, PS_SMALL, 0);
    celIntro.texts[0].pointSize = 8.8;
    celIntro.texts[0].leading = 11.2;

    var celBig = addText(p15, [43.2, 33.5, 52.5, 136.5], DATA.page15_mission.congrats_bold, PS_CELEB, 0, VerticalJustification.CENTER_ALIGN);

    var celSub = addText(p15, [53.2, 33.5, 64.8, 136.5], DATA.page15_mission.congrats_sub, PS_SMALL, 0);
    celSub.texts[0].pointSize = 8.8;
    celSub.texts[0].leading = 11.2;
    celSub.texts[0].fillColor = C_PURPLE_DARK;

    // 2. Middle: 4 STEM Competency Cards ("Dein Technik-Wissen von heute")
    addText(p15, [70.2, L, 76.2, R], DATA.page15_mission.learned_title, PS_H2, 0);

    var lCards = DATA.page15_mission.learned_cards;
    var lcW = 64.5;
    var lcH = 25.4;
    var lcGapX = 3.0;
    var lcGapY = 2.2;
    for (var li = 0; li < lCards.length; li++) {
        var lr = Math.floor(li / 2);
        var lc = li % 2;
        var lx = L + lc * (lcW + lcGapX);
        var ly = 77.2 + lr * (lcH + lcGapY);
        addRect(p15, [ly, lx, ly + lcH, lx + lcW], C_PAPER, C_PURPLE, 0.45, 2.4);
        placeSVG(p15, lCards[li].icon, [ly + 2.6, lx + 2.6, ly + 13.0, lx + 13.0]);
        var lcT = addText(p15, [ly + 2.0, lx + 14.8, ly + 7.6, lx + lcW - 2.0], lCards[li].title, PS_H2, 0);
        lcT.texts[0].pointSize = 9.0;
        lcT.texts[0].leading = 10.6;
        var lcB = addText(p15, [ly + 7.8, lx + 14.8, ly + lcH - 1.2, lx + lcW - 2.0], lCards[li].text, PS_TECH, 0);
        lcB.parentStory.texts[0].fillColor = C_SLATE;
        lcB.parentStory.texts[0].pointSize = 7.8;
        lcB.parentStory.texts[0].leading = 9.6;
    }

    // 3. Bottom: "Good to know – Dein Mini-Technik-Lexikon" (6 core STEM terms!)
    addRect(p15, [133.5, L, 198.0, R], C_PURPLE_BG, C_PURPLE, 0.55, 2.8);
    addRect(p15, [133.5, L, 142.8, R], C_PURPLE, C_NONE, 0, 2.2);
    placeSVG(p15, "icons/icon_glossary.svg", [134.3, 11.0, 142.0, 18.7]);
    var glHdr = addText(p15, [133.8, 21.0, 142.5, 136.5], DATA.page15_mission.glossary_title, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    glHdr.texts[0].fillColor = C_PAPER;
    centerTextVertically(glHdr);

    var gloss = DATA.page15_mission.glossary;
    var gW = 61.5;
    var gH = 16.0;
    var gGapX = 2.6;
    var gGapY = 1.9;
    for (var gi = 0; gi < gloss.length; gi++) {
        var gr = Math.floor(gi / 2);
        var gc = gi % 2;
        var gx = 11.2 + gc * (gW + gGapX);
        var gy = 144.8 + gr * (gH + gGapY);
        addRect(p15, [gy, gx, gy + gH, gx + gW], C_PAPER, C_BORDER, 0.35, 1.8);
        var gTerm = addText(p15, [gy + 1.1, gx + 2.2, gy + 5.6, gx + gW - 2.0], gloss[gi].term, PS_H2, 0);
        gTerm.parentStory.texts[0].pointSize = 8.5;
        gTerm.parentStory.texts[0].leading = 10.0;
        addText(p15, [gy + 5.5, gx + 2.2, gy + gH - 1.0, gx + gW - 2.0], gloss[gi].desc, PS_GLOSS_DESC, 0);
    }

    // -------------------------------------------------------------------------
    // PAGE 16: HTL KAINDORF BACK COVER (FIXED 2-LINE QR CAPTION - NO OVERFLOW!)
    // -------------------------------------------------------------------------
    var p16 = doc.pages[15];
    p16.appliedMaster = NothingEnum.NOTHING;

    addRect(p16, [-3, -3, 213, 151], C_PURPLE, C_NONE, 0, 0);
    addRect(p16, [-3, -3, COVER_HDR_BOT, 151], C_PAPER, C_NONE, 0, 0);
    addRect(p16, [COVER_HDR_BOT, -3, COVER_GOLD_BOT, 151], C_GOLD, C_NONE, 0, 0);
    placeSVG(p16, "htl-kaindorf/HTL_Kaindorf_Logo.svg", [4.0, 41.0, 24.0, 107.0]);

    // Bottom golden bleed footer bar with Open-Source GitHub link!
    addRect(p16, [199.5, -3, 213, 151], C_GOLD, C_NONE, 0, 0);
    var ghTf = addText(p16, [200.0, L, 209.5, R], DATA.page16_back.github_banner, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    ghTf.texts[0].fillColor = C_PURPLE_DARK;
    ghTf.texts[0].pointSize = 7.9;
    ghTf.texts[0].leading = 9.5;
    ghTf.texts[0].spaceAfter = 0;
    ghTf.texts[0].justification = Justification.CENTER_ALIGN;
    ghTf.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT;

    var bcH1 = addText(p16, [37.0, 12, 50.0, 136], DATA.page16_back.congrats, PS_WHITE_H1, 0);
    bcH1.texts[0].pointSize = 23.0;
    bcH1.texts[0].leading = 27.0;

    addText(p16, [52.0, 14, 85.0, 134], DATA.page16_back.subtext, PS_WHITE_BD, 0);
    var qrCap = addText(p16, [87.5, 12, 100.5, 136], DATA.page16_back.qr_caption, PS_WHITE_H2, 0, VerticalJustification.CENTER_ALIGN);
    qrCap.texts[0].pointSize = 10.5;
    qrCap.texts[0].leading = 13.4;

    addRect(p16, [103.5, 40, 174.5, 108], C_PAPER, C_GOLD, 1.2, 4.5);
    placeSVG(p16, "htl-kaindorf/QR-Code_https.www.htl-kaindorf.at.svg", [107.0, 46.5, 162.0, 101.5]);
    var qrUrl = addText(p16, [163.5, 42, 172.5, 106], DATA.page16_back.qr_url, PS_H2, 0, VerticalJustification.CENTER_ALIGN);
    qrUrl.texts[0].justification = Justification.CENTER_ALIGN;
    qrUrl.texts[0].pointSize = 10.5;
    qrUrl.texts[0].spaceAfter = 0;
    qrUrl.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT;

    var crTf = addText(p16, [179.0, 12, 196.0, 136], DATA.page16_back.credits, PS_WHITE_BD, 0, VerticalJustification.CENTER_ALIGN);
    crTf.texts[0].pointSize = 8.8;
    crTf.texts[0].leading = 12.2;

    // -------------------------------------------------------------------------
    // 8. SAVE NATIVE .INDD FILE + AUTOMATIC FONT & OVERFLOW DIAGNOSTICS
    // -------------------------------------------------------------------------
    var outFile = File(repoFolder.fsName + "/docs/booklet/TinyArcBuddy_Booklet_A5.indd");
    doc.save(outFile);

    var missingFonts = [];
    for (var fi = 0; fi < doc.fonts.length; fi++) {
        try {
            if (doc.fonts[fi].status !== FontStatus.INSTALLED) {
                missingFonts.push(doc.fonts[fi].name);
            }
        } catch (ef) {}
    }

    var overflowPages = [];
    for (var op = 0; op < doc.pages.length; op++) {
        var tfs = doc.pages[op].textFrames;
        for (var ot = 0; ot < tfs.length; ot++) {
            try {
                if (tfs[ot].overflows) {
                    overflowPages.push("Seite " + (op + 1));
                    break;
                }
            } catch (eo) {}
        }
    }

    app.scriptPreferences.enableRedraw = prevRedraw;
    app.scriptPreferences.userInteractionLevel = prevInteract;

    var diagMsg = "\nSchriftarten: " +
        (F_REG ? F_REG.name : "Standard") + " / " +
        (F_BOLD ? F_BOLD.name : "Standard") + " / " +
        (F_ITALIC ? F_ITALIC.name : "Standard") + " / " +
        (F_MONO_BOLD ? F_MONO_BOLD.name : "Standard");
    if (missingFonts.length > 0) {
        diagMsg += "\nWARNUNG – Fehlende Schriften im Dokument: " + missingFonts.join(", ");
    } else {
        diagMsg += "\nPDF-Schriften-Check: Alle Dokument-Schriften installiert (OK!)";
    }
    if (overflowPages.length > 0) {
        diagMsg += "\nHinweis – Textüberlauf prüfen auf: " + overflowPages.join(", ");
    } else {
        diagMsg += "\nTextrahmen-Check: 0 Textüberläufe auf allen 16 Seiten (OK!)";
    }

    alert(
        "Fertig! Iteration 6 deines 16-seitigen HTL-Kaindorf A5-Booklets ist erstellt:\n\n" +
        outFile.fsName + "\n" + diagMsg + "\n\n" +
        "PDF-Druckexport:\n" +
        "Datei -> Exportieren -> Adobe PDF (Druck) -> PDF/X-4:2008 + 3 mm Anschnitt."
    );
    } finally {
        app.scriptPreferences.enableRedraw = prevRedraw;
        app.scriptPreferences.userInteractionLevel = prevInteract;
    }
})();
