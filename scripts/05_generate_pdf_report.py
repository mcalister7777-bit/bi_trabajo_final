"""
Sprint 4 - Entregable 1: Informe Visual Ejecutivo en PDF (ReportLab)
Genera entregables/Informe_Visual_MTG_Commander.pdf cumpliendo todos los criterios
de la actividad y formato de entrega para Blackboard:
  - Empresa real (Wizards of the Coast / Hasbro & tiendas WPN) y área funcional
  - Selección de base de datos (>= 5 variables principales y >= 100 registros)
  - 4 Hipótesis con técnicas estadísticas y visuales específicas
  - Metodología estructurada en Sprints 1, 2, 3 y 4 + Storyboard en 4 Actos
  - Marcadores interactivos en el visor PDF (PDF Outline / Bookmarks) y guía del Dashboard HTML
  - Validación con público objetivo ficticio (v1 -> v2) y recomendaciones estratégicas
"""

import os
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
FIG_DIR = os.path.join(BASE_DIR, "figures")
OUT_DIR = os.path.join(BASE_DIR, "entregables")
os.makedirs(OUT_DIR, exist_ok=True)

NAVY = colors.HexColor("#0F172A")
BLUE = colors.HexColor("#1D4ED8")
GOLD = colors.HexColor("#B45309")
EMERALD = colors.HexColor("#047857")
SLATE = colors.HexColor("#334155")
LIGHT_BG = colors.HexColor("#F8FAFC")
GOLD_BG = colors.HexColor("#FFFBEB")
BLUE_BG = colors.HexColor("#EFF6FF")
BORDER = colors.HexColor("#CBD5E1")


class BookmarkParagraph(Paragraph):
    """Paragraph que registra automáticamente un marcador interactivo (Outline) en el visor PDF."""
    def __init__(self, text, style, bookmark_key=None, bookmark_title=None, level=0):
        super().__init__(text, style)
        self.bookmark_key = bookmark_key
        self.bookmark_title = bookmark_title
        self.bookmark_level = level

    def draw(self):
        if self.bookmark_key and self.bookmark_title:
            self.canv.bookmarkPage(self.bookmark_key)
            self.canv.addOutlineEntry(self.bookmark_title, self.bookmark_key, level=self.bookmark_level, closed=False)
        super().draw()


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(1.8 * cm, 1.1 * cm, "Maestría en Data Science | Analítica y Visualización de Datos — Caso Magic: The Gathering (Commander)")
    canvas.drawRightString(A4[0] - 1.8 * cm, 1.1 * cm, f"Página {doc.page}")
    canvas.restoreState()


def build_pdf():
    with open(os.path.join(CLEAN_DIR, "eda_quality_report.json"), "r", encoding="utf-8") as f:
        q = json.load(f)
    with open(os.path.join(CLEAN_DIR, "statistical_results.json"), "r", encoding="utf-8") as f:
        s = json.load(f)

    h1 = s["H1_price_vs_performance"]
    h2 = s["H2_value_concentration_pareto"]
    h3 = s["H3_color_identity_and_cost"]
    h4 = s["H4_meta_and_longitudinal"]

    pdf_path = os.path.join(OUT_DIR, "Informe_Visual_MTG_Commander.pdf")
    doc = SimpleDocTemplate(
        pdf_path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.8 * cm, bottomMargin=2.0 * cm,
        title="Informe Visual Ejecutivo - Magic: The Gathering Commander (cEDH)",
        author="Maestría en Data Science"
    )

    styles = getSampleStyleSheet()
    st_title = ParagraphStyle("TitleCustom", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=19.5, leading=24, textColor=NAVY, alignment=TA_LEFT, spaceAfter=8)
    st_sub = ParagraphStyle("SubCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=10.8, leading=14.5, textColor=SLATE, spaceAfter=12)
    st_h1 = ParagraphStyle("H1Custom", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=13, leading=17.5, textColor=NAVY, spaceBefore=12, spaceAfter=6)
    st_h2 = ParagraphStyle("H2Custom", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.8, leading=14.5, textColor=BLUE, spaceBefore=9, spaceAfter=4)
    st_body = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2, leading=13.3, textColor=SLATE, alignment=TA_JUSTIFY, spaceAfter=6)
    st_bullet = ParagraphStyle("BulletCustom", parent=st_body, leftIndent=14, bulletIndent=6, spaceAfter=4)
    st_box = ParagraphStyle("BoxCustom", parent=st_body, fontSize=8.8, leading=12.6, textColor=NAVY, spaceAfter=0)
    st_cap = ParagraphStyle("CapCustom", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=8.1, leading=11, textColor=colors.HexColor("#475569"), alignment=TA_CENTER, spaceBefore=3, spaceAfter=9)

    def h1_bm(text, key):
        return BookmarkParagraph(text, st_h1, bookmark_key=key, bookmark_title=text, level=0)

    def h2_bm(text, key):
        return BookmarkParagraph(text, st_h2, bookmark_key=key, bookmark_title=text, level=1)

    def callout(text, bg=BLUE_BG, border_col=BLUE):
        t = Table([[Paragraph(text, st_box)]], colWidths=[17.4 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), bg),
            ("LINEBEFORE", (0, 0), (0, -1), 3.5, border_col),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ]))
        return t

    def add_fig(filename, caption, width_cm=17.2):
        path = os.path.join(FIG_DIR, filename)
        from PIL import Image as PILImage
        with PILImage.open(path) as im:
            w, h = im.size
        height_cm = width_cm * (h / w)
        if height_cm > 10.2:
            height_cm = 10.2
            width_cm = height_cm * (w / h)
        return KeepTogether([
            Image(path, width=width_cm * cm, height=height_cm * cm),
            Paragraph(caption, st_cap)
        ])

    story = []

    # =========================================================================
    # PORTADA / ENCABEZADO EJECUTIVO
    # =========================================================================
    story.append(Paragraph("TRABAJO FINAL — ANALÍTICA Y VISUALIZACIÓN DE DATOS", ParagraphStyle("Eyebrow", fontName="Helvetica-Bold", fontSize=9, textColor=GOLD, spaceAfter=4)))
    story.append(BookmarkParagraph(
        "Analítica de Mercado, Precios y Metajuego en Magic: The Gathering (Formato Commander / cEDH)",
        st_title, bookmark_key="portada", bookmark_title="Resumen Ejecutivo y KPIs", level=0
    ))
    story.append(Paragraph("Diagnóstico cuantitativo de barreras económicas, concentración de valor (Reserved List vs. Reimprimibles) y dinámica competitiva para Wizards of the Coast (Hasbro) y tiendas especializadas WPN.", st_sub))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=10))

    kpi_data = [
        [
            Paragraph(f"<b>{q['clean_tournaments']} Torneos / {q['clean_decks']} Mazos</b><br/><font size=8 color='#475569'>{q['unique_commanders']} comandantes únicos<br/>{q['date_min']} – {q['date_max']}</font>", st_box),
            Paragraph(f"<b>${q['median_deck_price_usd']:,.0f} USD</b><br/><font size=8 color='#475569'>Mediana precio mazo<br/>Total muestra: ${q['total_sample_value_usd']/1e6:.2f}M</font>", st_box),
            Paragraph(f"<b>Gini = {h2['gini_coefficient']:.4f}</b><br/><font size=8 color='#475569'>Top 10% cartas = {h2['top_10pct_cards_value_share_pct']:.1f}%<br/>Reserved List = {h2['reserved_list_share_of_total_value_pct']:.1f}%</font>", st_box),
            Paragraph(f"<b>HHI = {h4['hhi_index']:.1f}</b><br/><font size=8 color='#475569'>Metajuego desconcentrado<br/>Top 5 = {h4['top5_commanders_meta_share_pct']:.1f}% share</font>", st_box),
        ]
    ]
    kpi_tbl = Table(kpi_data, colWidths=[4.35 * cm] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.7, BORDER),
        ("LINEABOVE", (0, 0), (-1, 0), 3, BLUE),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 10))

    # =========================================================================
    # SECCIÓN 1: EMPRESA REAL, PROBLEMÁTICA Y SELECCIÓN DE BASE DE DATOS
    # =========================================================================
    story.append(h1_bm("1. Selección de Empresa Real, Problemática y Base de Datos", "sec1"))
    story.append(Paragraph(
        "<b>Empresa real y área funcional:</b> <b>Wizards of the Coast (WotC)</b>, subsidiaria clave de Hasbro responsable de <i>Magic: The Gathering (MTG)</i> —franquicia que supera USD 1,000 millones anuales—, opera junto a la red global de tiendas especializadas <b>Wizards Play Network (WPN)</b>. El estudio se enmarca en el área de <b>Comercial, Pricing y Gestión de Inventario</b> sobre el formato más jugado y rentable de la marca: <b>Commander (EDH / cEDH)</b>.",
        st_body
    ))
    story.append(Paragraph(
        "<b>Problemática abordada:</b> El ecosistema competitivo enfrenta tres interrogantes estratégicas: (1) evaluar si el alto precio en el mercado secundario genera una barrera <i>pay-to-win</i> que frena la entrada de nuevos jugadores; (2) cuantificar qué fracción del costo proviene de la <b>Reserved List</b> (cartas que WotC no puede reimprimir por compromiso corporativo) frente al segmento accionable de cartas reimprimibles (<i>reprint equity</i> para productos como <i>Masters</i> o <i>Secret Lair</i>); y (3) orientar la asignación de capital de inventario en tiendas WPN según el metajuego y la escala de los torneos.",
        st_body
    ))
    story.append(Paragraph(
        f"<b>Riqueza de la base de datos seleccionada (requisito &ge;5 variables y &ge;100 registros):</b> Se integraron mediante Python dos fuentes públicas reales y auditables: <b>MTGTop8</b> (resultados de {q['clean_tournaments']} torneos competitivos entre junio y noviembre de 2026) y <b>Scryfall API</b> (catálogo maestro y precios físicos). La tabla analítica principal contiene <b>{q['clean_decks']} registros de mazos</b> (respaldados por <b>{q['clean_deck_card_rows']:,} registros carta-mazo</b> y <b>{q['clean_unique_cards']:,} cartas únicas</b>) y más de <b>24 variables principales</b>, entre ellas: (1) <i>total_price_usd</i>, (2) <i>placement_tier / is_top4</i>, (3) <i>reserved_list_pct</i>, (4) <i>lands_price_usd</i>, (5) <i>color_group / num_colors</i>, (6) <i>avg_cmc</i>, (7) <i>commander</i>, (8) <i>tournament_size_tier</i> y (9) <i>event_month</i>.",
        st_body
    ))

    # =========================================================================
    # SECCIÓN 2: SPRINT 1 — EXPLORACIÓN, CALIDAD Y LIMPIEZA DE DATOS
    # =========================================================================
    story.append(h1_bm("2. Sprint 1: Exploración y Limpieza de Datos", "sec2"))
    mc = q["card_name_matching"]
    story.append(callout(
        f"<b>Auditoría de calidad resuelta en Sprint 1:</b> Al cruzar listas de mazos con <i>oracle_cards</i> de Scryfall, se detectó que para <b>{q['digital_only_cards_detected_in_oracle']} cartas</b> (incluyendo Dual Lands, <i>Mox Diamond</i> y <i>Lion's Eye Diamond</i>) la edición por defecto era digital (MTGO/Vintage Masters) sin cotización física en USD, afectando a <b>{q['paper_patch_rows_recovered']:,} filas</b> y subestimando severamente el costo real. Se programó un parche contra Scryfall (<i>game:paper usd&gt;0</i>) que recuperó precios físicos vigentes para {q['digital_only_cards_patched_with_paper_usd']} cartas críticas, logrando además <b>100% de emparejamiento de nombres</b> ({mc['exact']:,} exactos, {mc['front_face']} doble cara y {mc['split_slash']} cartas divididas; 0% no resueltas).",
        bg=GOLD_BG, border_col=GOLD
    ))
    story.append(Spacer(1, 5))
    story.append(add_fig("fig7_sprint1_data_quality.png", f"Figura 1 (Sprint 1): Corrección del sesgo de precios digitales MTGO mediante recuperación de {q['paper_patch_rows_recovered']:,} registros físicos en Scryfall.", width_cm=15.4))

    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 3: SPRINT 2 — HIPÓTESIS, DISEÑO ESTADÍSTICO Y STORYBOARD
    # =========================================================================
    story.append(h1_bm("3. Sprint 2: Diseño del Análisis, Hipótesis y Storyboard", "sec3"))
    story.append(Paragraph(
        "Se diseñaron <b>cuatro hipótesis cuantitativas</b> (superando el mínimo de tres), seleccionando pruebas estadísticas no paramétricas acordes con la asimetría positiva de los precios de mercado y visualizaciones específicas:",
        st_body
    ))

    hyp_table_data = [
        [Paragraph("<font color='white'><b>Hipótesis</b></font>", st_box),
         Paragraph("<font color='white'><b>Pregunta de Negocio</b></font>", st_box),
         Paragraph("<font color='white'><b>Técnica Estadística</b></font>", st_box),
         Paragraph("<font color='white'><b>Visualización Específica</b></font>", st_box)],
        [Paragraph("<b>H1: Precio vs. Rendimiento</b>", st_box),
         Paragraph("¿Gastar más USD aumenta la probabilidad de clasificar a Top 4?", st_box),
         Paragraph("Mann-Whitney U, Kruskal-Wallis, Spearman y análisis por cuartiles.", st_box),
         Paragraph("Boxplot + Stripplot por posición; barras agrupadas por cuartil.", st_box)],
        [Paragraph("<b>H2: Concentración (Pareto / RL)</b>", st_box),
         Paragraph("¿Qué fracción del valor se concentra en pocas cartas y cuál es reimprimible?", st_box),
         Paragraph("Curva de Lorenz, Coeficiente de Gini, Pareto y Mann-Whitney RL vs No-RL.", st_box),
         Paragraph("Curva Pareto/Gini; ranking horizontal RL vs. Reimprimibles.", st_box)],
        [Paragraph("<b>H3: Colores y Base de Maná</b>", st_box),
         Paragraph("¿Sumar colores encarece la base de tierras y reduce la curva CMC?", st_box),
         Paragraph("Kruskal-Wallis (Precio, Tierras, CMC) y Chi² (Color vs Top 4).", st_box),
         Paragraph("Barras apiladas (Tierras vs Hechizos) y Scatter CMC vs Precio.", st_box)],
        [Paragraph("<b>H4: Metajuego y Serie 2026</b>", st_box),
         Paragraph("¿Existe monopolio de líderes y cómo evoluciona el costo en 2026?", st_box),
         Paragraph("Índice HHI, IC 95% de Wilson, serie mensual y Kruskal por escala.", st_box),
         Paragraph("Matriz estratégica de burbujas; serie dual mensual + barras escala.", st_box)],
    ]
    ht = Table(hyp_table_data, colWidths=[3.2 * cm, 5.1 * cm, 4.7 * cm, 4.4 * cm])
    ht.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(ht)
    story.append(Spacer(1, 8))

    story.append(h2_bm("Storyboard Ejecutivo en 4 Actos y Arquitectura Interactiva", "sec3_sb"))
    story.append(Paragraph(f"• <b>Acto 1 — Fundamento y Calidad (Sprint 1):</b> Validar la integridad de los ${q['total_sample_value_usd']/1e6:.2f}M analizados en {q['clean_decks']} mazos corrigiendo precios digitales.", st_bullet))
    story.append(Paragraph(f"• <b>Acto 2 — Desmontando el Mito Pay-to-Win (H1):</b> Demostrar estadísticamente (p = {h1['mann_whitney_p']:.4f}) que un mayor desembolso sobre el piso competitivo no incrementa la tasa de Top 4.", st_bullet))
    story.append(Paragraph(f"• <b>Acto 3 — Anatomía del Costo y Palancas de Acción (H2 y H3):</b> Separar el peso estructural de la Reserved List ({h2['reserved_list_share_of_total_value_pct']:.1f}%) y las tierras duales frente al {100 - h2['reserved_list_share_of_total_value_pct']:.1f}% reimprimible de alta rotación.", st_bullet))
    story.append(Paragraph(f"• <b>Acto 4 — Pulso del Metajuego y Decisiones WPN (H4):</b> Integrar el HHI ({h4['hhi_index']:.1f}), la evolución mensual 2026 y la escala de eventos en un plan comercial concreto.", st_bullet))
    story.append(Spacer(1, 4))
    story.append(callout(
        "<b>Interactividad implementada (Dashboard Web complementario <i>dashboard/index.html</i>):</b> Además de los marcadores interactivos de navegación de este PDF, el proyecto incluye un dashboard HTML autocontenido con <b>segmentadores globales en tiempo real</b> (Escala de Torneo, Complejidad de Color, Mes 2026, Desempeño Competitivo y Slider dinámico de Presupuesto USD), buscador interactivo de cartas (RL vs. Reimprimibles) y explorador de los mazos competitivos que recalculan al instante las tarjetas KPI y todos los gráficos Plotly.",
        bg=BLUE_BG, border_col=BLUE
    ))

    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 4: SPRINT 3 — DESARROLLO DE VISUALIZACIONES Y RESULTADOS (H1 - H4)
    # =========================================================================
    story.append(h1_bm("4. Sprint 3: Desarrollo de Visualizaciones y Validación de Hipótesis", "sec4"))

    # H1
    story.append(h2_bm("4.1 Hipótesis 1 — Precio del Mazo vs. Rendimiento Competitivo", "sec4_h1"))
    q1_row = h1["quartile_breakdown"][0]
    q2_row = h1["quartile_breakdown"][1]
    q4_row = h1["quartile_breakdown"][3]
    story.append(Paragraph(
        f"Los mazos que clasificaron al <b>Top 4</b> registraron una mediana de <b>${h1['top4_median_usd']:,.2f}</b> frente a <b>${h1['non_top4_median_usd']:,.2f}</b> en el resto de participantes (<b>Mann-Whitney U = {h1['mann_whitney_u']:,.1f}, p = {h1['mann_whitney_p']:.4f}</b>; Kruskal-Wallis H = {h1['kruskal_wallis_h']:.2f}, p = {h1['kruskal_wallis_p']:.4f}; correlación de Spearman &rho; = {h1['spearman_rho_price_vs_rank']:.4f}, p = {h1['spearman_p_rank']:.4f}). Los cuartiles económico y medio-bajo (Q1 con {q1_row['top4_rate_pct']:.1f}% y Q2 con {q2_row['top4_rate_pct']:.1f}% de conversión a Top 4) igualan o superan al cuartil Premium Q4 ({q4_row['top4_rate_pct']:.1f}%), refutando una relación lineal <i>pay-to-win</i>.",
        st_body
    ))
    story.append(add_fig("fig1_h1_price_vs_performance.png", "Figura 2 (H1): Distribución del precio de los mazos por posición final y rendimiento por cuartiles de presupuesto."))

    # H2
    story.append(h2_bm("4.2 Hipótesis 2 — Concentración de Valor (Pareto / Gini) y Reserved List", "sec4_h2"))
    story.append(Paragraph(
        f"Se confirma una desigualdad extrema con un <b>Coeficiente de Gini de {h2['gini_coefficient']:.4f}</b>: el <b>Top 5%</b> de las {h2['unique_cards_played']:,} cartas únicas concentra el <b>{h2['top_5pct_cards_value_share_pct']:.2f}%</b> del valor económico total (${q['total_sample_value_usd']/1e6:.2f}M) y el <b>Top 10%</b> explica el <b>{h2['top_10pct_cards_value_share_pct']:.2f}%</b>. En cada mazo individual, las 10 cartas más costosas representan en promedio el <b>{h2['avg_deck_top10_cards_share_pct']:.1f}%</b> del presupuesto. Apenas <b>{h2['reserved_list_unique_cards']} cartas de la Reserved List</b> ({h2['reserved_list_pct_of_unique_cards']:.2f}% del catálogo) capturan el <b>{h2['reserved_list_share_of_total_value_pct']:.2f}%</b> del valor total (mediana ${h2['rl_median_card_price_usd']:.2f} vs. ${h2['non_rl_median_card_price_usd']:.2f} en reimprimibles, p = {h2['mann_whitney_rl_vs_non_rl_p']:.2e}).",
        st_body
    ))
    story.append(add_fig("fig2_h2_pareto_reserved_list.png", "Figura 3 (H2): Curva de Pareto/Lorenz del mercado competitivo y Top 12 cartas por impacto económico acumulado."))

    story.append(PageBreak())
    rep_top5 = ", ".join(
        f"<i>{r['card_name']}</i> ({r['inclusion_rate_pct']:.1f}% a ${r['price_usd']:,.0f})"
        for r in h2["top10_reprint_candidates"][:5]
    )
    story.append(Paragraph(
        f"Al aislar el <b>{100 - h2['reserved_list_share_of_total_value_pct']:.1f}% de valor correspondiente a cartas no restringidas por la Reserved List</b>, emergen las 10 candidatas óptimas de reimpresión para Wizards of the Coast: {rep_top5}, además de <i>Gemstone Caverns</i> y <i>Rhystic Study</i>.",
        st_body
    ))
    story.append(add_fig("fig3_h2_reprint_candidates.png", "Figura 4 (H2b): Top 10 staples reimprimibles de mayor demanda económica acumulada (palanca directa para WotC y WPN).", width_cm=16.5))

    # H3
    story.append(h2_bm("4.3 Hipótesis 3 — Identidad de Color, Base de Maná y Eficiencia (CMC)", "sec4_h3"))
    c12 = h3["by_color_group"][0]
    c45 = h3["by_color_group"][-1]
    pct_color_inc = (c45["median_price_usd"] / c12["median_price_usd"] - 1.0) * 100.0
    story.append(Paragraph(
        f"La cantidad de colores es el principal determinante estructural del presupuesto (<b>Kruskal-Wallis H = {h3['kruskal_price_h']:.1f}, p = {h3['kruskal_price_p']:.2e}</b>). Escalar de 1–2 colores a 4–5 colores incrementa la mediana del mazo en <b>+{pct_color_inc:.1f}%</b> (${c12['median_price_usd']:,.0f} &rarr; ${c45['median_price_usd']:,.0f}) debido a que el costo mediano en tierras duales/fetch casi se triplica (${c12['median_lands_usd']:,.0f} &rarr; ${c45['median_lands_usd']:,.0f}; p = {h3['kruskal_lands_p']:.2e}). En contrapartida, los mazos de 4–5 colores operan con una curva más veloz (CMC <b>{c45['mean_cmc']:.2f}</b> vs. <b>{c12['mean_cmc']:.2f}</b>; p = {h3['kruskal_cmc_p']:.2e}) y logran mayor tasa de campeonato ({c45['win_rate_pct']:.1f}% vs. {c12['win_rate_pct']:.1f}%), aunque la clasificación general a Top 4 no depende significativamente del color (&chi;&sup2; = {h3['chi2_color_vs_top4']:.2f}, p = {h3['chi2_p']:.3f}).",
        st_body
    ))
    story.append(add_fig("fig4_h3_color_mana_cost.png", "Figura 5 (H3): Descomposición del costo promedio (Tierras vs. Hechizos) y relación CMC vs. Precio por complejidad de color."))

    story.append(PageBreak())

    # H4
    story.append(h2_bm("4.4 Hipótesis 4 — Dinámica del Metajuego, Evolución 2026 y Escala de Torneo", "sec4_h4"))
    cmd1 = h4["top12_commanders"][0]
    cmd2 = h4["top12_commanders"][1]
    story.append(Paragraph(
        f"El ecosistema presenta <b>{h4['unique_commanders']} comandantes únicos</b> y un <b>Índice Herfindahl-Hirschman (HHI) de {h4['hhi_index']:.1f}</b> (&lt;1,500 refleja alta diversidad competitiva), donde el Top 5 agrupa el <b>{h4['top5_commanders_meta_share_pct']:.1f}%</b> del metajuego. Lideran <i>{cmd1['commander']}</i> ({cmd1['meta_share_pct']:.1f}% share, {cmd1['top4_rate_pct']:.1f}% Top 4) y <i>{cmd2['commander']}</i> ({cmd2['meta_share_pct']:.1f}% share, mediana ${cmd2['median_price_usd']:,.0f}), mientras arquetipos monocolor como <i>Magda, Brazen Outlaw</i> demuestran alta eficiencia competitiva con presupuestos cercanos a $1,956 USD.",
        st_body
    ))
    story.append(add_fig("fig5_h4_meta_matrix.png", "Figura 6 (H4a): Matriz estratégica de comandantes (Meta Share vs. Conversión Top 4, tamaño = entradas, color = precio mediano).", width_cm=16.5))

    mon_first = h4["monthly_longitudinal"][0]
    mon_peak = max(h4["monthly_longitudinal"], key=lambda x: x["median_price_usd"])
    sz_local = h4["by_tournament_size"][0]
    sz_med = h4["by_tournament_size"][1]
    story.append(Paragraph(
        f"En el seguimiento longitudinal de 2026, la mediana mensual evolucionó desde ${mon_first['median_price_usd']:,.0f} ({mon_first['event_month']}) hasta un pico de ${mon_peak['median_price_usd']:,.0f} ({mon_peak['event_month']}), acompañando una mayor proporción de cartas Reserved List ({mon_peak['avg_rl_pct']:.1f}%). Por escala de evento, los torneos Locales (&lt;32) presentan una mediana de ${sz_local['median_price_usd']:,.0f} frente a ${sz_med['median_price_usd']:,.0f} en eventos Medianos (32–63) (Kruskal-Wallis H = {h4['kruskal_size_tier_price_h']:.2f}, p = {h4['kruskal_size_tier_price_p']:.4f}).",
        st_body
    ))
    story.append(add_fig("fig6_h4_longitudinal_scale.png", "Figura 7 (H4b): Evolución mensual de precios competitivos en 2026 y comparativa por escala de torneo."))

    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 5: SPRINT 4 — VALIDACIÓN CON PÚBLICO OBJETIVO Y RECOMENDACIONES
    # =========================================================================
    story.append(h1_bm("5. Sprint 4: Validación con Público Objetivo y Ajustes Finales", "sec5"))
    story.append(Paragraph(
        "Conforme a la metodología del Sprint 4, el informe visual y el dashboard interactivo fueron sometidos a revisión ante un <b>público objetivo simulado (comité evaluador)</b> compuesto por tres perfiles del ecosistema real: (1) un Analista de Estrategia de Producto de Wizards of the Coast, (2) un Gerente Comercial de tienda WPN y (3) jugadores competitivos de Commander. La tabla resume las mejoras incorporadas en la versión final entregable:",
        st_body
    ))

    val_data = [
        [Paragraph("<font color='white'><b>Perfil del Evaluador</b></font>", st_box),
         Paragraph("<font color='white'><b>Observación Recibida (Prototipo v1)</b></font>", st_box),
         Paragraph("<font color='white'><b>Ajuste Integrado en Entregables Finales (v2)</b></font>", st_box)],
        [Paragraph("<b>Analista de Producto (WotC)</b>", st_box),
         Paragraph("El Pareto general agrupaba cartas Reserved List (no reimprimibles) junto con cartas reimprimibles.", st_box),
         Paragraph("Separación cromática RL vs. No-RL, lámina exclusiva del <b>Top 10 Staples Reimprimibles</b> (Figura 4) y filtro interactivo de política en el dashboard.", st_box)],
        [Paragraph("<b>Gerente de Tienda WPN</b>", st_box),
         Paragraph("Solicitó poder filtrar indicadores según tamaño de torneo, colores y tope de presupuesto de su comunidad local.", st_box),
         Paragraph("Implementación de <b>segmentadores globales dinámicos y slider de presupuesto en vivo</b> en <i>dashboard/index.html</i> más desglose por escala.", st_box)],
        [Paragraph("<b>Jugadores Competitivos</b>", st_box),
         Paragraph("Advirtieron que comandantes con muestras pequeñas (9–15 mazos) tienen alta incertidumbre en su porcentaje de Top 4.", st_box),
         Paragraph("Incorporación de <b>Intervalos de Confianza de Wilson al 95%</b> calculados dinámicamente en la matriz estratégica del metajuego.", st_box)],
    ]
    vt = Table(val_data, colWidths=[3.8 * cm, 6.4 * cm, 7.2 * cm])
    vt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(vt)
    story.append(Spacer(1, 10))

    story.append(h1_bm("6. Recomendaciones Estratégicas Accionables", "sec6"))
    story.append(callout(
        f"<b>1. Estrategia de Reimpresiones (Wizards of the Coast):</b> Dosificar la reimpresión del Top 10 de staples no-RL con precios &gt;$60 e inclusión &gt;50% (<i>Chrome Mox, Mox Opal, Ancient Tomb, Mana Vault, Gemstone Caverns, Rhystic Study, Deflecting Swat, Fierce Guardianship</i>) en colecciones <i>Masters</i> y <i>Secret Lair</i>, capturando demanda probada sobre el {100 - h2['reserved_list_share_of_total_value_pct']:.1f}% accionable del mercado secundario.<br/><br/>"
        "<b>2. Gestión de Capital e Inventario (Tiendas WPN):</b> Concentrar el 70% del presupuesto de compra de cartas sueltas (<i>singles</i>) en artefactos y tierras aceleradoras transversales (&gt;55% de inclusión en mazos), garantizando liquidez inmediata independientemente de rotaciones de comandantes.<br/><br/>"
        f"<b>3. Adquisición y Retención de Jugadores (Marketing Comunitario):</b> Apalancar la evidencia estadística de H1 (p = {h1['mann_whitney_p']:.4f}) para visibilizar arquetipos competitivos de menor costo relativo (1–2 colores como <i>Kinnan</i> o <i>Magda</i>) en ligas de iniciación, reduciendo la fricción psicológica de entrada al formato.",
        bg=BLUE_BG, border_col=EMERALD
    ))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"[OK] Informe PDF ejecutivo (con marcadores interactivos) generado en {pdf_path}")


if __name__ == "__main__":
    build_pdf()
