"""
Sprint 4 - Entregable 2: Presentación Ejecutiva PowerPoint (10 minutos)
Genera entregables/Presentacion_MTG_Commander.pptx (11 diapositivas panorámicas 16:9,
100% sincronizadas con los datos limpios vigentes y con guion cronometrado minuto a minuto
en las Notas del Orador para la defensa oral de 10 minutos ante el comité).
"""

import os
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
FIG_DIR = os.path.join(BASE_DIR, "figures")
OUT_DIR = os.path.join(BASE_DIR, "entregables")
os.makedirs(OUT_DIR, exist_ok=True)

NAVY = RGBColor(15, 23, 42)
SLATE = RGBColor(51, 65, 85)
MUTED = RGBColor(100, 116, 139)
BLUE = RGBColor(37, 99, 235)
GOLD = RGBColor(217, 119, 6)
EMERALD = RGBColor(5, 150, 105)
WHITE = RGBColor(255, 255, 255)
LIGHT_BG = RGBColor(248, 250, 252)


def add_header(slide, title, subtitle=""):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    acc = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.05), Inches(13.333), Inches(0.06))
    acc.fill.solid()
    acc.fill.fore_color.rgb = GOLD
    acc.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Segoe UI"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = "Segoe UI"
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = RGBColor(203, 213, 225)


def add_footer(slide, page_num, total_pages=11):
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.3))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = f"Maestría en Data Science | Analítica y Visualización de Datos — Magic: The Gathering (Commander)   |   {page_num}/{total_pages}"
    p.font.name = "Segoe UI"
    p.font.size = Pt(9)
    p.font.color.rgb = MUTED
    p.alignment = PP_ALIGN.RIGHT


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_kpi_box(slide, left, top, width, height, label, val, sub, accent_rgb):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = LIGHT_BG
    card.line.color.rgb = RGBColor(203, 213, 225)
    card.line.width = Pt(1)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Inches(0.08))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent_rgb
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.15), width - Inches(0.3), height - Inches(0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = label.upper()
    p0.font.size = Pt(9.5)
    p0.font.bold = True
    p0.font.color.rgb = MUTED

    p1 = tf.add_paragraph()
    p1.text = val
    p1.font.size = Pt(21)
    p1.font.bold = True
    p1.font.color.rgb = NAVY

    p2 = tf.add_paragraph()
    p2.text = sub
    p2.font.size = Pt(9.5)
    p2.font.color.rgb = SLATE


def build_pptx():
    with open(os.path.join(CLEAN_DIR, "eda_quality_report.json"), "r", encoding="utf-8") as f:
        q = json.load(f)
    with open(os.path.join(CLEAN_DIR, "statistical_results.json"), "r", encoding="utf-8") as f:
        s = json.load(f)

    h1 = s["H1_price_vs_performance"]
    h2 = s["H2_value_concentration_pareto"]
    h3 = s["H3_color_identity_and_cost"]
    h4 = s["H4_meta_and_longitudinal"]
    mc = q["card_name_matching"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: PORTADA
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    bg = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    acc = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(1.4), Inches(0.1))
    acc.fill.solid()
    acc.fill.fore_color.rgb = GOLD
    acc.line.fill.background()

    tb = sl.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.6), Inches(3.9))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "ANALÍTICA DE MERCADO, PRECIOS Y METAJUEGO\nEN MAGIC: THE GATHERING (COMMANDER / cEDH)"
    p.font.name = "Segoe UI"
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(18)
    p2.text = "Defensa ante Comité Ejecutivo — Wizards of the Coast (Hasbro) & Red de Tiendas WPN"
    p2.font.size = Pt(16)
    p2.font.color.rgb = RGBColor(251, 191, 36)

    p3 = tf.add_paragraph()
    p3.space_before = Pt(26)
    p3.text = (
        f"Trabajo Final: Analítica y Visualización de Datos | Maestría en Data Science\n"
        f"Fuentes reales: MTGTop8 + Scryfall API ({q['clean_tournaments']} torneos, {q['clean_decks']} mazos, "
        f"{q['clean_deck_card_rows']:,} cartas | Jun–Nov 2026)"
    )
    p3.font.size = Pt(12.5)
    p3.font.color.rgb = RGBColor(203, 213, 225)
    add_notes(sl, "[Minuto 0:00 - 0:45] Bienvenida al comité evaluador. Presentar la empresa real (Wizards of the Coast / Hasbro y tiendas WPN), el área funcional (Comercial, Pricing e Inventario) y el objetivo ejecutivo de la sesión de 10 minutos.")

    # =========================================================================
    # SLIDE 2: PROBLEMÁTICA Y BASE DE DATOS
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, "1. Problemática Empresarial y Base de Datos Seleccionada", "Área funcional: Comercial, Pricing y Gestión de Inventario (WotC & WPN)")
    add_footer(sl, 2)

    add_kpi_box(sl, Inches(0.55), Inches(1.35), Inches(2.9), Inches(1.35), "Torneos & Mazos", f"{q['clean_tournaments']} / {q['clean_decks']}", f"{q['unique_commanders']} comandantes (Jun–Nov 2026)", BLUE)
    add_kpi_box(sl, Inches(3.65), Inches(1.35), Inches(2.9), Inches(1.35), "Registros Carta-Mazo", f"{q['clean_deck_card_rows']:,}", f"{q['clean_unique_cards']:,} cartas únicas (24+ vars)", EMERALD)
    add_kpi_box(sl, Inches(6.75), Inches(1.35), Inches(2.9), Inches(1.35), "Mediana Mazo (USD)", f"${q['median_deck_price_usd']:,.0f}", f"Media: ${q['avg_deck_price_usd']:,.0f} USD", GOLD)
    add_kpi_box(sl, Inches(9.85), Inches(1.35), Inches(2.9), Inches(1.35), "Valor en Muestra", f"${q['total_sample_value_usd']/1e6:.2f}M", "Precios físicos reales Scryfall", NAVY)

    tb = sl.shapes.add_textbox(Inches(0.55), Inches(2.95), Inches(12.2), Inches(3.9))
    tf = tb.text_frame
    tf.word_wrap = True
    bullets = [
        ("Empresa real y contexto:", "Magic: The Gathering supera USD 1,000M anuales en ingresos para Hasbro. Commander es su formato insignia, pero el segmento competitivo exhibe altos precios en el mercado secundario."),
        ("Tres decisiones de negocio:", "(1) ¿Existe una barrera 'pay-to-win' que frena a nuevos jugadores? (2) ¿Qué staples reimprimibles debe priorizar WotC respetando la Reserved List? (3) ¿Cómo optimizar el capital de inventario en tiendas WPN?"),
        ("Riqueza de la base de datos:", f"Supera ampliamente el umbral mínimo (>100 registros y >5 variables): {q['clean_decks']} mazos competitivos, {q['clean_deck_card_rows']:,} líneas relacionales y 24+ variables (precio USD/EUR, posición, % RL, costo de tierras, CMC, colores, comandante y escala)."),
    ]
    for title_b, body_b in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(12)
        r1 = p.add_run()
        r1.text = "• " + title_b + " "
        r1.font.bold = True
        r1.font.size = Pt(14)
        r1.font.color.rgb = BLUE
        r2 = p.add_run()
        r2.text = body_b
        r2.font.size = Pt(13.3)
        r2.font.color.rgb = SLATE
    add_notes(sl, "[Minuto 0:45 - 1:45] Exponer ante el comité por qué la base de datos combinada (MTGTop8 + Scryfall API) responde directamente a decisiones de pricing, reimpresiones e inventario.")

    # =========================================================================
    # SLIDE 3: SPRINT 1 — CALIDAD DE DATOS
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, "2. Sprint 1: Exploración y Limpieza de Datos", f"Recuperación de {q['paper_patch_rows_recovered']:,} registros afectados por ediciones digitales MTGO sin precio físico")
    add_footer(sl, 3)

    sl.shapes.add_picture(os.path.join(FIG_DIR, "fig7_sprint1_data_quality.png"), Inches(0.55), Inches(1.4), width=Inches(12.2))

    tb = sl.shapes.add_textbox(Inches(0.55), Inches(5.75), Inches(12.2), Inches(1.25))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = (
        f"Auditoría Sprint 1: 100% de emparejamiento ({mc['exact']:,} exactos + {mc['front_face']} doble cara + {mc['split_slash']} split; 0% no resueltos) | "
        f"Se detectaron {q['digital_only_cards_detected_in_oracle']} cartas con impresión digital por defecto (Dual Lands, Mox Diamond, LED) y se imputaron precios físicos reales (game:paper usd>0)."
    )
    p.font.size = Pt(12.2)
    p.font.color.rgb = NAVY
    p.font.bold = True
    add_notes(sl, "[Minuto 1:45 - 2:30] Enfatizar el rigor del Sprint 1: detectar que oracle_cards asignaba ediciones digitales sin precio USD a las cartas más valiosas evitó sesgar todo el estudio.")

    # =========================================================================
    # SLIDE 4: SPRINT 2 — STORYBOARD E HIPÓTESIS
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, "3. Sprint 2: Diseño Analítico, 4 Hipótesis y Storyboard", "Alineación entre preguntas clave, técnicas estadísticas no paramétricas y visualizaciones")
    add_footer(sl, 4)

    acts = [
        ("Acto 1: H1 — ¿Pay-to-Win?", "Mann-Whitney U + Cuartiles\nBoxplot + Barras Agrupadas", "¿Gastar más USD incrementa la probabilidad de Top 4?", BLUE),
        ("Acto 2: H2 — Pareto & RL", "Gini + Curva de Lorenz\nPareto + Top 10 Reimprimibles", "¿Dónde se concentra el valor y qué puede reimprimir WotC?", GOLD),
        ("Acto 3: H3 — Colores y Maná", "Kruskal-Wallis + Chi²\nBarras Apiladas + Scatter CMC", "¿Cuánto encarece sumar colores y cómo impacta el CMC?", EMERALD),
        ("Acto 4: H4 — Meta & Serie 2026", "HHI + IC Wilson 95%\nMatriz + Serie Mensual + Escala", "¿Existe monopolio y cómo evoluciona el costo en 2026?", NAVY),
    ]
    for i, (t, m, q_txt, col) in enumerate(acts):
        left = Inches(0.55 + i * 3.1)
        add_kpi_box(sl, left, Inches(1.55), Inches(2.92), Inches(4.8), f"Paso {i+1}", t, f"\nTécnicas:\n{m}\n\nPregunta clave:\n{q_txt}", col)
    add_notes(sl, "[Minuto 2:30 - 3:30] Presentar el Storyboard de 4 actos construido en el Sprint 2 antes de pasar a las evidencias visuales del Sprint 3.")

    # =========================================================================
    # SLIDE 5: H1 — PRECIO VS RENDIMIENTO
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, "4. H1: Precio vs. Rendimiento — Refutación del Mito 'Pay-to-Win'", f"Top 4 mediana ${h1['top4_median_usd']:,.0f} vs. Resto ${h1['non_top4_median_usd']:,.0f} (Mann-Whitney p = {h1['mann_whitney_p']:.4f} — No significativo)")
    add_footer(sl, 5)
    sl.shapes.add_picture(os.path.join(FIG_DIR, "fig1_h1_price_vs_performance.png"), Inches(0.45), Inches(1.25), width=Inches(12.4))
    q1_r = h1["quartile_breakdown"][0]
    q4_r = h1["quartile_breakdown"][3]
    tb = sl.shapes.add_textbox(Inches(0.55), Inches(6.25), Inches(12.2), Inches(0.8))
    p = tb.text_frame.paragraphs[0]
    p.text = f"Insight: El cuartil económico Q1 (med ${q1_r['median_usd']:,.0f}) alcanza {q1_r['top4_rate_pct']:.1f}% de Top 4 frente a {q4_r['top4_rate_pct']:.1f}% en Q4 (${q4_r['median_usd']:,.0f}). Estrategia > Presupuesto extremo."
    p.font.size = Pt(12.2)
    p.font.bold = True
    p.font.color.rgb = NAVY
    add_notes(sl, "[Minuto 3:30 - 4:30] Mostrar cómo tanto la prueba Mann-Whitney como el desglose por cuartiles demuestran que invertir por encima del piso competitivo no compra mejores posiciones.")

    # =========================================================================
    # SLIDE 6: H2 — PARETO Y RESERVED LIST
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, f"5. H2: Concentración Extrema de Valor (Gini = {h2['gini_coefficient']:.4f})", f"Top 10% de cartas concentra el {h2['top_10pct_cards_value_share_pct']:.1f}% del valor | Reserved List = {h2['reserved_list_share_of_total_value_pct']:.1f}% ({h2['reserved_list_unique_cards']} cartas)")
    add_footer(sl, 6)
    sl.shapes.add_picture(os.path.join(FIG_DIR, "fig2_h2_pareto_reserved_list.png"), Inches(0.45), Inches(1.25), width=Inches(12.4))
    tb = sl.shapes.add_textbox(Inches(0.55), Inches(6.25), Inches(12.2), Inches(0.8))
    p = tb.text_frame.paragraphs[0]
    p.text = f"Insight: En promedio, 10 cartas explican el {h2['avg_deck_top10_cards_share_pct']:.1f}% del costo de cada mazo. La Reserved List es inamovible, pero el {100 - h2['reserved_list_share_of_total_value_pct']:.1f}% restante es accionable."
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = NAVY
    add_notes(sl, "[Minuto 4:30 - 5:30] Explicar la curva de Lorenz/Pareto: casi todo el presupuesto recae en un puñado de aceleradores y tierras duales.")

    # =========================================================================
    # SLIDE 7: H2b — PALANCA COMERCIAL DE REIMPRESIÓN
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, "6. Oportunidad Comercial: Top 10 Staples Reimprimibles", "Palanca directa de monetización para Wizards of the Coast y liquidez para tiendas WPN")
    add_footer(sl, 7)
    sl.shapes.add_picture(os.path.join(FIG_DIR, "fig3_h2_reprint_candidates.png"), Inches(1.0), Inches(1.25), width=Inches(11.3))
    add_notes(sl, "[Minuto 5:30 - 6:15] Destacar las candidatas óptimas no-RL (Chrome Mox, Mox Opal, Ancient Tomb, Mana Vault, Gemstone Caverns, Rhystic Study) que guían tanto lanzamientos Masters como compras de singles.")

    # =========================================================================
    # SLIDE 8: H3 — IDENTIDAD DE COLOR Y MANÁ
    # =========================================================================
    c12 = h3["by_color_group"][0]
    c45 = h3["by_color_group"][-1]
    pct_inc = (c45["median_price_usd"] / c12["median_price_usd"] - 1.0) * 100.0
    sl = prs.slides.add_slide(blank)
    add_header(sl, "7. H3: Identidad de Color, Base de Maná y Eficiencia (CMC)", f"4–5 colores cuesta +{pct_inc:.0f}% más (p = {h3['kruskal_price_p']:.1e}), reduce el CMC y logra mayor tasa de título")
    add_footer(sl, 8)
    sl.shapes.add_picture(os.path.join(FIG_DIR, "fig4_h3_color_mana_cost.png"), Inches(0.45), Inches(1.25), width=Inches(12.4))
    tb = sl.shapes.add_textbox(Inches(0.55), Inches(6.25), Inches(12.2), Inches(0.8))
    p = tb.text_frame.paragraphs[0]
    p.text = f"Insight: La mediana en tierras escala de ${c12['median_lands_usd']:,.0f} (1–2 colores) a ${c45['median_lands_usd']:,.0f} (4–5 colores, p = {h3['kruskal_lands_p']:.1e}), reduciendo el CMC promedio de {c12['mean_cmc']:.2f} a {c45['mean_cmc']:.2f}."
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = NAVY
    add_notes(sl, "[Minuto 6:15 - 7:15] Mostrar el trade-off técnico: sumar colores dispara el presupuesto por tierras duales/fetch, aunque la tasa de Top 4 sigue siendo competitiva en 1–2 colores (Chi² no significativo).")

    # =========================================================================
    # SLIDE 9: H4a — METAJUEGO
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, f"8. H4: Salud del Metajuego (HHI = {h4['hhi_index']:.1f}) y Matriz Estratégica", f"{h4['unique_commanders']} comandantes únicos | Top 5 concentra {h4['top5_commanders_meta_share_pct']:.1f}% de participación")
    add_footer(sl, 9)
    sl.shapes.add_picture(os.path.join(FIG_DIR, "fig5_h4_meta_matrix.png"), Inches(1.1), Inches(1.2), width=Inches(11.1))
    add_notes(sl, "[Minuto 7:15 - 8:00] Explicar los cuadrantes estratégicos: líderes consolidados (Kraum+Tymna, Rograkh+Thrasios) frente a opciones accesibles de alto retorno como Kinnan y Magda.")

    # =========================================================================
    # SLIDE 10: H4b — SERIE LONGITUDINAL Y ESCALA
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, "9. H4 (Longitudinal): Evolución Mensual 2026 y Escala de Evento", "Seguimiento temporal del presupuesto competitivo y comparativa Local vs. Mediano y Mayor")
    add_footer(sl, 10)
    sl.shapes.add_picture(os.path.join(FIG_DIR, "fig6_h4_longitudinal_scale.png"), Inches(0.45), Inches(1.25), width=Inches(12.4))
    sz0 = h4["by_tournament_size"][0]
    sz1 = h4["by_tournament_size"][1]
    tb = sl.shapes.add_textbox(Inches(0.55), Inches(6.25), Inches(12.2), Inches(0.8))
    p = tb.text_frame.paragraphs[0]
    p.text = f"Insight WPN: Monitoreo longitudinal Jun–Nov 2026 y estabilidad transversal de precios entre torneos Locales (${sz0['median_price_usd']:,.0f}) y Medianos (${sz1['median_price_usd']:,.0f})."
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = NAVY
    add_notes(sl, "[Minuto 8:00 - 8:45] Explicar la evolución a lo largo de 2026 y cómo en dashboard/index.html el comité puede filtrar cualquier mes o escala en vivo.")

    # =========================================================================
    # SLIDE 11: SPRINT 4 — VALIDACIÓN, DASHBOARD INTERACTIVO Y CIERRE
    # =========================================================================
    sl = prs.slides.add_slide(blank)
    add_header(sl, "10. Sprint 4: Dashboard Interactivo, Validación y Plan de Acción", "Retroalimentación del público objetivo integrada (v1 → v2) y decisiones ejecutivas")
    add_footer(sl, 11)

    add_kpi_box(
        sl, Inches(0.55), Inches(1.4), Inches(5.9), Inches(5.2),
        "Dashboard Interactivo & Validación Comité", "Mejoras v1 → v2",
        "\n• Segmentadores tipo Power BI (dashboard/index.html): Filtros en vivo por escala, colores, mes, resultado y slider de presupuesto.\n\n"
        "• Analista WotC: Separación Reserved List vs. Reimprimibles y buscador interactivo de staples.\n\n"
        "• Jugadores cEDH: Intervalos de Confianza de Wilson (95%) dinámicos en la matriz estratégica.",
        BLUE
    )

    add_kpi_box(
        sl, Inches(6.8), Inches(1.4), Inches(5.95), Inches(5.2),
        "Recomendaciones Ejecutivas", "3 Palancas Comerciales",
        "\n1. WotC (Reimpresiones): Priorizar Chrome Mox, Mox Opal, Ancient Tomb, Mana Vault, Gemstone Caverns y Rhystic Study.\n\n"
        "2. Tiendas WPN (Inventario): Concentrar 70% del capital de singles en staples transversales (>50% inclusión) de alta liquidez.\n\n"
        f"3. Marketing (Adquisición): Difundir evidencia de H1 (p={h1['mann_whitney_p']:.2f}) y arquetipos accesibles (Magda, Kinnan) para atraer nuevos jugadores.",
        EMERALD
    )
    add_notes(sl, "[Minuto 8:45 - 10:00] Cerrar destacando la interactividad real del dashboard web complementario al PDF, la validación con los 3 perfiles del comité y las 3 recomendaciones accionables. Abrir ronda de preguntas del comité.")

    out_path = os.path.join(OUT_DIR, "Presentacion_MTG_Commander.pptx")
    prs.save(out_path)
    print(f"[OK] Presentación PowerPoint (10 min) generada en {out_path}")


if __name__ == "__main__":
    build_pptx()
