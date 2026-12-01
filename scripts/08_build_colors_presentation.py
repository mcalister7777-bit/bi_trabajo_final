#!/usr/bin/env python3
"""
Sprint 4 (Extensión Temática) - Paso 8: Presentación Interactiva de Colores Competitivos (WUBRG)
Genera `dashboard/presentacion_colores.html` usando Python + Plotly a partir de `data/clean/`.
Lineamientos:
  - Enfoque en qué colores y combinaciones de color se juegan más de manera competitiva en MTG (cEDH).
  - Look & Feel Magic: The Gathering (oro arcano, pergamino, colores WUBRG).
  - Menú compacto integrado sin barra de desplazamiento y tamaño uniforme 16:9 (1240x698) en todas las slides.
  - Ilustraciones temáticas en las primeras diapositivas + Guion del Orador.
"""

import json
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
DASH_DIR = os.path.join(BASE_DIR, "dashboard")
os.makedirs(DASH_DIR, exist_ok=True)


def build_colors_presentation() -> str:
    df_decks = pd.read_csv(os.path.join(CLEAN_DIR, "tournaments_decks.csv"))
    df_cards = pd.read_csv(os.path.join(CLEAN_DIR, "cards_catalog.csv"))
    with open(os.path.join(CLEAN_DIR, "statistical_results.json"), "r", encoding="utf-8") as f:
        stats_res = json.load(f)

    h3 = stats_res["H3_color_identity_and_cost"]
    total_decks = len(df_decks)

    # 1. Estadísticas individuales por color WUBRG
    color_defs = [
        ("W", "Blanco (W)", "#E8DEC8", "#92400E"),
        ("U", "Azul (U)", "#1D6FA5", "#1D6FA5"),
        ("B", "Negro (B)", "#4C3A69", "#4C3A69"),
        ("R", "Rojo (R)", "#B9382C", "#B9382C"),
        ("G", "Verde (G)", "#1E7A4C", "#1E7A4C"),
    ]
    wubrg_stats = []
    for code, label, fill_hex, text_hex in color_defs:
        sub = df_decks[df_decks["color_identity"].fillna("").str.contains(code, regex=False)]
        wubrg_stats.append({
            "code": code,
            "label": label,
            "fill": fill_hex,
            "decks": int(len(sub)),
            "share_pct": round(len(sub) / total_decks * 100.0, 2),
            "top4_rate_pct": round(float(sub["is_top4"].mean() * 100.0), 2),
            "win_rate_pct": round(float(sub["is_winner"].mean() * 100.0), 2),
            "median_price_usd": round(float(sub["total_price_usd"].median()), 2),
            "mean_cmc": round(float(sub["avg_cmc"].mean()), 2),
        })
    wubrg_sorted = sorted(wubrg_stats, key=lambda x: x["decks"], reverse=True)
    top_color = wubrg_sorted[0]
    bottom_color = wubrg_sorted[-1]

    # 2. Top 10 combinaciones exactas (color_identity)
    df_decks["color_identity_clean"] = df_decks["color_identity"].fillna("Incoloro (C)").replace("", "Incoloro (C)")
    combo_grp = (
        df_decks.groupby("color_identity_clean")
        .agg(
            decks=("deck_id", "count"),
            top4_rate=("is_top4", "mean"),
            median_price=("total_price_usd", "median"),
            mean_cmc=("avg_cmc", "mean"),
        )
        .reset_index()
        .sort_values("decks", ascending=False)
    )
    combo_grp["share_pct"] = (combo_grp["decks"] / total_decks * 100.0).round(2)
    combo_grp["top4_rate_pct"] = (combo_grp["top4_rate"] * 100.0).round(2)
    combo_grp["median_price_usd"] = combo_grp["median_price"].round(0)
    combo_grp["mean_cmc"] = combo_grp["mean_cmc"].round(2)
    top10_combos = combo_grp.head(10)[
        ["color_identity_clean", "decks", "share_pct", "top4_rate_pct", "median_price_usd", "mean_cmc"]
    ].to_dict(orient="records")
    unique_identities = int(combo_grp.shape[0])
    top_combo = top10_combos[0]

    # 3. Distribución por grupo de color y escala de torneo
    size_color = (
        df_decks.groupby(["tournament_size_tier", "color_group"])
        .size()
        .reset_index(name="decks")
    )
    size_totals = df_decks.groupby("tournament_size_tier")["deck_id"].count().to_dict()
    size_color["pct"] = size_color.apply(
        lambda r: round(r["decks"] / size_totals[r["tournament_size_tier"]] * 100.0, 1), axis=1
    )

    # 4. Top cartas por color para explorador interactivo (Slide 7)
    def classify_card_color(ci):
        if pd.isna(ci) or str(ci).strip() == "":
            return "Incoloro"
        s = str(ci).strip()
        if len(s) > 1:
            return "Multicolor"
        mapping = {"W": "Blanco (W)", "U": "Azul (U)", "B": "Negro (B)", "R": "Rojo (R)", "G": "Verde (G)"}
        return mapping.get(s, "Incoloro")

    df_cards["card_color_bucket"] = df_cards["color_identity"].apply(classify_card_color)
    cards_top_color = []
    for bucket in ["Blanco (W)", "Azul (U)", "Negro (B)", "Rojo (R)", "Verde (G)", "Incoloro", "Multicolor"]:
        sub_c = (
            df_cards[df_cards["card_color_bucket"] == bucket]
            .sort_values("decks_included", ascending=False)
            .head(10)
        )
        for _, r in sub_c.iterrows():
            cards_top_color.append({
                "bucket": bucket,
                "card_name": r["card_name"],
                "decks_included": int(r["decks_included"]),
                "inclusion_rate_pct": round(float(r["inclusion_rate_pct"]), 1),
                "price_usd": round(float(r["price_usd"]), 2),
                "primary_type": r["primary_type"],
            })

    # Datos para scatter de mazos por grupo de color (Slide 6)
    decks_color_pts = df_decks[[
        "commander", "color_group", "color_identity_clean", "total_price_usd", "lands_price_usd", "avg_cmc", "is_top4"
    ]].copy()
    decks_color_pts["total_price_usd"] = decks_color_pts["total_price_usd"].round(0)
    decks_color_pts["lands_price_usd"] = decks_color_pts["lands_price_usd"].round(0)
    decks_color_pts["avg_cmc"] = decks_color_pts["avg_cmc"].round(2)

    wubrg_json = json.dumps(wubrg_sorted, ensure_ascii=False)
    combos_json = json.dumps(top10_combos, ensure_ascii=False)
    h3_json = json.dumps(h3["by_color_group"], ensure_ascii=False)
    size_color_json = json.dumps(size_color.to_dict(orient="records"), ensure_ascii=False)
    cards_color_json = json.dumps(cards_top_color, ensure_ascii=False)
    decks_pts_json = json.dumps(decks_color_pts.to_dict(orient="records"), ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>¿Qué Colores Dominan MTG Competitivo? — Análisis WUBRG (cEDH)</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {{
    --obsidian: #0B0E14; --arcane-dark: #141923; --gold: #C9A227; --gold-bright: #E5C158;
    --gold-dark: #8C6A13; --parchment: #FAF7F0; --parchment-2: #F2ECE0;
    --ink: #1C1917; --ink-soft: #44403C; --muted: #78716C;
    --mana-u: #1D6FA5; --mana-g: #1E7A4C; --mana-r: #B9382C; --mana-b: #4C3A69; --mana-w: #E8DEC8;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: radial-gradient(circle at top center, #1E2534 0%, #0B0E14 70%);
    color: var(--ink); font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    min-height: 100vh; display: flex; flex-direction: column;
  }}
  h1, h2, h3 {{ font-family: 'Palatino Linotype', 'Book Antiqua', Georgia, serif; }}

  .deck-topbar {{
    background: linear-gradient(90deg, #0B0E14 0%, #181E2B 50%, #0B0E14 100%);
    color: #F5EFE0; padding: 10px 22px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    border-bottom: 2px solid var(--gold-dark); position: sticky; top: 0; z-index: 60;
  }}
  .brand {{ display: flex; align-items: center; gap: 10px; font-size: 0.92rem; font-weight: 700; color: #F5EFE0; }}
  .brand-badge {{
    background: linear-gradient(135deg, var(--gold-bright), var(--gold-dark));
    color: #0B0E14; padding: 3px 10px; border-radius: 999px; font-size: 0.72rem; font-weight: 800; text-transform: uppercase;
  }}
  .mana-dots {{ display: inline-flex; gap: 5px; margin-left: 4px; }}
  .mana-dot {{ width: 10px; height: 10px; border-radius: 50%; border: 1px solid rgba(255,255,255,0.45); display: inline-block; }}

  .nav-controls {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .nav-btn {{
    background: rgba(255,255,255,0.07); color: #F5EFE0; border: 1px solid rgba(201,162,39,0.35);
    padding: 6px 13px; border-radius: 8px; font-size: 0.82rem; font-weight: 600; cursor: pointer; transition: 0.15s;
    text-decoration: none; display: inline-flex; align-items: center; gap: 5px;
  }}
  .nav-btn:hover:not(:disabled) {{ background: var(--gold); color: #0B0E14; border-color: var(--gold-bright); }}
  .nav-btn:disabled {{ opacity: 0.32; cursor: not-allowed; }}
  .nav-btn.accent {{
    background: linear-gradient(135deg, var(--gold-bright), var(--gold));
    color: #0B0E14; border-color: var(--gold-bright); font-weight: 800;
  }}
  .slide-select {{
    background: #141923; color: var(--gold-bright); border: 1px solid rgba(201,162,39,0.55);
    padding: 6px 12px; border-radius: 8px; font-size: 0.83rem; font-weight: 700; cursor: pointer; max-width: 290px; outline: none;
  }}

  .progress-track {{ height: 4px; background: rgba(255,255,255,0.08); width: 100%; }}
  .progress-fill {{ height: 100%; background: linear-gradient(90deg, var(--mana-w), var(--mana-u), var(--mana-b), var(--mana-r), var(--mana-g)); transition: width 0.25s ease; width: 11%; }}

  /* Contenedor uniforme 16:9 para todas las slides */
  .stage {{ flex: 1; display: flex; flex-direction: column; align-items: center; padding: 14px 18px 22px; }}
  .slide {{
    display: none; width: 100%; max-width: 1240px; height: 698px; background: var(--parchment);
    border-radius: 16px; overflow: hidden; border: 2px solid var(--gold-dark);
    box-shadow: 0 22px 60px rgba(0,0,0,0.65), 0 0 0 1px rgba(229,193,88,0.25);
    animation: fadeIn 0.22s ease;
  }}
  .slide.active {{ display: flex; flex-direction: column; }}
  @media (max-width: 980px) {{ .slide {{ height: auto; min-height: 620px; }} }}
  @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}

  .hero-slide {{
    background: radial-gradient(circle at 85% 20%, rgba(29,111,165,0.26) 0%, transparent 45%),
                radial-gradient(circle at 15% 80%, rgba(201,162,39,0.22) 0%, transparent 45%),
                linear-gradient(135deg, #0B0E14 0%, #171D2B 60%, #111827 100%);
    color: #FAF7F0; padding: 34px 42px; height: 100%;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .hero-layout {{ display: grid; grid-template-columns: 1.35fr 0.9fr; gap: 26px; align-items: center; flex: 1; }}
  @media (max-width: 960px) {{ .hero-layout {{ grid-template-columns: 1fr; }} }}
  .hero-eyebrow {{ color: var(--gold-bright); font-weight: 800; font-size: 0.8rem; letter-spacing: 1.4px; text-transform: uppercase; margin-bottom: 10px; }}
  .hero-title {{ font-size: 2.25rem; font-weight: 700; line-height: 1.14; color: #FAF7F0; }}
  .hero-title span {{ color: var(--gold-bright); }}
  .hero-hook {{
    margin-top: 16px; background: rgba(255,255,255,0.06); border-left: 4px solid var(--gold-bright);
    padding: 13px 18px; border-radius: 0 12px 12px 0; font-size: 1.0rem; color: #E7E5E4; line-height: 1.5;
  }}
  .hero-kpis {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 11px; margin-top: 18px; }}
  .hero-kpi {{ background: rgba(11,14,20,0.68); border: 1px solid rgba(201,162,39,0.38); border-radius: 10px; padding: 11px 14px; }}
  .hero-kpi .v {{ font-size: 1.4rem; font-weight: 800; color: var(--gold-bright); font-family: 'Palatino Linotype', Georgia, serif; }}
  .hero-kpi .l {{ font-size: 0.78rem; color: #D6D3D1; margin-top: 2px; }}
  .hero-art-card {{ background: rgba(11,14,20,0.72); border: 2px solid rgba(201,162,39,0.55); border-radius: 14px; padding: 10px; }}
  .hero-art-card img {{ width: 100%; height: 295px; object-fit: cover; border-radius: 9px; display: block; }}
  .hero-art-cap {{ font-size: 0.78rem; color: #D6D3D1; text-align: center; margin-top: 8px; line-height: 1.35; }}
  .hero-footer {{
    margin-top: 14px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
    font-size: 0.82rem; color: #A8A29E; border-top: 1px solid rgba(201,162,39,0.25); padding-top: 12px;
  }}

  .slide-header {{
    background: linear-gradient(90deg, #0E131D 0%, #1C2333 100%);
    color: #FAF7F0; padding: 14px 26px; border-bottom: 3px solid var(--gold); flex-shrink: 0;
  }}
  .slide-act {{ font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 1.1px; color: var(--gold-bright); margin-bottom: 3px; }}
  .slide-header h2 {{ font-size: 1.32rem; font-weight: 700; color: #FAF7F0; }}
  .slide-sub {{ font-size: 0.84rem; color: #D6D3D1; margin-top: 2px; }}

  .slide-body {{
    padding: 15px 26px 18px; background: var(--parchment);
    flex: 1; display: flex; flex-direction: column; overflow-y: auto; min-height: 0;
  }}

  .hook-banner {{
    background: linear-gradient(90deg, #F5EFE0 0%, #EFE4CE 100%);
    border: 1px solid rgba(140,106,19,0.35); border-left: 5px solid var(--gold);
    padding: 10px 16px; border-radius: 0 10px 10px 0;
    margin-bottom: 12px; display: flex; align-items: flex-start; gap: 11px; flex-shrink: 0;
  }}
  .hook-tag {{
    background: var(--arcane-dark); color: var(--gold-bright); border: 1px solid var(--gold);
    font-size: 0.7rem; font-weight: 800; padding: 3px 9px; border-radius: 6px; text-transform: uppercase; white-space: nowrap; margin-top: 2px;
  }}
  .hook-text {{ font-size: 0.96rem; font-weight: 700; color: var(--ink); line-height: 1.38; }}

  .wubrg-strip {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 9px; margin-bottom: 12px; flex-shrink: 0; }}
  @media (max-width: 900px) {{ .wubrg-strip {{ grid-template-columns: repeat(2, 1fr); }} }}
  .mana-card {{ background: white; border: 1px solid #D6CCB8; border-radius: 9px; padding: 9px 11px; border-top: 4px solid var(--gold); }}
  .mana-card h4 {{ font-size: 0.82rem; font-weight: 800; margin-bottom: 3px; }}
  .mana-card p {{ font-size: 0.77rem; color: var(--ink-soft); line-height: 1.35; }}

  .story-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px; margin-bottom: 12px; flex-shrink: 0; }}
  @media (max-width: 900px) {{ .story-grid {{ grid-template-columns: 1fr; }} }}
  .story-card {{ background: #FFFFFF; border: 1px solid #E5DEC9; border-radius: 10px; padding: 11px 13px; border-top: 4px solid var(--mana-u); }}
  .story-card.data {{ border-top-color: var(--mana-b); }}
  .story-card.action {{ border-top-color: var(--mana-g); background: #F1F8F4; border-color: #B7DFC8; }}
  .story-card h4 {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.6px; color: var(--muted); margin-bottom: 4px; font-weight: 800; }}
  .story-card.action h4 {{ color: #14532D; }}
  .story-card p {{ font-size: 0.84rem; color: var(--ink-soft); line-height: 1.42; }}

  .inline-controls {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 10px; flex-shrink: 0;
    background: var(--parchment-2); padding: 8px 13px; border-radius: 9px; border: 1px solid #D6CCB8;
  }}
  .inline-controls label {{ font-size: 0.76rem; font-weight: 800; color: var(--ink-soft); text-transform: uppercase; }}
  .inline-controls select {{
    padding: 4px 10px; border-radius: 7px; border: 1px solid var(--gold-dark); font-size: 0.82rem; font-weight: 700; color: var(--ink); background: white;
  }}

  .chart-box {{ width: 100%; flex: 1; min-height: 270px; border: 1px solid #D6CCB8; border-radius: 10px; background: white; padding: 4px; }}
  .s2-split {{ display: grid; grid-template-columns: 1.55fr 0.85fr; gap: 14px; flex: 1; min-height: 0; }}
  @media (max-width: 960px) {{ .s2-split {{ grid-template-columns: 1fr; }} }}
  .s2-photo-card {{ background: var(--arcane-dark); border: 2px solid var(--gold-dark); border-radius: 10px; padding: 10px; display: flex; flex-direction: column; justify-content: space-between; }}
  .s2-photo-card img {{ width: 100%; flex: 1; min-height: 185px; object-fit: cover; border-radius: 7px; display: block; }}
  .s2-photo-cap {{ font-size: 0.77rem; color: #E7E5E4; margin-top: 8px; line-height: 1.38; }}

  .two-col {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 16px; flex: 1; }}
  .action-panel {{ background: white; border: 1px solid #D6CCB8; border-radius: 12px; padding: 16px 18px; border-top: 5px solid var(--mana-u); }}
  .action-panel.emerald {{ border-top-color: var(--mana-g); background: #F1F8F4; border-color: #B7DFC8; }}
  .action-panel h3 {{ font-size: 1.06rem; margin-bottom: 10px; color: var(--ink); }}
  .action-panel ul {{ padding-left: 18px; }}
  .action-panel li {{ margin-bottom: 9px; font-size: 0.88rem; color: var(--ink-soft); line-height: 1.45; }}

  .notes-drawer {{
    width: 100%; max-width: 1240px; margin-top: 12px; background: var(--arcane-dark); color: #E7E5E4;
    border-radius: 12px; padding: 14px 20px; border: 1px solid rgba(201,162,39,0.35); display: none;
  }}
  .notes-drawer.open {{ display: block; }}
  .notes-title {{ font-size: 0.78rem; font-weight: 800; text-transform: uppercase; color: var(--gold-bright); margin-bottom: 5px; }}
  .notes-body {{ font-size: 0.92rem; line-height: 1.5; color: #F5EFE0; }}
</style>
</head>
<body>

<div class="deck-topbar">
  <div class="brand">
    <span class="brand-badge">WUBRG • Metajuego</span>
    <span>Colores Más Jugados en MTG Competitivo</span>
    <span class="mana-dots" title="5 Colores de Magic: W U B R G">
      <span class="mana-dot" style="background:#F5EFE0"></span>
      <span class="mana-dot" style="background:#1D6FA5"></span>
      <span class="mana-dot" style="background:#4C3A69"></span>
      <span class="mana-dot" style="background:#B9382C"></span>
      <span class="mana-dot" style="background:#1E7A4C"></span>
    </span>
  </div>
  <div class="nav-controls">
    <button class="nav-btn" id="btn-prev" onclick="changeSlide(-1)">&#8592; Anterior</button>
    <select id="slide-select" class="slide-select" aria-label="Diapositiva actual" onchange="goToSlide(Number(this.value))">
      <option value="0">1 / 9 · Portada: El Mapa WUBRG</option>
      <option value="1">2 / 9 · Los 5 Colores en la Mesa</option>
      <option value="2">3 / 9 · ¿Qué Color Domina y Cuál Gana?</option>
      <option value="3">4 / 9 · Top 10 Combinaciones</option>
      <option value="4">5 / 9 · 1–2 vs 3 vs 4–5 Colores</option>
      <option value="5">6 / 9 · El Precio de Cada Color</option>
      <option value="6">7 / 9 · Cartas Clave por Color</option>
      <option value="7">8 / 9 · Colores por Escala de Evento</option>
      <option value="8">9 / 9 · Guía Práctica WUBRG</option>
    </select>
    <button class="nav-btn" id="btn-next" onclick="changeSlide(1)">Siguiente &#8594;</button>
    <button class="nav-btn" id="btn-notes" onclick="toggleNotes()">&#128221; Guion</button>
    <button class="nav-btn" onclick="toggleFullscreen()">&#9974; Pantalla Completa</button>
    <a class="nav-btn accent" href="index.html">&#128202; Dashboard</a>
  </div>
</div>

<div class="progress-track"><div class="progress-fill" id="progress-fill"></div></div>

<div class="stage">

  <!-- SLIDE 1: PORTADA -->
  <section class="slide active" data-note="[Slide 1] Bienvenida. Presentar la pregunta central sobre los 5 colores de Magic: The Gathering (WUBRG) en el entorno competitivo (cEDH) sobre 549 mazos reales de 2026.">
    <div class="hero-slide">
      <div class="hero-layout">
        <div>
          <div class="hero-eyebrow">Analítica Competitiva WUBRG • 549 Mazos Reales de 2026</div>
          <h1 class="hero-title">¿Qué <span>Colores</span> Dominan las Mesas Competitivas de Magic: The Gathering?</h1>
          <div class="hero-hook">
            <strong>La Pregunta Central:</strong> Magic se construye sobre 5 colores de maná (Blanco, Azul, Negro, Rojo y Verde). ¿Compiten en igualdad de condiciones, o existe un <strong>"Color Rey"</strong> indispensable para ganar en el formato Commander?
          </div>
          <div class="hero-kpis">
            <div class="hero-kpi"><div class="v">{top_color['label']}</div><div class="l">Color #1: presente en <strong>{top_color['share_pct']:.1f}%</strong> de mazos</div></div>
            <div class="hero-kpi"><div class="v">{bottom_color['label']}</div><div class="l">Menor presencia: <strong>{bottom_color['share_pct']:.1f}%</strong> de mazos</div></div>
            <div class="hero-kpi"><div class="v">{top_combo['color_identity_clean']}</div><div class="l">Combinación #1 ({top_combo['share_pct']:.1f}% del meta)</div></div>
            <div class="hero-kpi"><div class="v">{unique_identities} Identidades</div><div class="l">Combinaciones activas en {total_decks} mazos</div></div>
          </div>
        </div>
        <div class="hero-art-card">
          <img src="assets/mtg_tabletop_hero.jpg" alt="Mesa competitiva de Magic Commander con cartas de los 5 colores">
          <div class="hero-art-cap"><strong>Identidad de Color en Commander:</strong> El Comandante elegido define qué colores puede jugar todo el mazo de 100 cartas.</div>
        </div>
      </div>
      <div class="hero-footer">
        <span>Fuentes reales: 60 torneos MTGTop8 + Scryfall API (Jun–Nov 2026)</span>
        <span>Navega con <strong>&larr; / &rarr;</strong> o el selector superior | Pulsa <strong>N</strong> para notas</span>
      </div>
    </div>
  </section>

  <!-- SLIDE 2: QUÉ SON LOS 5 COLORES WUBRG -->
  <section class="slide" data-note="[Slide 2] Explicar brevemente la filosofía de los 5 colores de Magic (WUBRG) y mostrar en el gráfico cómo el Azul y el Negro lideran la presencia competitiva.">
    <div class="slide-header">
      <div class="slide-act">Contexto WUBRG • Filosofía y Presencia en Torneo</div>
      <h2>Los 5 Colores de Magic: ¿Qué Aporta Cada Uno en la Mesa Competitiva?</h2>
      <div class="slide-sub">Participación de cada color individual en los {total_decks} mazos competitivos (un mazo multicolor suma en cada uno de sus colores)</div>
    </div>
    <div class="slide-body">
      <div class="wubrg-strip">
        <div class="mana-card" style="border-top-color:#92400E;"><h4>Blanco (W)</h4><p>Reglas, silencio de hechizos y protección de combos.</p></div>
        <div class="mana-card" style="border-top-color:#1D6FA5;"><h4>Azul (U)</h4><p>Contrahechizos, robo de cartas y control de la pila.</p></div>
        <div class="mana-card" style="border-top-color:#4C3A69;"><h4>Negro (B)</h4><p>Tutores exactos, aceleración explosiva y victorias rápidas.</p></div>
        <div class="mana-card" style="border-top-color:#B9382C;"><h4>Rojo (R)</h4><p>Maná inmediato, presión agresiva y respuesta rápida.</p></div>
        <div class="mana-card" style="border-top-color:#1E7A4C;"><h4>Verde (G)</h4><p>Aceleración de tierras, criaturas clave y tutores de criatura.</p></div>
      </div>
      <div class="s2-split">
        <div id="c-chart-wubrg" class="chart-box"></div>
        <div class="s2-photo-card">
          <img src="assets/mtg_cards_store.jpg" alt="Cartas de Magic y accesorios en mostrador">
          <div class="s2-photo-cap"><strong>¿Por qué importa el color?</strong> Determina tanto las cartas disponibles como el precio de la base de maná y los <em>staples</em> más buscados.</div>
        </div>
      </div>
    </div>
  </section>

  <!-- SLIDE 3: RANKING INTERACTIVO WUBRG -->
  <section class="slide" data-note="[Slide 3] Comparar popularidad vs rendimiento real. Usar el selector para ver que el color más jugado no necesariamente tiene el mayor % de Top 4 o el menor precio.">
    <div class="slide-header">
      <div class="slide-act">Análisis por Color Individual</div>
      <h2>Popularidad vs. Rendimiento: ¿El Color Más Jugado es el Más Ganador?</h2>
      <div class="slide-sub">Cambia la métrica en el selector para comparar presencia, conversión a Top 4, precio y velocidad (CMC)</div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Pregunta Clave</span>
        <div class="hook-text">¿Elegir el color más popular garantiza mejores resultados, o los colores menos jugados sorprenden en tasa de clasificación al Top 4?</div>
      </div>
      <div class="inline-controls">
        <label for="c3-metric">Comparar los 5 colores por:</label>
        <select id="c3-metric" onchange="renderSlide3()">
          <option value="share_pct">% de Mazos que Incluyen el Color</option>
          <option value="top4_rate_pct">Tasa de Conversión a Top 4 (%)</option>
          <option value="median_price_usd">Precio Mediano del Mazo (USD)</option>
          <option value="mean_cmc">Coste Medio de Maná (CMC)</option>
        </select>
      </div>
      <div id="c-chart-compare" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 4: TOP 10 COMBINACIONES -->
  <section class="slide" data-note="[Slide 4] Mostrar el Top 10 de identidades de color exactas. Destacar WUBR (4 colores sin verde), UBR (Grixis) y las opciones de 2 colores como Simic (UG).">
    <div class="slide-header">
      <div class="slide-act">Identidades de Color Exactas</div>
      <h2>Las 10 Combinaciones de Color que Acaparan el Metajuego Competitivo</h2>
      <div class="slide-sub">Ranking de <code>color_identity</code> más frecuentes entre las {unique_identities} identidades detectadas</div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Patrón del Meta</span>
        <div class="hook-text">En Commander competitivo rara vez se juega un solo color: ¿qué parejas y tríos de colores dominan las mesas finales?</div>
      </div>
      <div id="c-chart-combos" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 5: 1-2 VS 3 VS 4-5 COLORES -->
  <section class="slide" data-note="[Slide 5] Comparar complejidad de color (1-2 vs 3 vs 4-5 colores). Mostrar que 4-5 colores tiene la mayor mediana de precio pero tasas de Top 4 equivalentes a 1-2 colores (Chi2 p=0.8254).">
    <div class="slide-header">
      <div class="slide-act">Complejidad de Color (H3)</div>
      <h2>¿Conviene Jugar Pocos o Muchos Colores? (1–2 vs. 3 vs. 4–5 Colores)</h2>
      <div class="slide-sub">Equilibrio entre participación en el metajuego y tasa real de clasificación a Top 4 (&chi;&sup2; p = {h3['chi2_p']:.4f})</div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Dilema del Jugador</span>
        <div class="hook-text">Sumar 4 o 5 colores te da acceso a las mejores cartas de casi todo el juego, pero ¿realmente clasifica más al Top 4 que un mazo de 1 o 2 colores?</div>
      </div>
      <div id="c-chart-groups" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 6: EL COSTO DE CADA COLOR -->
  <section class="slide" data-note="[Slide 6] Explicar por qué los mazos de 4-5 colores cuestan +83% más: la base de tierras duales y fetch se triplica para poder lanzar cartas de 4 o 5 colores sin trabarse.">
    <div class="slide-header">
      <div class="slide-act">Economía del Maná (H3)</div>
      <h2>El Precio Oculto de los Colores: Más Colores = Tierras 3&times; Más Caras</h2>
      <div class="slide-sub">Relación entre precio total del mazo y gasto en tierras por grupo de color (Kruskal-Wallis p = {h3['kruskal_price_p']:.2e})</div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Impacto Económico</span>
        <div class="hook-text">Cada color adicional exige tierras dobles especiales para no perder turnos: ¿cuánto sube exactamente el costo en tierras al pasar de 1–2 a 4–5 colores?</div>
      </div>
      <div id="c-chart-cost" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 7: TOP CARTAS POR COLOR -->
  <section class="slide" data-note="[Slide 7] Explorador interactivo por color: permite al público seleccionar Azul, Negro, Rojo, Verde, Blanco, Incoloro o Multicolor para ver las 10 cartas más jugadas de cada identidad.">
    <div class="slide-header">
      <div class="slide-act">ADN de Cada Color</div>
      <h2>¿Qué Cartas Definen a Cada Color? Top 10 Staples Más Jugados</h2>
      <div class="slide-sub">Selecciona cualquier color en el filtro para descubrir sus cartas imprescindibles en el formato competitivo</div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Explorador Vivo</span>
        <div class="hook-text">¿Qué cartas hacen tan dominante al Azul o al Negro? Filtra por color y observa la tasa de inclusión real de sus cartas estrella.</div>
      </div>
      <div class="inline-controls">
        <label for="c7-bucket">Seleccionar Color de Carta:</label>
        <select id="c7-bucket" onchange="renderSlide7()">
          <option value="Azul (U)">Azul (U) — Control y Robo</option>
          <option value="Negro (B)">Negro (B) — Tutores y Velocidad</option>
          <option value="Rojo (R)">Rojo (R) — Aceleración y Combos</option>
          <option value="Verde (G)">Verde (G) — Rampa y Criaturas</option>
          <option value="Blanco (W)">Blanco (W) — Reglas y Protección</option>
          <option value="Incoloro">Incoloro — Artefactos y Tierras Base</option>
          <option value="Multicolor">Multicolor — Cartas Híbridas</option>
        </select>
      </div>
      <div id="c-chart-cards" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 8: COLORES POR ESCALA DE TORNEO -->
  <section class="slide" data-note="[Slide 8] Comparar si la distribución de grupos de color cambia entre torneos Locales (<32), Medianos (32-63) y Mayores (64+).">
    <div class="slide-header">
      <div class="slide-act">Comportamiento por Escala</div>
      <h2>¿Se Juegan los Mismos Colores en Torneos Locales que en Eventos Mayores?</h2>
      <div class="slide-sub">Composición porcentual de 1–2, 3 y 4–5 colores según el tamaño del torneo</div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Tendencia Local</span>
        <div class="hook-text">¿Los jugadores de tiendas locales prefieren mazos más sencillos de 1–2 colores o replican exactamente las mismas proporciones de los torneos grandes?</div>
      </div>
      <div id="c-chart-scale" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 9: CONCLUSIONES -->
  <section class="slide" data-note="[Slide 9] Cierre con conclusiones accionables tanto para jugadores competitivos como para tiendas TCG que deciden qué inventario de colores priorizar.">
    <div class="slide-header">
      <div class="slide-act">Conclusiones WUBRG</div>
      <h2>Guía Práctica: Qué Colores Elegir para Jugar o Invertir en Inventario</h2>
      <div class="slide-sub">Síntesis estratégica basada en {total_decks} mazos reales de Magic: The Gathering (cEDH)</div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Veredicto Final</span>
        <div class="hook-text">El Azul y el Negro lideran la presencia competitiva, pero ningún grupo de colores monopoliza la victoria.</div>
      </div>
      <div class="two-col">
        <div class="action-panel">
          <h3>Para Jugadores Competitivos</h3>
          <ul>
            <li><strong>El núcleo dominante:</strong> <strong>{top_color['label']}</strong> ({top_color['share_pct']:.1f}%) y combinaciones con Negro/Rojo como <strong>{top_combo['color_identity_clean']}</strong> concentran la mayor consistencia del formato.</li>
            <li><strong>Entrada inteligente sin pagar de más:</strong> Los mazos de <strong>1–2 colores</strong> ofrecen tasas de Top 4 estadísticamente equivalentes a los de 4–5 colores (&chi;&sup2; <em>p</em> = {h3['chi2_p']:.2f}) ahorrando miles de dólares en tierras.</li>
            <li><strong>Velocidad vs. Presupuesto:</strong> Sumar colores reduce el CMC promedio, pero exige una base de tierras sólida.</li>
          </ul>
        </div>
        <div class="action-panel emerald">
          <h3>Para Tiendas TCG e Inventario</h3>
          <ul>
            <li><strong>Prioridad de singles por color:</strong> Enfocar compras en <em>staples</em> <strong>Azules, Negros e Incoloros</strong>, ya que aparecen en más del 70% de los mazos competitivos.</li>
            <li><strong>Motor de upselling:</strong> Los jugadores que escalan de 1–2 colores hacia 3–5 colores multiplican por ~3&times; su compra de tierras especiales.</li>
            <li><strong>Rotación segura:</strong> Mantener equilibrio entre piezas multicolores icónicas y aceleradores incoloros transversales.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <div class="notes-drawer" id="notes-drawer">
    <div class="notes-title">&#127908; Guion del Orador</div>
    <div class="notes-body" id="notes-body"></div>
  </div>

</div>

<script>
const WUBRG = {wubrg_json};
const COMBOS = {combos_json};
const H3_DATA = {h3_json};
const SIZE_COLOR = {size_color_json};
const CARDS_COLOR = {cards_color_json};
const DECKS_PTS = {decks_pts_json};

const SLIDES = Array.from(document.querySelectorAll('.slide'));
let currentSlide = 0;
const renderedSlides = new Set();

function goToSlide(idx) {{
  if (idx < 0 || idx >= SLIDES.length) return;
  SLIDES[currentSlide].classList.remove('active');
  currentSlide = idx;
  SLIDES[currentSlide].classList.add('active');

  document.getElementById('slide-select').value = String(currentSlide);
  document.getElementById('progress-fill').style.width = `${{((currentSlide + 1) / SLIDES.length) * 100}}%`;
  document.getElementById('btn-prev').disabled = currentSlide === 0;
  document.getElementById('btn-next').disabled = currentSlide === SLIDES.length - 1;
  document.getElementById('notes-body').textContent = SLIDES[currentSlide].dataset.note || '';

  renderSlideVisual(currentSlide);
  setTimeout(() => window.dispatchEvent(new Event('resize')), 60);
}}

function changeSlide(delta) {{ goToSlide(currentSlide + delta); }}
function toggleNotes() {{ document.getElementById('notes-drawer').classList.toggle('open'); }}
function toggleFullscreen() {{
  if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {{}});
  else document.exitFullscreen().catch(() => {{}});
}}

document.addEventListener('keydown', (e) => {{
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) return;
  if (e.key === 'ArrowRight' || e.key === ' ') {{ e.preventDefault(); changeSlide(1); }}
  else if (e.key === 'ArrowLeft') {{ e.preventDefault(); changeSlide(-1); }}
  else if (e.key.toLowerCase() === 'n') {{ toggleNotes(); }}
  else if (e.key.toLowerCase() === 'f') {{ toggleFullscreen(); }}
}});

function renderSlideVisual(idx) {{
  if (idx === 1 && !renderedSlides.has(1)) {{ renderSlide2(); renderedSlides.add(1); }}
  else if (idx === 2) {{ renderSlide3(); renderedSlides.add(2); }}
  else if (idx === 3 && !renderedSlides.has(3)) {{ renderSlide4(); renderedSlides.add(3); }}
  else if (idx === 4 && !renderedSlides.has(4)) {{ renderSlide5(); renderedSlides.add(4); }}
  else if (idx === 5 && !renderedSlides.has(5)) {{ renderSlide6(); renderedSlides.add(5); }}
  else if (idx === 6) {{ renderSlide7(); renderedSlides.add(6); }}
  else if (idx === 7 && !renderedSlides.has(7)) {{ renderSlide8(); renderedSlides.add(7); }}
}}

const MTG_FONT = {{ family: 'Segoe UI, system-ui, sans-serif', color: '#1C1917' }};

function renderSlide2() {{
  Plotly.newPlot('c-chart-wubrg', [{{
    type: 'bar',
    x: WUBRG.map(w => w.label),
    y: WUBRG.map(w => w.share_pct),
    marker: {{ color: WUBRG.map(w => w.fill), line: {{ color: '#1C1917', width: 1.2 }} }},
    text: WUBRG.map(w => `${{w.share_pct.toFixed(1)}}% (${{w.decks}})`),
    textposition: 'outside',
    hovertemplate: '<b>%{{x}}</b><br>Presencia: %{{y:.1f}}%<extra></extra>'
  }}], {{
    title: 'Presencia de Cada Color en Mazos Competitivos ({total_decks} mazos)',
    font: MTG_FONT, yaxis: {{ title: '% de Mazos que Incluyen el Color', range: [0, 100] }},
    margin: {{ t: 46, b: 40, l: 58, r: 20 }}, plot_bgcolor: '#FFFFFF'
  }}, {{ responsive: true }});
}}

function renderSlide3() {{
  const metric = document.getElementById('c3-metric').value;
  const titles = {{
    share_pct: 'Presencia en el Metajuego (% de Mazos)',
    top4_rate_pct: 'Tasa de Conversión a Top 4 (%)',
    median_price_usd: 'Precio Mediano del Mazo (USD)',
    mean_cmc: 'Coste Medio de Maná (CMC)'
  }};
  const sorted = [...WUBRG].sort((a, b) => b[metric] - a[metric]);
  Plotly.newPlot('c-chart-compare', [{{
    type: 'bar',
    x: sorted.map(w => w.label),
    y: sorted.map(w => w[metric]),
    marker: {{ color: sorted.map(w => w.fill), line: {{ color: '#1C1917', width: 1.2 }} }},
    text: sorted.map(w => metric === 'median_price_usd' ? `$${{w[metric].toLocaleString()}}` : metric === 'mean_cmc' ? w[metric].toFixed(2) : `${{w[metric].toFixed(1)}}%`),
    textposition: 'outside',
    customdata: sorted.map(w => [w.decks, w.share_pct, w.top4_rate_pct, w.median_price_usd]),
    hovertemplate: '<b>%{{x}}</b><br>Mazos: %{{customdata[0]}} (%{{customdata[1]:.1f}}%)<br>Top 4: %{{customdata[2]:.1f}}%<br>Mediana: $%{{customdata[3]:,.0f}}<extra></extra>'
  }}], {{
    title: `Comparativa WUBRG — ${{titles[metric]}}`,
    font: MTG_FONT, yaxis: {{ title: titles[metric] }},
    margin: {{ t: 48, b: 42, l: 68, r: 24 }}
  }}, {{ responsive: true }});
}}

function renderSlide4() {{
  const rev = [...COMBOS].reverse();
  Plotly.newPlot('c-chart-combos', [{{
    type: 'bar', orientation: 'h',
    x: rev.map(c => c.share_pct),
    y: rev.map(c => c.color_identity_clean),
    marker: {{ color: '#C9A227', line: {{ color: '#8C6A13', width: 1 }} }},
    text: rev.map(c => `${{c.share_pct.toFixed(1)}}% (${{c.decks}} mazos)`),
    textposition: 'outside',
    customdata: rev.map(c => [c.top4_rate_pct, c.median_price_usd, c.mean_cmc]),
    hovertemplate: '<b>%{{y}}</b><br>Meta Share: %{{x:.1f}}%<br>Top 4: %{{customdata[0]:.1f}}%<br>Mediana: $%{{customdata[1]:,.0f}}<br>CMC: %{{customdata[2]:.2f}}<extra></extra>'
  }}], {{
    title: 'Top 10 Combinaciones de Color Más Jugadas (color_identity)',
    font: MTG_FONT, xaxis: {{ title: 'Participación en el Metajuego (%)', range: [0, 26] }},
    margin: {{ t: 48, b: 44, l: 110, r: 60 }}
  }}, {{ responsive: true }});
}}

function renderSlide5() {{
  const groups = H3_DATA.map(g => g.color_group);
  Plotly.newPlot('c-chart-groups', [
    {{
      type: 'bar', name: '% del Metajuego', x: groups,
      y: H3_DATA.map(g => +(g.decks / {total_decks} * 100).toFixed(1)),
      marker: {{ color: '#1D6FA5' }},
      text: H3_DATA.map(g => `${{g.decks}} mazos`), textposition: 'outside'
    }},
    {{
      type: 'bar', name: 'Tasa Top 4 (%)', x: groups,
      y: H3_DATA.map(g => g.top4_rate_pct),
      marker: {{ color: '#1E7A4C' }},
      text: H3_DATA.map(g => `${{g.top4_rate_pct.toFixed(1)}}%`), textposition: 'outside'
    }}
  ], {{
    title: 'Participación vs. Tasa de Top 4 por Cantidad de Colores',
    font: MTG_FONT, barmode: 'group', yaxis: {{ title: 'Porcentaje (%)', range: [0, 58] }},
    margin: {{ t: 48, b: 44, l: 60, r: 24 }}, legend: {{ orientation: 'h', y: -0.18 }}
  }}, {{ responsive: true }});
}}

function renderSlide6() {{
  const groups = H3_DATA.map(g => g.color_group);
  Plotly.newPlot('c-chart-cost', [
    {{
      type: 'bar', name: 'Mediana Precio Total (USD)', x: groups, y: H3_DATA.map(g => g.median_price_usd),
      marker: {{ color: '#1D6FA5' }}, hovertemplate: 'Total: $%{{y:,.0f}}<extra></extra>'
    }},
    {{
      type: 'bar', name: 'Mediana en Tierras (USD)', x: groups, y: H3_DATA.map(g => g.median_lands_usd),
      marker: {{ color: '#C9A227' }}, hovertemplate: 'Tierras: $%{{y:,.0f}}<extra></extra>'
    }},
    {{
      type: 'scatter', mode: 'lines+markers+text', name: 'CMC Promedio', x: groups,
      y: H3_DATA.map(g => g.mean_cmc), yaxis: 'y2',
      text: H3_DATA.map(g => `CMC ${{g.mean_cmc.toFixed(2)}}`), textposition: 'top center',
      line: {{ color: '#B9382C', width: 3 }}, marker: {{ size: 10 }}
    }}
  ], {{
    title: 'Costo Total, Gasto en Tierras y Velocidad (CMC) por Complejidad de Color',
    font: MTG_FONT, barmode: 'group',
    yaxis: {{ title: 'Mediana USD', tickprefix: '$' }},
    yaxis2: {{ title: 'CMC Promedio', overlaying: 'y', side: 'right', range: [1.5, 2.7] }},
    margin: {{ t: 48, b: 44, l: 70, r: 64 }}, legend: {{ orientation: 'h', y: -0.2 }}
  }}, {{ responsive: true }});
}}

function renderSlide7() {{
  const bucket = document.getElementById('c7-bucket').value;
  const sub = CARDS_COLOR.filter(c => c.bucket === bucket).reverse();
  const colorMap = {{
    'Azul (U)': '#1D6FA5', 'Negro (B)': '#4C3A69', 'Rojo (R)': '#B9382C',
    'Verde (G)': '#1E7A4C', 'Blanco (W)': '#D6C39A', 'Incoloro': '#64748B', 'Multicolor': '#C9A227'
  }};
  Plotly.newPlot('c-chart-cards', [{{
    type: 'bar', orientation: 'h',
    x: sub.map(c => c.inclusion_rate_pct),
    y: sub.map(c => c.card_name),
    marker: {{ color: colorMap[bucket] || '#1D6FA5' }},
    text: sub.map(c => `${{c.inclusion_rate_pct.toFixed(1)}}% ($${{c.price_usd.toFixed(0)}})`),
    textposition: 'outside',
    customdata: sub.map(c => [c.decks_included, c.price_usd, c.primary_type]),
    hovertemplate: '<b>%{{y}}</b><br>Inclusión: %{{x:.1f}}% (%{{customdata[0]}} mazos)<br>Precio: $%{{customdata[1]:,.2f}}<br>Tipo: %{{customdata[2]}}<extra></extra>'
  }}], {{
    title: `Top 10 Cartas Más Jugadas — ${{bucket}}`,
    font: MTG_FONT, xaxis: {{ title: 'Tasa de Inclusión en Mazos (%)', range: [0, 108] }},
    margin: {{ t: 48, b: 44, l: 175, r: 75 }}
  }}, {{ responsive: true }});
}}

function renderSlide8() {{
  const scales = ['Local (<32)', 'Mediano (32-63)', 'Mayor (64+)'];
  const groups = [
    {{ name: '1-2 Colores', color: '#1E7A4C' }},
    {{ name: '3 Colores', color: '#1D6FA5' }},
    {{ name: '4-5 Colores', color: '#C9A227' }}
  ];
  const traces = groups.map(g => ({{
    type: 'bar', name: g.name, x: scales,
    y: scales.map(s => {{
      const hit = SIZE_COLOR.find(r => r.tournament_size_tier === s && r.color_group === g.name);
      return hit ? hit.pct : 0;
    }}),
    marker: {{ color: g.color }},
    hovertemplate: '<b>%{{x}}</b><br>' + g.name + ': %{{y:.1f}}%<extra></extra>'
  }}));
  Plotly.newPlot('c-chart-scale', traces, {{
    title: 'Distribución de Colores Según Tamaño del Torneo (%)',
    font: MTG_FONT, barmode: 'stack', yaxis: {{ title: 'Porcentaje de Mazos (%)', range: [0, 105] }},
    margin: {{ t: 48, b: 44, l: 60, r: 24 }}, legend: {{ orientation: 'h', y: -0.18 }}
  }}, {{ responsive: true }});
}}

goToSlide(0);
</script>
</body>
</html>
"""

    out_path = os.path.join(DASH_DIR, "presentacion_colores.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Presentación interactiva de colores WUBRG generada en {out_path}")
    return out_path


if __name__ == "__main__":
    build_colors_presentation()
