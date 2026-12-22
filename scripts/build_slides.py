#!/usr/bin/env python3
"""Generate the modern keynote French PowerPoint deck for Project 10 (Wiener's attack).

Output: docs/presentation_wiener_2.pptx
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT_PPTX = ROOT / "docs" / "presentation_wiener_final.pptx"
CURVE_PNG = ROOT / "out" / "reproduce" / "success_curve.png"
TIMING_PNG = ROOT / "out" / "reproduce" / "timing_chart.png"
CONV_PNG = ROOT / "out" / "reproduce" / "convergents_chart.png"
EMSI_LOGO = ROOT / "docs" / "assets" / "emsi_logo.png"
HONORIS_LOGO = ROOT / "docs" / "assets" / "honoris_logo.png"

# Keynote Palette (EMSI Emerald + Midnight Slate)
SLATE_DARK = RGBColor(0x0F, 0x17, 0x2A)
EMERALD = RGBColor(0x0B, 0x6E, 0x4F)
TEAL = RGBColor(0x0E, 0xA5, 0xA4)
CANVAS = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)
TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)
TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)
SOFT_GREEN = RGBColor(0xEC, 0xFD, 0xF5)
SOFT_AMBER = RGBColor(0xFF, 0xFB, 0xEB)
SOFT_RED = RGBColor(0xFE, 0xF2, 0xF2)
AMBER = RGBColor(0xD9, 0x77, 0x06)
CORAL = RGBColor(0xDC, 0x26, 0x26)


def _new_deck() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def _slide(prs: Presentation, bg_color=CANVAS):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = bg_color
    bg.line.fill.background()
    return s


def _header(slide, kicker: str, title: str, page: int):
    # Subtle left vertical accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(0.42), Inches(0.09), Inches(0.85))
    bar.fill.solid()
    bar.fill.fore_color.rgb = EMERALD
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.88), Inches(0.35), Inches(11.6), Inches(1.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = kicker.upper()
    p0.font.name = "Calibri"
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = EMERALD

    p1 = tf.add_paragraph()
    p1.text = title
    p1.font.name = "Calibri"
    p1.font.size = Pt(30)
    p1.font.bold = True
    p1.font.color.rgb = SLATE_DARK

    # Minimal footer
    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.02), Inches(12.0), Inches(0.32))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"Projet 10  •  Attaque de Wiener sur RSA   |   {page} / 9"
    fp.alignment = PP_ALIGN.RIGHT
    fp.font.name = "Calibri"
    fp.font.size = Pt(11)
    fp.font.color.rgb = TEXT_MUTED


def _card(slide, left, top, width, height, fill=WHITE, border=BORDER, top_accent=None):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.04
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = border
    box.line.width = Pt(1.25)

    if top_accent is not None:
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.02), Inches(top), Inches(width - 0.04), Inches(0.09))
        strip.fill.solid()
        strip.fill.fore_color.rgb = top_accent
        strip.line.fill.background()
    return box


def _text(slide, left, top, width, height, text: str, size=18, bold=False, color=TEXT_DARK, align=PP_ALIGN.LEFT, font="Calibri"):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.name = font
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    return tb


def _pill(slide, left, top, width, height, label: str, fill, text_color=WHITE, size=14):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.adjustments[0] = 0.45
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = label
    p.alignment = PP_ALIGN.CENTER
    p.font.name = "Calibri"
    p.font.size = Pt(size)
    p.font.bold = True
    p.font.color.rgb = text_color
    return sh


def _arrow(slide, left, top, width=0.45, height=0.35, color=EMERALD):
    arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(width), Inches(height))
    arr.fill.solid()
    arr.fill.fore_color.rgb = color
    arr.line.fill.background()
    return arr


def _lines(slide, left, top, width, height, lines: list[tuple[str, int, bool, RGBColor]], space=10):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (txt, sz, bld, col) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = txt
        p.space_after = Pt(space)
        p.font.name = "Calibri"
        p.font.size = Pt(sz)
        p.font.bold = bld
        p.font.color.rgb = col
    return tb


def build() -> Path:
    prs = _new_deck()

    # =========================================================================
    # SLIDE 1 — HERO TITLE
    # =========================================================================
    s1 = _slide(prs, bg_color=SLATE_DARK)

    # White logo header band
    hdr = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.22))
    hdr.fill.solid()
    hdr.fill.fore_color.rgb = WHITE
    hdr.line.fill.background()

    if EMSI_LOGO.exists():
        s1.shapes.add_picture(str(EMSI_LOGO), Inches(0.65), Inches(0.26), height=Inches(0.68))
    if HONORIS_LOGO.exists():
        pic_h = s1.shapes.add_picture(str(HONORIS_LOGO), Inches(10.0), Inches(0.23), height=Inches(0.74))
        pic_h.left = int(Inches(13.333) - Inches(0.65) - pic_h.width)

    # Emerald accent rule
    rule = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.22), Inches(13.333), Inches(0.08))
    rule.fill.solid()
    rule.fill.fore_color.rgb = EMERALD
    rule.line.fill.background()

    # Subtle decorative geometric accent on right
    deco = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(12.85), Inches(1.30), Inches(0.483), Inches(6.2))
    deco.fill.solid()
    deco.fill.fore_color.rgb = RGBColor(0x16, 0x24, 0x3D)
    deco.line.fill.background()

    _pill(s1, 0.9, 1.85, 2.8, 0.44, "PROJET 10  •  CRYPTANALYSE", EMERALD, WHITE, 13)
    _text(s1, 0.9, 2.50, 11.2, 1.0, "RSA à petit exposant privé", size=50, bold=True, color=WHITE)
    _text(s1, 0.9, 3.48, 11.0, 0.7, "Attaque de Wiener (1990) par fractions continues", size=26, color=RGBColor(0x94, 0xA3, 0xB8))

    # Author cards on dark canvas
    _card(s1, 0.9, 4.75, 5.2, 1.15, fill=RGBColor(0x1E, 0x29, 0x3B), border=EMERALD)
    _lines(s1, 1.15, 4.92, 4.7, 0.9, [
        ("BOULAHBACH Zineb", 20, True, WHITE),
        ("Partie A  •  Clés, arithmétique & fractions continues", 14, False, RGBColor(0xCB, 0xD5, 0xE1)),
    ], space=4)

    _card(s1, 6.45, 4.75, 5.2, 1.15, fill=RGBColor(0x1E, 0x29, 0x3B), border=TEAL)
    _lines(s1, 6.70, 4.92, 4.7, 0.9, [
        ("AIT-IDIR Abdelkhalek", 20, True, WHITE),
        ("Partie B  •  Attaque de Wiener, seuil & évaluation", 14, False, RGBColor(0xCB, 0xD5, 0xE1)),
    ], space=4)

    _text(s1, 0.9, 6.35, 11.0, 0.45, "Contrôle Continu en binôme   •   EMSI / Honoris United Universities   •   Décembre 2026", size=15, color=RGBColor(0x94, 0xA3, 0xB8))

    # =========================================================================
    # SLIDE 2 — CONTEXTE & MODÈLE DE MENACE
    # =========================================================================
    s2 = _slide(prs)
    _header(s2, "01 • Problématique", "Pourquoi un petit exposant privé d est-il dangereux ?", 2)

    # Left: RSA in 3 clean equations
    _card(s2, 0.65, 1.65, 5.85, 4.95, top_accent=SLATE_DARK)
    _text(s2, 0.95, 1.92, 5.2, 0.45, "RSA en 3 relations", size=22, bold=True, color=SLATE_DARK)
    _pill(s2, 0.95, 2.55, 5.2, 0.65, "N = p × q      et      φ(N) = (p − 1)(q − 1)", CANVAS, SLATE_DARK, 17)
    _pill(s2, 0.95, 3.40, 5.2, 0.65, "e · d ≡ 1  (mod φ(N))", CANVAS, EMERALD, 18)
    _pill(s2, 0.95, 4.25, 5.2, 0.65, "Déchiffrement :  m = c^d mod N", CANVAS, SLATE_DARK, 17)
    _text(s2, 0.95, 5.20, 5.2, 1.1, "Coût du déchiffrement proportionnel au nombre de bits de d.\n⇒ Tentation de choisir d petit (embarqué / IoT).", size=16, color=TEXT_MUTED)

    # Right: Threat model
    _card(s2, 6.85, 1.65, 5.85, 4.95, top_accent=CORAL)
    _text(s2, 7.15, 1.92, 5.2, 0.45, "Modèle de menace", size=22, bold=True, color=CORAL)
    _lines(s2, 7.15, 2.65, 5.2, 3.6, [
        ("Clé publique seule", 19, True, SLATE_DARK),
        ("L'attaquant ne connaît que (e, N).", 16, False, TEXT_MUTED),
        ("Aucun oracle, aucun chiffré", 19, True, SLATE_DARK),
        ("Pas besoin d'interagir avec la victime.", 16, False, TEXT_MUTED),
        ("Objectif", 19, True, CORAL),
        ("Retrouver d et factoriser N en temps polynomial.", 16, False, TEXT_DARK),
    ], space=8)

    # =========================================================================
    # SLIDE 3 — PRINCIPE MATHÉMATIQUE (VISUAL CHAIN)
    # =========================================================================
    s3 = _slide(prs)
    _header(s3, "02 • Théorie", "L'idée de Wiener (1990) en 3 étapes", 3)

    # 3 connected cards
    _card(s3, 0.65, 1.85, 3.65, 3.45, top_accent=SLATE_DARK)
    _pill(s3, 0.90, 2.15, 0.55, 0.45, "1", SLATE_DARK, WHITE, 16)
    _text(s3, 1.55, 2.18, 2.5, 0.45, "Équation clé", size=20, bold=True, color=SLATE_DARK)
    _text(s3, 0.90, 2.95, 3.15, 0.6, "e·d − k·φ(N) = 1", size=22, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)
    _text(s3, 0.90, 3.80, 3.15, 1.2, "En divisant par d·φ(N) :\ne / φ(N) est très proche de k / d.", size=16, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    _arrow(s3, 4.42, 3.40)

    _card(s3, 4.98, 1.85, 3.65, 3.45, top_accent=TEAL)
    _pill(s3, 5.23, 2.15, 0.55, 0.45, "2", TEAL, WHITE, 16)
    _text(s3, 5.88, 2.18, 2.5, 0.45, "Majoration", size=20, bold=True, color=SLATE_DARK)
    _text(s3, 5.23, 2.95, 3.15, 0.6, "| e/N − k/d | < 3 / √N", size=21, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
    _text(s3, 5.23, 3.80, 3.15, 1.2, "Car N − φ(N) = p+q−1 < 3√N\n(pour q < p < 2q) et k < d.", size=16, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    _arrow(s3, 8.75, 3.40)

    _card(s3, 9.31, 1.85, 3.37, 3.45, top_accent=EMERALD)
    _pill(s3, 9.56, 2.15, 0.55, 0.45, "3", EMERALD, WHITE, 16)
    _text(s3, 10.21, 2.18, 2.3, 0.45, "Legendre", size=20, bold=True, color=SLATE_DARK)
    _text(s3, 9.56, 2.95, 2.9, 0.6, "d < (1/3) · N^(1/4)", size=22, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)
    _text(s3, 9.56, 3.80, 2.9, 1.2, "3/√N < 1/(2d²)  ⇒  k/d est\nforcément une réduite de e/N.", size=16, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # Bottom takeaway bar
    _card(s3, 0.65, 5.65, 12.03, 1.0, fill=SLATE_DARK, border=SLATE_DARK)
    _text(s3, 0.95, 5.90, 11.4, 0.55, "Complexité : l'algorithme d'Euclide ne génère que O(log N) réduites  ⇒  attaque quasi instantanée.", size=19, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    # =========================================================================
    # SLIDE 4 — PIPELINE DE RECONSTRUCTION (FLOWCHART)
    # =========================================================================
    s4 = _slide(prs)
    _header(s4, "03 • Algorithme", "De la clé publique (e, N) aux facteurs p et q", 4)

    steps = [
        ("ENTRÉE", "(e, N)", "Clé publique\nuniquement", SLATE_DARK),
        ("ÉTAPE 1", "Euclide", "Fractions continues\n& réduites (k, d)", TEAL),
        ("ÉTAPE 2", "φ = (ed−1)/k", "Test de divisibilité\npar k", EMERALD),
        ("ÉTAPE 3", "X² − sX + N = 0", "s = N − φ + 1\nΔ = s² − 4N carré ?", EMERALD),
    ]
    x = 0.65
    for idx, (tag, main_txt, desc, col) in enumerate(steps):
        _card(s4, x, 1.72, 2.68, 3.05, top_accent=col)
        _pill(s4, x + 0.25, 1.98, 1.25, 0.36, tag, col, WHITE, 12)
        _text(s4, x + 0.2, 2.58, 2.28, 0.60, main_txt, size=21, bold=True, color=SLATE_DARK, align=PP_ALIGN.CENTER)
        _text(s4, x + 0.2, 3.42, 2.28, 1.15, desc, size=15, color=TEXT_MUTED, align=PP_ALIGN.CENTER)
        if idx < 3:
            _arrow(s4, x + 2.75, 3.12, width=0.30, height=0.28, color=col)
        x += 3.11

    _card(s4, 0.65, 5.02, 12.03, 0.72, fill=SOFT_GREEN, border=EMERALD)
    _text(s4, 0.95, 5.20, 11.4, 0.42, "Validation finale :  p, q = (s ± √Δ) / 2   et   p × q == N   ⇒   Zéro faux positif possible.", size=17, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)

    # Concrete worked numerical example (N = 90 581, e = 17 993)
    _card(s4, 0.65, 5.92, 12.03, 0.86, fill=SLATE_DARK, border=SLATE_DARK)
    _text(
        s4, 0.90, 6.14, 11.5, 0.46,
        "Exemple (17 bits) :  N = 90 581,  e = 17 993   ⇒   e/N = [0 ; 5, 29, …]   ⇒   réduite 1/5   ⇒   φ = 89 964   ⇒   p = 239,  q = 379",
        size=15, bold=True, color=RGBColor(0xA7, 0xF3, 0xD0), align=PP_ALIGN.CENTER,
    )

    # =========================================================================
    # SLIDE 5 — COÛT ALGORITHMIQUE, DISPERSION & PROTOCOLE (CRYPTANALYSE)
    # =========================================================================
    s5 = _slide(prs)
    _header(s5, "04 • Protocole & complexité", "Coût de l'attaque et rigueur expérimentale", 5)

    # Top cryptanalytic KPI strip (replaces software-engineering fluff)
    kpis = [
        ("820 clés analysées", "100 essais / point + témoins", SLATE_DARK),
        ("O(log N) réduites", "28 en moyenne sous la borne", EMERALD),
        ("Moyenne ± dispersion", "Erreur standard & écart-type", TEAL),
    ]
    kx = 0.65
    for big, sub, col in kpis:
        _card(s5, kx, 1.55, 3.82, 1.15, top_accent=col)
        _text(s5, kx + 0.2, 1.72, 3.4, 0.45, big, size=22, bold=True, color=col, align=PP_ALIGN.CENTER)
        _text(s5, kx + 0.2, 2.22, 3.4, 0.35, sub, size=13, color=TEXT_MUTED, align=PP_ALIGN.CENTER)
        kx += 4.10

    # Left: Convergents cost & dispersion chart
    _card(s5, 0.65, 2.95, 7.10, 3.80)
    if CONV_PNG.exists():
        pic_c = s5.shapes.add_picture(str(CONV_PNG), Inches(0.88), Inches(3.06), height=Inches(3.56))
        pic_c.left = int(Inches(0.65) + (Inches(7.10) - pic_c.width) / 2)

    # Right: Focused experimental protocol card (no overloaded A/B credit list)
    _card(s5, 8.02, 2.95, 4.66, 3.80, top_accent=EMERALD)
    _text(s5, 8.28, 3.18, 4.2, 0.40, "Protocole expérimental", size=19, bold=True, color=SLATE_DARK)
    _lines(s5, 8.28, 3.70, 4.2, 2.9, [
        ("Fenêtre ±10 % autour du ratio cible", 15, True, EMERALD),
        ("Permet de sonder précisément la frontière d / (N^(1/4)/3).", 14, False, TEXT_DARK),
        ("Contrôle négatif : 20 clés robustes", 15, True, TEAL),
        ("Clés standard (e = 65537) testées en parallèle (0 % succès).", 14, False, TEXT_DARK),
        ("Dispersion & coût de l'échec", 15, True, SLATE_DARK),
        ("Moyenne ± SE et écart-type : au-delà de la borne, l'attaque parcourt 3 à 4× plus de réduites avant d'échouer.", 14, False, TEXT_MUTED),
    ], space=6)

    # =========================================================================
    # SLIDE 6 — DÉMO 512 à 2048 BITS (VISUAL CHART + CALLOUTS)
    # =========================================================================
    s6 = _slide(prs)
    _header(s6, "05 • Démonstration", "Factorisation en direct : de 512 à 2048 bits", 6)

    # Left: clean timing bar chart
    _card(s6, 0.65, 1.65, 7.15, 4.25)
    if TIMING_PNG.exists():
        s6.shapes.add_picture(str(TIMING_PNG), Inches(0.85), Inches(1.80), width=Inches(6.75))

    # Right: Hero callout + Vuln vs Secure comparison
    _card(s6, 8.10, 1.65, 4.58, 1.95, fill=SLATE_DARK, border=SLATE_DARK)
    _text(s6, 8.35, 1.85, 4.1, 0.4, "MODULE 2048 BITS VULNÉRABLE", size=12, bold=True, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.CENTER)
    _text(s6, 8.35, 2.25, 4.1, 0.7, "1,74 ms", size=40, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
    _text(s6, 8.35, 3.05, 4.1, 0.4, "302 réduites testées  •  p, q, d retrouvés", size=14, color=WHITE, align=PP_ALIGN.CENTER)

    _card(s6, 8.10, 3.85, 4.58, 2.05, fill=SOFT_GREEN, border=EMERALD)
    _text(s6, 8.35, 4.05, 4.1, 0.4, "TÉMOIN ROBUSTE (512 BITS, e = 65537)", size=12, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)
    _text(s6, 8.35, 4.50, 4.1, 0.55, "Attaque échouée", size=24, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)
    _text(s6, 8.35, 5.15, 4.1, 0.5, "|d| = 510 bits  ≫  borne (127 bits)", size=15, color=TEXT_DARK, align=PP_ALIGN.CENTER)

    # Bottom terminal command bar
    _card(s6, 0.65, 6.12, 12.03, 0.68, fill=SLATE_DARK, border=SLATE_DARK)
    _text(s6, 0.90, 6.28, 11.5, 0.4, "$  py -3 main.py demo --bits 512 1024 2048     |     py -3 main.py compare-secure --bits 512", size=14, color=RGBColor(0xA7, 0xF3, 0xD0), font="Consolas")

    # =========================================================================
    # SLIDE 7 — ÉVALUATION DU SEUIL (DATA-FIRST)
    # =========================================================================
    s7 = _slide(prs)
    _header(s7, "06 • Évaluation chiffrée", "Seuil expérimental : 100 essais par point de mesure", 7)

    _card(s7, 0.65, 1.65, 8.05, 5.05)
    if CURVE_PNG.exists():
        s7.shapes.add_picture(str(CURVE_PNG), Inches(0.80), Inches(1.80), width=Inches(7.75))

    # Right: 3 stacked visual regime cards
    _card(s7, 8.98, 1.65, 3.70, 1.50, fill=SOFT_GREEN, border=EMERALD)
    _text(s7, 9.20, 1.80, 3.3, 0.35, "SOUS LA BORNE  (≤ 1×)", size=13, bold=True, color=EMERALD)
    _text(s7, 9.20, 2.15, 3.3, 0.5, "100 % de succès", size=24, bold=True, color=SLATE_DARK)
    _text(s7, 9.20, 2.68, 3.3, 0.35, "400 / 400 essais réussis", size=14, color=TEXT_MUTED)

    _card(s7, 8.98, 3.40, 3.70, 1.55, fill=SOFT_AMBER, border=AMBER)
    _text(s7, 9.20, 3.52, 3.3, 0.32, "ZONE DE TRANSITION", size=13, bold=True, color=AMBER)
    _text(s7, 9.20, 3.85, 3.3, 0.62, "1,5× : 98 %   •   2× : 73 %\n4× : 20 %    •   8× : 6 %", size=14, bold=True, color=SLATE_DARK)
    _text(s7, 9.20, 4.52, 3.3, 0.35, "Condition suffisante, non nécessaire", size=12.5, color=TEXT_MUTED)

    _card(s7, 8.98, 5.20, 3.70, 1.50, fill=WHITE, border=SLATE_DARK)
    _text(s7, 9.20, 5.35, 3.3, 0.35, "CLÉ ROBUSTE (e = 65537)", size=13, bold=True, color=SLATE_DARK)
    _text(s7, 9.20, 5.70, 3.3, 0.5, "0 % de succès", size=24, bold=True, color=CORAL)
    _text(s7, 9.20, 6.23, 3.3, 0.35, "d ≈ N, hors d'atteinte", size=14, color=TEXT_MUTED)

    # =========================================================================
    # SLIDE 8 — LIMITES, BONEH–DURFEE & CONTRE-MESURES
    # =========================================================================
    s8 = _slide(prs)
    _header(s8, "07 • Analyse critique", "Limites, Boneh–Durfee et contre-mesures", 8)

    # Visual security scale at top
    _card(s8, 0.65, 1.65, 12.03, 1.45)
    _text(s8, 0.90, 1.78, 11.5, 0.35, "ÉCHELLE DE SÉCURITÉ SELON LA TAILLE DE L'EXPOSANT PRIVÉ d", size=12, bold=True, color=TEXT_MUTED)
    _pill(s8, 0.90, 2.25, 3.3, 0.55, "Wiener : d < N^(0,25) / 3", CORAL, WHITE, 15)
    _pill(s8, 4.35, 2.25, 3.7, 0.55, "Boneh–Durfee : d < N^(0,292)", AMBER, WHITE, 15)
    _pill(s8, 8.20, 2.25, 4.2, 0.55, "Zone sûre : d ≈ N  (e = 65537)", EMERALD, WHITE, 15)

    # Bottom 2 cards
    _card(s8, 0.65, 3.40, 5.85, 3.25, top_accent=AMBER)
    _text(s8, 0.95, 3.68, 5.2, 0.45, "Limites & extension théorique", size=20, bold=True, color=SLATE_DARK)
    _lines(s8, 0.95, 4.28, 5.2, 2.1, [
        ("Wiener suppose p et q de taille équilibrée (q < p < 2q).", 16, False, TEXT_DARK),
        ("Boneh–Durfee (1999) étend l'attaque à N^(0,292) via LLL.", 16, False, TEXT_DARK),
        ("⇒ Être juste au-dessus de N^(1/4) ne protège pas.", 16, True, AMBER),
    ], space=12)

    _card(s8, 6.85, 3.40, 5.85, 3.25, top_accent=EMERALD)
    _text(s8, 7.15, 3.68, 5.2, 0.45, "Contre-mesures recommandées", size=20, bold=True, color=EMERALD)
    _lines(s8, 7.15, 4.28, 5.2, 2.1, [
        ("Garder d grand en fixant e = 65537 (standard).", 16, False, TEXT_DARK),
        ("Accélérer via RSA-CRT : ne pas choisir dp et dq artificiellement petits (+ protection fautes).", 16, False, TEXT_DARK),
        ("Éthique : tests exclusivement sur nos propres clés.", 16, False, TEXT_MUTED),
    ], space=12)

    # =========================================================================
    # SLIDE 9 — CONCLUSION (3 CLEAN TAKEAWAYS, NO Q&A LINE)
    # =========================================================================
    s9 = _slide(prs)
    _header(s9, "08 • Conclusion", "Ce qu'il faut retenir", 9)

    takeaways = [
        ("01", "Faille fatale en temps polynomial", "Un petit exposant privé d permet de factoriser même un module RSA de 2048 bits en moins de 2 ms.", CORAL),
        ("02", "Seuil confirmé sur 100 essais / point", "100 % de succès sous N^(1/4)/3, décroissance progressive au-delà, et 0 % sur une clé standard.", EMERALD),
        ("03", "Défense simple et rigoureuse", "Conserver d grand (e = 65537) et utiliser RSA-CRT sans raccourcir artificiellement dp et dq.", SLATE_DARK),
    ]
    ty = 1.75
    for num, head, body, col in takeaways:
        _card(s9, 0.85, ty, 11.63, 1.38, top_accent=None, border=BORDER)
        _pill(s9, 1.15, ty + 0.34, 0.85, 0.70, num, col, WHITE, 22)
        _text(s9, 2.25, ty + 0.22, 9.9, 0.45, head, size=22, bold=True, color=SLATE_DARK)
        _text(s9, 2.25, ty + 0.72, 9.9, 0.55, body, size=17, color=TEXT_MUTED)
        ty += 1.58

    # References footnote
    _text(
        s9, 0.85, 6.52, 11.63, 0.38,
        "Références :  M. J. Wiener (1990), IEEE Trans. Info. Theory  •  D. Boneh (1999), Notices AMS  •  D. Boneh & G. Durfee (2000), IEEE Trans. Info. Theory.",
        size=12, color=TEXT_MUTED, align=PP_ALIGN.CENTER,
    )

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    p = build()
    print(f"[ok] wrote {p}")
