#!/usr/bin/env python3
"""Generate the 10-15 page French academic report for Project 10 (.docx).

Output: docs/rapport_projet10_wiener.docx
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT_DOCX = ROOT / "docs" / "rapport_projet10_wiener.docx"
EMSI_LOGO = ROOT / "docs" / "assets" / "emsi_logo.png"
HONORIS_LOGO = ROOT / "docs" / "assets" / "honoris_logo.png"
CURVE_PNG = ROOT / "out" / "reproduce" / "success_curve.png"
TIMING_PNG = ROOT / "out" / "reproduce" / "timing_chart.png"
CONV_PNG = ROOT / "out" / "reproduce" / "convergents_chart.png"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
EMERALD = RGBColor(0x0B, 0x6E, 0x4F)
DARK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x5B, 0x67, 0x7A)


def _shade_cell(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run1 = p.add_run("Projet 10 — Attaque de Wiener sur RSA (EMSI / Honoris)   |   Page ")
    run1.font.name = "Calibri"
    run1.font.size = Pt(9)
    run1.font.color.rgb = MUTED

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def _h1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = NAVY
    # Bottom emerald accent border
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="0B6E4F"/></w:pBdr>'
    )
    pPr.append(pBdr)


def _h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = EMERALD


def _para(doc: Document, text: str, *, bold_prefix: str | None = None, space_after: float = 6) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(11)
        rb.font.bold = True
        rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.color.rgb = DARK


def _bullet(doc: Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    rb = p.add_run(bold_prefix)
    rb.font.name = "Calibri"
    rb.font.size = Pt(11)
    rb.font.bold = True
    rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.color.rgb = DARK


def _eq(doc: Document, formula: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(formula)
    r.font.name = "Cambria Math"
    r.font.size = Pt(11.5)
    r.font.bold = True
    r.font.color.rgb = NAVY


def _callout(doc: Document, title: str, body: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    _shade_cell(cell, "F1F5F9")
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:left w:val="single" w:sz="18" w:space="0" w:color="0B6E4F"/>'
        '<w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        "</w:tcBorders>"
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    rt = p.add_run(title + "\n")
    rt.font.name = "Calibri"
    rt.font.size = Pt(11)
    rt.font.bold = True
    rt.font.color.rgb = EMERALD
    rb = p.add_run(body)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10.5)
    rb.font.color.rgb = DARK
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    for j, h in enumerate(headers):
        c = tbl.cell(0, j)
        _shade_cell(c, "0F172A")
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, row in enumerate(rows, start=1):
        bg = "FFFFFF" if i % 2 == 1 else "F8FAFC"
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            _shade_cell(c, bg)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            r.font.color.rgb = DARK
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def _figure(doc: Document, img: Path, caption: str, width_in: float = 5.8) -> None:
    if not img.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(str(img), width=Inches(width_in))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(10)
    r = pc.add_run(caption)
    r.font.name = "Calibri"
    r.font.size = Pt(9.5)
    r.font.italic = True
    r.font.color.rgb = MUTED


def build() -> Path:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    section.different_first_page_header_footer = True
    _add_page_number_footer(section)

    # =========================================================================
    # PAGE DE GARDE
    # =========================================================================
    logo_tbl = doc.add_table(rows=1, cols=2)
    logo_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = logo_tbl.cell(0, 0), logo_tbl.cell(0, 1)
    if EMSI_LOGO.exists():
        c0.paragraphs[0].add_run().add_picture(str(EMSI_LOGO), height=Inches(0.62))
    if HONORIS_LOGO.exists():
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.add_run().add_picture(str(HONORIS_LOGO), height=Inches(0.68))

    for _ in range(3):
        doc.add_paragraph()

    p_tag = doc.add_paragraph()
    p_tag.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = p_tag.add_run("CONTRÔLE CONTINU DE CRYPTANALYSE EN BINÔME  •  PROJET 10")
    rt.font.name = "Calibri"
    rt.font.size = Pt(12)
    rt.font.bold = True
    rt.font.color.rgb = EMERALD

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    rtitle = p_title.add_run("RSA à petit exposant privé :\nAttaque de Wiener (1990)")
    rtitle.font.name = "Calibri"
    rtitle.font.size = Pt(28)
    rtitle.font.bold = True
    rtitle.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(10)
    rsub = p_sub.add_run(
        "Implémentation, démonstration sur modules de 512 à 2048 bits,\n"
        "étude statistique du seuil et analyse des contre-mesures"
    )
    rsub.font.name = "Calibri"
    rsub.font.size = Pt(13)
    rsub.font.color.rgb = MUTED

    for _ in range(3):
        doc.add_paragraph()

    meta_tbl = doc.add_table(rows=3, cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_tbl.style = "Table Grid"
    meta_rows = [
        ("Membre A (Construction)", "BOULAHBACH Zineb — Génération de clés, arithmétique, fractions continues"),
        ("Membre B (Attaque & Évaluation)", "AIT-IDIR Abdelkhalek — Attaque de Wiener, campagne de seuil, analyse des limites"),
        ("Établissement & Date", "École Marocaine des Sciences de l'Ingénieur (EMSI / Honoris) — Décembre 2026"),
    ]
    for i, (k, v) in enumerate(meta_rows):
        _shade_cell(meta_tbl.cell(i, 0), "F1F5F9")
        pk = meta_tbl.cell(i, 0).paragraphs[0].add_run(k)
        pk.font.name = "Calibri"
        pk.font.size = Pt(10.5)
        pk.font.bold = True
        pk.font.color.rgb = NAVY
        pv = meta_tbl.cell(i, 1).paragraphs[0].add_run(v)
        pv.font.name = "Calibri"
        pv.font.size = Pt(10.5)
        pv.font.color.rgb = DARK

    doc.add_page_break()

    # =========================================================================
    # RÉSUMÉ & SOMMAIRE
    # =========================================================================
    _h1(doc, "Résumé")
    _para(
        doc,
        "Le cryptosystème RSA constitue depuis près de cinquante ans l'un des piliers de la cryptographie "
        "asymétrique moderne. Sa sécurité repose sur la difficulté pratique de factoriser un grand entier "
        "composé N = p × q, produit de deux grands nombres premiers distincts. Toutefois, le coût du "
        "déchiffrement ou de la signature — calculé par exponentiation modulaire c^d mod N — croît "
        "linéairement avec la taille binaire de l'exposant privé d. Pour alléger ce calcul sur des "
        "architectures contraintes (cartes à puce, systèmes embarqués, objets connectés), une optimisation "
        "naïve consiste à choisir un exposant privé d de faible taille.",
    )
    _para(
        doc,
        "En 1990, Michael J. Wiener a démontré que cette optimisation détruit complètement la sécurité "
        "de RSA dès que d < (1/3) · N^(1/4) : à partir de la seule clé publique (e, N), un attaquant peut "
        "retrouver d et factoriser N en temps polynomial en calculant les réduites du développement en "
        "fraction continue de e/N. Dans ce projet, nous formalisons la preuve de ce résultat, implémentons "
        "un banc d'essai complet en Python (séparé en parties A et B), validons l'attaque sur des modules "
        "de 512 à 2048 bits (factorisation en moins de 2 ms), et caractérisons empiriquement la frontière "
        "d'efficacité sur 820 clés (100 essais par point de mesure, avec moyenne et dispersion). Enfin, "
        "nous discutons les limites de l'attaque classique, l'amélioration théorique de Boneh–Durfee "
        "(d < N^0,292) et les contre-mesures standard (e = 65537, RSA-CRT maîtrisé).",
    )

    _h1(doc, "Plan du rapport")
    plan_items = [
        ("Section 1 — ", "Introduction, rappels sur RSA et modèle de menace"),
        ("Section 2 — ", "Fondements mathématiques de l'attaque de Wiener et exemple numérique détaillé"),
        ("Section 3 — ", "Architecture logicielle, répartition A/B, complexité et validation"),
        ("Section 4 — ", "Protocole expérimental et évaluation chiffrée (512–2048 bits et seuil à 100 essais/point)"),
        ("Section 5 — ", "Analyse critique, limites, extension de Boneh–Durfee, contre-mesures et éthique"),
        ("Section 6 — ", "Conclusion générale et références bibliographiques"),
    ]
    for pref, txt in plan_items:
        _bullet(doc, pref, txt)

    doc.add_page_break()

    # =========================================================================
    # SECTION 1
    # =========================================================================
    _h1(doc, "1. Introduction et modèle de menace")
    _h2(doc, "1.1 Rappels sur le cryptosystème RSA")
    _para(
        doc,
        "Introduit en 1978 par Rivest, Shamir et Adleman, le schéma RSA génère deux grands nombres premiers "
        "distincts p et q de taille comparable (généralement q < p < 2q afin d'éviter la factorisation de "
        "Fermat lorsque p et q sont trop proches, tout en maintenant une taille équilibrée des facteurs). "
        "Le module public est N = p × q, et l'indicatrice d'Euler du groupe multiplicatif (Z/NZ)* vaut :",
    )
    _eq(doc, "φ(N) = (p − 1)(q − 1) = N − (p + q) + 1.")
    _para(
        doc,
        "On sélectionne ensuite un exposant public e vérifiant 1 < e < φ(N) et gcd(e, φ(N)) = 1, puis "
        "l'exposant privé d comme unique inverse modulaire de e modulo φ(N) :",
    )
    _eq(doc, "e · d ≡ 1  (mod φ(N)),     soit     ∃ k ∈ N*,   e · d − k · φ(N) = 1.")
    _para(
        doc,
        "La paire (e, N) est diffusée publiquement ; le triplet (d, p, q) est conservé secret. Pour un "
        "message m ∈ Z/NZ, le chiffrement vaut c = m^e mod N et le déchiffrement m = c^d mod N. La "
        "connaissance de la factorisation (p, q) équivaut à celle de φ(N), qui permet immédiatement "
        "de recalculer d via l'algorithme d'Euclide étendu.",
    )

    _h2(doc, "1.2 Motivation pratique d'un petit exposant privé")
    _para(
        doc,
        "L'exponentiation modulaire par mise au carré et multiplication (square-and-multiply) requiert "
        "environ log2(d) mises au carré et, en moyenne, (1/2) log2(d) multiplications modulo N. Dans une "
        "configuration RSA standard de 2048 bits avec e = 65537, l'exposant privé d possède typiquement "
        "2048 bits, ce qui rend le déchiffrement et la signature beaucoup plus coûteux que le chiffrement "
        "ou la vérification (qui ne demandent que 17 opérations modulaires pour e = 2^16 + 1).",
    )
    _para(
        doc,
        "Sur des plateformes limitées en énergie ou en puissance de calcul (cartes à puce, terminaux "
        "embarqués, serveurs TLS fortement sollicités), il peut donc sembler judicieux de choisir d'abord "
        "un petit exposant privé d (par exemple de 128 ou 256 bits) puis d'en déduire e = d^(-1) mod φ(N). "
        "L'attaque de Wiener montre que cette démarche crée une vulnérabilité catastrophique.",
    )

    _h2(doc, "1.3 Modèle de menace")
    _para(
        doc,
        "L'attaque de Wiener opère dans le modèle le plus favorable au défenseur et le plus contraignant "
        "pour l'attaquant : une attaque à clé publique seule (public-key-only attack).",
    )
    _bullet(doc, "Connaissance de l'attaquant : ", "uniquement la clé publique (e, N).")
    _bullet(doc, "Ressources non requises : ", "aucun couple clair-chiffré, aucun oracle de déchiffrement, aucun canal auxiliaire.")
    _bullet(doc, "Objectif : ", "retrouver exactement d et factoriser N = p × q en temps polynomial en log(N).")

    # =========================================================================
    # SECTION 2
    # =========================================================================
    _h1(doc, "2. Fondements mathématiques de l'attaque de Wiener")
    _h2(doc, "2.1 Approximation rationnelle de e/N")
    _para(
        doc,
        "Partons de l'identité de Bézout liant les exposants RSA : e · d − k · φ(N) = 1 avec k ≥ 1. "
        "En divisant par d · φ(N), on observe que k/d est une approximation extrêmement fine de e/φ(N) :",
    )
    _eq(doc, "| e / φ(N) − k / d | = 1 / (d · φ(N)).")
    _para(
        doc,
        "L'attaquant ne connaît pas φ(N), mais il connaît N. Or la différence entre N et φ(N) vaut "
        "N − φ(N) = p + q − 1. Supposons les deux facteurs premiers de taille équilibrée, au sens "
        "classique q < p < 2q. Comme N = pq, on a q < √N < p < 2q < 2√N, d'où l'encadrement :",
    )
    _eq(doc, "p + q − 1 < 2√N + √N = 3√N.")
    _para(
        doc,
        "Remplaçons maintenant φ(N) par N dans l'approximation de k/d :",
    )
    _eq(doc, "| e / N − k / d | = | (e·d − k·N) / (d·N) | = | (1 − k·(N − φ(N))) / (d·N) |.")
    _para(
        doc,
        "Comme k ≥ 1 et N − φ(N) = p + q − 1 ≥ 1, le numérateur est inférieur en valeur absolue à "
        "k · (p + q − 1) < 3k√N. Par ailleurs, puisque e < φ(N), l'égalité k·φ(N) = e·d − 1 < φ(N)·d "
        "implique strictement k < d. On en déduit la majoration fondamentale :",
    )
    _eq(doc, "| e / N − k / d | < (3k√N) / (d·N) = 3k / (d√N) < 3 / √N.")

    _h2(doc, "2.2 Théorème de Legendre et borne de Wiener")
    _callout(
        doc,
        "Théorème de Legendre (fractions continues)",
        "Soit α ∈ R et k/d ∈ Q une fraction irréductible (gcd(k, d) = 1, d > 0). "
        "Si |α − k/d| < 1 / (2d²), alors k/d est nécessairement l'une des réduites (convergents) "
        "du développement en fraction continue simple de α.",
    )
    _para(
        doc,
        "Dans notre contexte, e·d − k·φ(N) = 1 implique immédiatement gcd(k, d) = 1 (par Bézout). "
        "Pour garantir que k/d apparaisse parmi les réduites de α = e/N, il suffit donc que la "
        "majoration précédente vérifie la condition de Legendre :",
    )
    _eq(doc, "3 / √N < 1 / (2d²)   ⟺   6d² < √N   ⟺   d < (1 / √6) · N^(1/4) ≈ 0,408 · N^(1/4).")
    _para(
        doc,
        "Par convention (et pour absorber les constantes exactes sur les variantes d'hypothèses de taille "
        "des facteurs), on retient la borne suffisante de Wiener (1990) :",
    )
    _eq(doc, "d < (1 / 3) · N^(1/4).")
    _para(
        doc,
        "Un point crucial — que nos expériences de la section 4 confirmeront — est que cette inégalité "
        "est une condition suffisante mais non nécessaire : en moyenne, p + q est proche de 2√N (et non "
        "de la borne pire-cas 3√N), et k est souvent sensiblement inférieur à d. L'attaque peut donc "
        "continuer à réussir au-delà de (1/3) · N^(1/4), mais avec une probabilité qui décroît rapidement.",
    )

    _h2(doc, "2.3 Développement en fraction continue et réduites")
    _para(
        doc,
        "Tout rationnel positif e/N admet un développement fini en fraction continue [a_0 ; a_1, …, a_m] "
        "obtenu directement par les quotients successifs de l'algorithme d'Euclide appliqué à (e, N). "
        "Les réduites h_i / k_i (notées k_i / d_i dans le contexte RSA) satisfont la récurrence :",
    )
    _eq(doc, "k_(-2)=0, k_(-1)=1 ;  d_(-2)=1, d_(-1)=0 ;   k_i = a_i·k_(i-1) + k_(i-2),   d_i = a_i·d_(i-1) + d_(i-2).")
    _para(
        doc,
        "Par le théorème de Lamé sur l'algorithme d'Euclide, le nombre total de quotients partiels — "
        "et donc de réduites — est borné par O(log N) (en pratique environ 0,15 × log2(N) à 0,6 × log2(N) "
        "selon la taille de e et N).",
    )

    _h2(doc, "2.4 Reconstruction de φ(N), p et q : absence de faux positifs")
    _para(
        doc,
        "Pour chaque réduite candidate (k, d) avec k > 0 et d > 0, l'attaquant teste successivement :",
    )
    _bullet(doc, "1. Intégralité de φ : ", "vérifier que k divise (e·d − 1) ; poser φ̂ = (e·d − 1) / k et rejeter si φ̂ ≤ 0 ou φ̂ ≥ N.")
    _bullet(doc, "2. Somme candidate : ", "calculer s = N − φ̂ + 1 (qui vaut p + q si φ̂ = φ(N)).")
    _bullet(doc, "3. Équation quadratique : ", "p et q sont les racines de X² − s·X + N = 0. Calculer le discriminant Δ = s² − 4N et vérifier que Δ est un carré parfait (Δ = r² via racine carrée entière exacte isqrt) et que s ± r est pair.")
    _bullet(doc, "4. Certificat de factorisation : ", "poser p̂ = (s − r)/2 et q̂ = (s + r)/2, puis vérifier p̂ > 1, q̂ > 1 et p̂ · q̂ = N.")
    _para(
        doc,
        "Parce que le test final vérifie directement l'égalité p̂ · q̂ = N avec deux entiers non triviaux, "
        "l'algorithme ne peut produire aucun faux positif.",
    )

    _h2(doc, "2.5 Exemple numérique pas à pas (module 17 bits)")
    _para(
        doc,
        "Considérons la clé publique RSA vulnérable N = 90 581 (17 bits) et e = 17 993 (construite à "
        "partir de p = 239, q = 379, φ(N) = 89 964 et d = 5). Ici, la borne de Wiener vaut "
        "⌊90 581^(1/4) / 3⌋ = ⌊17,34 / 3⌋ = 5. Développons e/N en fraction continue :",
    )
    _table(
        doc,
        ["Étape i", "Division euclidienne", "Quotient a_i", "Réduite k_i / d_i", "Test Wiener"],
        [
            ["0", "17 993 = 0 × 90 581 + 17 993", "0", "0 / 1", "k = 0 (ignoré)"],
            ["1", "90 581 = 5 × 17 993 + 616", "5", "1 / 5", "φ̂ = (17 993×5 − 1)/1 = 89 964"],
            ["2", "17 993 = 29 × 616 + 129", "29", "29 / 146", "(inutile : déjà factorisé)"],
        ],
    )
    _para(
        doc,
        "Dès la deuxième réduite (k = 1, d = 5), on obtient s = 90 581 − 89 964 + 1 = 618, puis "
        "Δ = 618² − 4 × 90 581 = 381 924 − 362 324 = 19 600 = 140². Les racines valent "
        "p = (618 − 140)/2 = 239 et q = (618 + 140)/2 = 379. On vérifie 239 × 379 = 90 581 : "
        "le module est factorisé en 2 réduites.",
    )

    doc.add_page_break()

    # =========================================================================
    # SECTION 3
    # =========================================================================
    _h1(doc, "3. Architecture logicielle, répartition A/B et complexité")
    _h2(doc, "3.1 Répartition des rôles et interface convenue")
    _para(
        doc,
        "Conformément au cadre commun du projet, le développement a été découpé dès la première semaine "
        "autour d'une interface stable entre le module de construction (Partie A) et le module d'attaque "
        "et d'évaluation (Partie B), permettant un travail en parallèle et une intégration directe.",
    )
    _table(
        doc,
        ["Rôle", "Responsable", "Modules Python", "Responsabilités principales"],
        [
            [
                "Partie A\n(Construction)",
                "BOULAHBACH Zineb",
                "src/number_theory.py\nsrc/continued_fractions.py\nsrc/keygen.py",
                "Test de primalité Miller–Rabin (40 tours), Euclide étendu, inverse modulaire, "
                "racine entière k-ième, fractions continues, génération de clés vulnérables et robustes.",
            ],
            [
                "Partie B\n(Attaque & Éval.)",
                "AIT-IDIR Abdelkhalek",
                "src/wiener.py\nsrc/experiments.py",
                "Implémentation de wiener_attack(e, N) sans oracle privé, validation quadratique, "
                "campagne de seuil à 100 essais/point, calcul moyenne/dispersion et figures.",
            ],
            [
                "Intégration",
                "Binôme A + B",
                "main.py\nscripts/reproduce.py\ntests/",
                "CLI (demo, attack, compare-secure, experiment), script de campagne, "
                "suite de 14 tests unitaires automatisés (pytest).",
            ],
        ],
    )

    _h2(doc, "3.2 Détails d'implémentation critiques")
    _bullet(
        doc,
        "Génération de clés vulnérables ciblées : ",
        "la fonction generate_vulnerable_rsa(bits, fraction_of_bound) tire deux nombres premiers "
        "équilibrés via Miller–Rabin (40 tours, probabilité d'erreur < 2^(-80)) et échantillonne un "
        "exposant privé impair d copremier avec φ(N) dans une fenêtre étroite de ±10 % autour de "
        "fraction_of_bound × ⌊N^(1/4)/3⌋. Ce fenêtrage est indispensable pour explorer finement "
        "la transition autour du seuil théorique sans diluer les points de mesure.",
    )
    _bullet(
        doc,
        "Arithmétique exacte sans flottants : ",
        "toute l'attaque (fractions continues, racine carrée entière isqrt, racine quatrième entière "
        "par dichotomie) travaille exclusivement sur les entiers multiprécision de Python. Aucune "
        "perte de précision flottante ne peut donc fausser l'attaque, même à 2048 bits.",
    )
    _bullet(
        doc,
        "Validation automatisée : ",
        "une suite de 14 tests unitaires pytest (tests/test_continued_fractions.py, "
        "tests/test_wiener.py, tests/test_keygen_cli.py) vérifie la correction des fractions continues, "
        "la factorisation effective sur clés vulnérables, l'échec sur clés robustes (e = 65537) et "
        "les commandes CLI.",
    )

    _h2(doc, "3.3 Analyse de complexité")
    _para(
        doc,
        "Soit n = log2(N) la taille binaire du module RSA. L'algorithme d'Euclide sur (e, N) effectue "
        "O(n) divisions euclidiennes, produisant O(n) réduites. Pour chaque réduite, le calcul de φ̂, "
        "du discriminant Δ = s² − 4N et de isqrt(Δ) coûte O(M(n)), où M(n) est le coût d'une "
        "multiplication de deux entiers de n bits (O(n²) en naïf, O(n^1,585) avec Karatsuba utilisé "
        "par CPython). La complexité globale de l'attaque est donc polynomiale en n :",
    )
    _eq(doc, "T(n) = O(n · M(n)) = O(n³)  en arithmétique scolaire   (O(n^2,585) en pratique sous Python).")
    _para(
        doc,
        "En mémoire, seuls les deux termes précédents de la récurrence des réduites sont nécessaires, "
        "soit un espace O(n) (ou O(n²) si l'on stocke l'ensemble des réduites).",
    )

    doc.add_page_break()

    # =========================================================================
    # SECTION 4
    # =========================================================================
    _h1(doc, "4. Protocole expérimental et évaluation chiffrée")
    _h2(doc, "4.1 Protocole et reproductibilité")
    _para(
        doc,
        "Le protocole expérimental (grille de ratios cibles, 100 essais par point de mesure, tailles "
        "de modules, SEED = 0) est figé et automatisé dans scripts/reproduce.py. La génération des "
        "nombres premiers RSA repose sur le générateur cryptographique du système (secrets) : chaque "
        "exécution évalue ainsi l'attaque sur de nouvelles clés aléatoires et produit des résultats "
        "statistiquement équivalents (et non des clés identiques bit à bit). Tous les résultats bruts "
        "sont exportés en CSV et JSON dans out/reproduce/.",
    )

    _h2(doc, "4.2 Démonstration sur des modules de 512 à 2048 bits")
    _para(
        doc,
        "Nous évaluons d'abord l'attaque sur des clés vulnérables de tailles industrielles (512, 1024 "
        "et 2048 bits) avec d ≈ 0,5 × ⌊N^(1/4)/3⌋, ainsi que sur un témoin négatif robuste (512 bits, "
        "e = 65537).",
    )
    _table(
        doc,
        ["Configuration", "Taille N", "Taille d", "Borne N^(1/4)/3", "Réduites testées", "Succès", "Temps"],
        [
            ["Vulnérable", "512 bits", "126 bits", "127 bits", "70", "Oui", "0,20 ms"],
            ["Vulnérable", "1024 bits", "254 bits", "255 bits", "160", "Oui", "0,74 ms"],
            ["Vulnérable", "2048 bits", "510 bits", "511 bits", "302", "Oui", "1,74 ms"],
            ["Robuste (e=65537)", "512 bits", "510 bits", "127 bits", "12", "Non", "< 0,10 ms"],
        ],
    )
    _figure(
        doc,
        TIMING_PNG,
        "Figure 1 — Temps de factorisation par l'attaque de Wiener sur clés RSA vulnérables de 512 à 2048 bits.",
        width_in=5.2,
    )
    _para(
        doc,
        "Même pour un module de 2048 bits, l'attaque ne teste que 302 réduites et retrouve exactement "
        "p, q et d en 1,74 ms. Le nombre de réduites croît approximativement linéairement avec la "
        "taille binaire de N (70 → 160 → 302 lorsque n double), confirmant la borne O(log N).",
    )

    _h2(doc, "4.3 Étude statistique du seuil (100 essais par point de mesure)")
    _para(
        doc,
        "Afin de caractériser précisément la frontière d'efficacité avec moyenne et dispersion, nous "
        "balayons 8 valeurs du rapport cible d / (⌊N^(1/4)/3⌋) de 0,25 à 8,00 sur des modules de 192 "
        "bits (100 essais indépendants par point), complétés par 20 clés robustes (e = 65537) en "
        "contrôle négatif, soit 820 clés analysées au total. L'incertitude sur le taux de succès est "
        "mesurée par l'erreur standard binomiale SE = √(p̂(1−p̂)/n) (intervalle de confiance à 95 % : "
        "±1,96·SE), et la dispersion du temps et du nombre de réduites par l'écart-type empirique.",
    )
    _table(
        doc,
        ["Ratio cible", "Ratio moyen", "Essais", "Succès (± SE)", "Réduites (moy. ± σ)", "Temps ms (moy. ± σ)"],
        [
            ["0,25", "0,249", "100", "1,000 ± 0,000", "27,4 ± 3,8", "0,064 ± 0,012"],
            ["0,50", "0,499", "100", "1,000 ± 0,000", "28,6 ± 3,8", "0,068 ± 0,018"],
            ["0,90", "0,899", "100", "1,000 ± 0,000", "29,3 ± 4,4", "0,072 ± 0,038"],
            ["1,00", "0,997", "100", "1,000 ± 0,000", "28,8 ± 4,5", "0,071 ± 0,019"],
            ["1,50", "1,487", "100", "0,980 ± 0,014", "31,2 ± 12,8", "0,073 ± 0,019"],
            ["2,00", "1,982", "100", "0,730 ± 0,044", "52,0 ± 37,6", "0,099 ± 0,046"],
            ["4,00", "4,005", "100", "0,200 ± 0,040", "97,8 ± 35,1", "0,130 ± 0,053"],
            ["8,00", "7,880", "100", "0,060 ± 0,024", "108,3 ± 22,5", "0,132 ± 0,052"],
            ["∞ (robuste)", "≫ 10^40", "20", "0,000 ± 0,000", "12,0 ± 0,0", "0,032 ± 0,005"],
        ],
    )
    _figure(
        doc,
        CURVE_PNG,
        "Figure 2 — Taux de succès empirique de l'attaque de Wiener selon d / (N^(1/4)/3) (n = 100 essais/point, IC 95 %).",
        width_in=5.6,
    )
    _figure(
        doc,
        CONV_PNG,
        "Figure 3 — Nombre moyen de réduites testées (± écart-type) selon le ratio cible d / (N^(1/4)/3).",
        width_in=5.4,
    )

    _h2(doc, "4.4 Interprétation des trois régimes observés")
    _bullet(
        doc,
        "Régime garanti (ratio ≤ 1,00) : ",
        "400 succès sur 400 essais (100 %). Le coût reste très stable autour de 28 réduites "
        "(écart-type ≈ 4) car la bonne réduite est toujours trouvée rapidement.",
    )
    _bullet(
        doc,
        "Régime de transition (1,50 à 8,00) : ",
        "le taux de succès chute de 98 % (à 1,5×) à 73 % (à 2×), puis 20 % (à 4×) et 6 % (à 8×). "
        "Ce phénomène s'explique par le fait que la borne N^(1/4)/3 provient de majorations pire-cas "
        "(p+q < 3√N et k < d). Parallèlement, la dispersion du nombre de réduites explose puis "
        "se stabilise autour de 98–108 réduites : lorsqu'elle échoue, l'attaque doit épuiser "
        "l'ensemble du développement en fraction continue — soit 3 à 4 fois plus de réduites "
        "que dans le régime garanti.",
    )
    _bullet(
        doc,
        "Régime robuste (e = 65537) : ",
        "0 % de succès sur les 20 clés témoins. Comme e est petit, le développement de e/N est très "
        "court (12 réduites en moyenne) et d ≈ N reste totalement hors d'atteinte.",
    )

    doc.add_page_break()

    # =========================================================================
    # SECTION 5
    # =========================================================================
    _h1(doc, "5. Analyse critique, limites et contre-mesures")
    _h2(doc, "5.1 Limites de l'attaque classique de Wiener")
    _bullet(
        doc,
        "Barrière de N^(1/4) : ",
        "dès que d dépasse de quelques facteurs la borne (1/3)·N^(1/4), la fraction k/d cesse "
        "d'apparaître dans les réduites de e/N et l'attaque échoue avec une probabilité proche de 1.",
    )
    _bullet(
        doc,
        "Hypothèse d'équilibre entre p et q : ",
        "la démonstration suppose q < p < 2q. Si les facteurs premiers étaient fortement déséquilibrés, "
        "p + q serait nettement supérieur à 3√N, dégradant l'approximation φ(N) ≈ N et abaissant la "
        "borne de Wiener (tout en exposant toutefois N à d'autres méthodes de factorisation).",
    )
    _bullet(
        doc,
        "Sensibilité à la taille de e : ",
        "si l'on ajoutait artificiellement un grand multiple de φ(N) à e (de sorte que e > N^(3/2)), "
        "la condition k < d ne serait plus satisfaite et la borne classique de Wiener tomberait. "
        "En pratique, e est toujours choisi inférieur à φ(N) pour ne pas alourdir le chiffrement.",
    )

    _h2(doc, "5.2 Extension théorique : attaque de Boneh–Durfee (1999/2000)")
    _para(
        doc,
        "En 1999, Dan Boneh et Glenn Durfee ont montré que la borne de Wiener n'est pas optimale. "
        "En reformulant la congruence e·d ≡ 1 (mod φ(N)) comme la recherche de petites racines "
        "modulaires du polynôme bivarié f(x, y) = x(A + y) + 1 ≡ 0 (mod e) (où A = N + 1 et "
        "y = −(p + q)), puis en appliquant la méthode de Coppersmith couplée à la réduction de "
        "réseaux euclidiens (algorithme LLL), ils ont étendu la région vulnérable jusqu'à :",
    )
    _eq(doc, "d < N^(1 − √2/2) ≈ N^(0,292)     (contre N^(0,25) pour Wiener).")
    _para(
        doc,
        "Conformément aux consignes du sujet, nous n'implémentons pas Boneh–Durfee dans ce projet. "
        "Son existence a néanmoins une conséquence majeure pour la défense : choisir un exposant privé "
        "d juste au-dessus de N^(1/4) est insuffisant en pratique.",
    )

    _h2(doc, "5.3 Contre-mesures recommandées")
    _bullet(
        doc,
        "1. Imposer un exposant privé d grand (pratique standard e = 65537) : ",
        "en fixant un petit exposant public e = 65537 = 2^16 + 1, l'inverse modulaire "
        "d = e^(-1) mod φ(N) est presque toujours de l'ordre de N (log2(d) ≈ log2(N)). "
        "Les normes NIST SP 800-56B recommandent d'ailleurs explicitement de rejeter toute clé "
        "vérifiant d ≤ 2^(n/2) (soit d ≤ N^(0,5)), ce qui place le système très loin des bornes "
        "de Wiener (N^0,25) et de Boneh–Durfee (N^0,292).",
    )
    _bullet(
        doc,
        "2. Accélérer le déchiffrement via RSA-CRT avec précaution : ",
        "pour gagner en performance sans sacrifier la taille de d, les implémentations réelles "
        "utilisent le théorème des restes chinois (CRT) en calculant séparément m_p = c^(d_p) mod p "
        "et m_q = c^(d_q) mod q, où d_p = d mod (p−1) et d_q = d mod (q−1), ce qui accélère le "
        "déchiffrement d'un facteur ~4. Deux précautions s'imposent toutefois : ne pas choisir "
        "artificiellement d_p et d_q trop petits (exposés à des attaques par réseaux de type "
        "May / Jochemsz–May), et protéger le calcul CRT contre les attaques par injection de "
        "fautes (attaque de Bellcore, qui factorise N à partir d'une seule signature erronée).",
    )

    _h2(doc, "5.4 Cadre éthique")
    _para(
        doc,
        "Conformément aux principes d'éthique du cours, l'ensemble des expériences de ce projet ont "
        "été menées exclusivement sur des clés générées localement par notre propre banc d'essai "
        "(systèmes « Games »). Aucune clé externe ni aucun service réel n'a été ciblé.",
    )

    # =========================================================================
    # SECTION 6
    # =========================================================================
    _h1(doc, "6. Conclusion")
    _para(
        doc,
        "Ce projet met en lumière un principe fondamental de la cryptographie appliquée : une "
        "optimisation mathématiquement anodine en apparence — réduire la taille de l'exposant privé "
        "d en RSA — suffit à effondrer totalement la sécurité du système. Grâce au développement en "
        "fraction continue de e/N et au théorème de Legendre, l'attaque de Wiener factorise en moins "
        "de 2 ms des modules RSA vulnérables de 2048 bits à partir de la seule clé publique.",
    )
    _para(
        doc,
        "Notre campagne expérimentale de 820 clés (100 essais par point de mesure) confirme à la fois "
        "le taux de succès de 100 % sous la borne théorique N^(1/4)/3, la décroissance progressive "
        "dans la zone de transition (98 % → 73 % → 20 % → 6 %) accompagnée d'une multiplication par "
        "3 à 4 du nombre de réduites parcourues, et l'immunité complète des clés RSA standard "
        "(e = 65537). La contre-mesure est claire : conserver un exposant privé d grand et recourir "
        "à RSA-CRT correctement paramétré et protégé contre les fautes.",
    )

    _h1(doc, "Références bibliographiques")
    refs = [
        "[1] M. J. Wiener, « Cryptanalysis of Short RSA Secret Exponents », IEEE Transactions on Information Theory, vol. 36, n° 3, pp. 553–558, mai 1990.",
        "[2] D. Boneh, « Twenty Years of Attacks on the RSA Cryptosystem », Notices of the American Mathematical Society, vol. 46, n° 2, pp. 203–213, février 1999.",
        "[3] D. Boneh et G. Durfee, « Cryptanalysis of RSA with Private Key d Less Than N^0.292 », IEEE Transactions on Information Theory, vol. 46, n° 4, pp. 1339–1349, juillet 2000.",
        "[4] A. J. Menezes, P. C. van Oorschot et S. A. Vanstone, Handbook of Applied Cryptography, CRC Press, 1996.",
        "[5] NIST Special Publication 800-56B Rev. 2, Recommendation for Pair-Wise Key-Establishment Using Integer Factorization Cryptography, mars 2019.",
    ]
    for ref in refs:
        _para(doc, ref, space_after=4)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    p = build()
    print(f"[ok] wrote {p}")
