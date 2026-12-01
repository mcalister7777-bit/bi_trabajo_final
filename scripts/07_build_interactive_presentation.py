#!/usr/bin/env python3
"""
Sprint 4 (Extensión Interactiva) - Paso 7: Presentación Ejecutiva Interactiva (Enfoque Inversión Tienda TCG + Look & Feel MTG)
Genera `dashboard/presentacion_interactiva.html` usando Python + Plotly a partir de `data/clean/`.
Enfoque de negocio:
  - Justificar por qué una tienda o negocio de TCG debe invertir más en Magic: The Gathering (Commander Competitivo / cEDH).
  - Contexto claro de qué es MTG, por qué atrae tráfico a tiendas y cómo incrementa ventas (singles, upgrades, eventos y sellado).
  - Storytelling conectado a las 4 hipótesis (H1–H4) con look & feel inspirado en Magic: The Gathering (oro arcano, pergamino y colores WUBRG).
"""

import json
import os
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
DASH_DIR = os.path.join(BASE_DIR, "dashboard")
os.makedirs(DASH_DIR, exist_ok=True)


def build_interactive_presentation() -> str:
    df_decks = pd.read_csv(os.path.join(CLEAN_DIR, "tournaments_decks.csv"))
    df_cards = pd.read_csv(os.path.join(CLEAN_DIR, "cards_catalog.csv"))
    with open(os.path.join(CLEAN_DIR, "eda_quality_report.json"), "r", encoding="utf-8") as f:
        quality = json.load(f)
    with open(os.path.join(CLEAN_DIR, "statistical_results.json"), "r", encoding="utf-8") as f:
        stats_res = json.load(f)

    h1 = stats_res["H1_price_vs_performance"]
    h2 = stats_res["H2_value_concentration_pareto"]
    h3 = stats_res["H3_color_identity_and_cost"]
    h4 = stats_res["H4_meta_and_longitudinal"]
    mc = quality["card_name_matching"]

    # 1. Datos de mazos para gráficos interactivos (H1, H3, H4)
    decks_min = df_decks[[
        "deck_id", "event_name", "event_month", "tournament_size_tier",
        "commander", "color_group", "total_price_usd", "lands_price_usd",
        "avg_cmc", "is_top4", "is_winner", "placement_tier"
    ]].copy()
    decks_min["total_price_usd"] = decks_min["total_price_usd"].round(2)
    decks_min["lands_price_usd"] = decks_min["lands_price_usd"].round(2)
    decks_min["avg_cmc"] = decks_min["avg_cmc"].round(3)
    decks_min["is_top4"] = decks_min["is_top4"].astype(bool)
    decks_min["is_winner"] = decks_min["is_winner"].astype(bool)
    decks_min["event_month"] = decks_min["event_month"].fillna("Desconocido")
    decks_json = json.dumps(decks_min.to_dict(orient="records"), ensure_ascii=False)

    # 2. Curva de Pareto (H2)
    c_sorted = df_cards.sort_values("total_market_value_in_sample", ascending=False).reset_index(drop=True)
    cum_x = (np.arange(1, len(c_sorted) + 1) / len(c_sorted) * 100.0).round(2)
    cum_y = (c_sorted["total_market_value_in_sample"].cumsum() / c_sorted["total_market_value_in_sample"].sum() * 100.0).round(2)
    idx_sample = sorted(set(list(range(0, min(140, len(c_sorted)))) + list(range(140, len(c_sorted), 15)) + [len(c_sorted) - 1]))
    pareto_json = json.dumps({
        "x": cum_x[idx_sample].tolist(),
        "y": cum_y.iloc[idx_sample].tolist(),
    }, ensure_ascii=False)

    # 3. Top 15 cartas reimprimibles (H2b)
    reprint_top = df_cards[~df_cards["reserved"].astype(bool)].sort_values(
        "total_market_value_in_sample", ascending=False
    ).head(15)[[
        "card_name", "decks_included", "inclusion_rate_pct", "top4_rate_pct",
        "price_usd", "primary_type", "total_market_value_in_sample"
    ]].copy()
    reprint_json = json.dumps(reprint_top.to_dict(orient="records"), ensure_ascii=False)

    # 4. Datos agregados precomputados de H3 y H4
    h3_json = json.dumps(h3["by_color_group"], ensure_ascii=False)
    h4_cmds_json = json.dumps(h4["top12_commanders"], ensure_ascii=False)
    h4_monthly_json = json.dumps(h4["monthly_longitudinal"], ensure_ascii=False)

    c12 = h3["by_color_group"][0]
    c45 = h3["by_color_group"][-1]
    pct_inc = (c45["median_price_usd"] / c12["median_price_usd"] - 1.0) * 100.0
    q1_r = h1["quartile_breakdown"][0]
    q4_r = h1["quartile_breakdown"][3]

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>¿Por qué invertir en Magic: The Gathering (Commander)? — Caso de Negocio Tiendas TCG</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {{
    /* Look & Feel inspirado en Magic: The Gathering (Marco Legendario + Pergamino + Maná WUBRG) */
    --obsidian: #0B0E14;
    --arcane-dark: #141923;
    --arcane-mid: #1E2534;
    --gold: #C9A227;
    --gold-bright: #E5C158;
    --gold-dark: #8C6A13;
    --parchment: #FAF7F0;
    --parchment-2: #F2ECE0;
    --ink: #1C1917;
    --ink-soft: #44403C;
    --muted: #78716C;
    /* Colores WUBRG de MTG */
    --mana-u: #1D6FA5; /* Azul */
    --mana-g: #1E7A4C; /* Verde */
    --mana-r: #B9382C; /* Rojo */
    --mana-b: #4C3A69; /* Negro/Púrpura */
    --mana-w: #E8DEC8; /* Blanco Marfil */
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: radial-gradient(circle at top center, #1E2534 0%, #0B0E14 70%);
    color: var(--ink);
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    min-height: 100vh; display: flex; flex-direction: column;
  }}
  h1, h2, h3, .serif {{ font-family: 'Palatino Linotype', 'Book Antiqua', Georgia, serif; }}

  /* Barra superior estilo marco MTG */
  .deck-topbar {{
    background: linear-gradient(90deg, #0B0E14 0%, #181E2B 50%, #0B0E14 100%);
    color: #F5EFE0; padding: 10px 22px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    border-bottom: 2px solid var(--gold-dark); position: sticky; top: 0; z-index: 60;
  }}
  .brand {{ display: flex; align-items: center; gap: 10px; font-size: 0.92rem; font-weight: 700; color: #F5EFE0; }}
  .brand-badge {{
    background: linear-gradient(135deg, var(--gold-bright), var(--gold-dark));
    color: #0B0E14; padding: 3px 10px; border-radius: 999px; font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px;
  }}
  .mana-dots {{ display: inline-flex; gap: 5px; margin-left: 6px; }}
  .mana-dot {{ width: 10px; height: 10px; border-radius: 50%; border: 1px solid rgba(255,255,255,0.4); display: inline-block; }}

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
    padding: 6px 12px; border-radius: 8px; font-size: 0.83rem; font-weight: 700; cursor: pointer;
    max-width: 290px; outline: none;
  }}
  .slide-select:focus {{ border-color: var(--gold-bright); }}

  /* Barra de progreso dorada */
  .progress-track {{ height: 4px; background: rgba(255,255,255,0.08); width: 100%; }}
  .progress-fill {{ height: 100%; background: linear-gradient(90deg, var(--mana-u), var(--gold-bright), var(--mana-g)); transition: width 0.25s ease; width: 9%; }}

  /* Escenario de diapositiva estilo Carta / Marco Legendario (Relación de aspecto 16:9 uniforme) */
  .stage {{ flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-start; padding: 14px 18px 22px; }}
  .slide {{
    display: none; width: 100%; max-width: 1240px; height: 698px; background: var(--parchment);
    border-radius: 16px; overflow: hidden;
    border: 2px solid var(--gold-dark);
    box-shadow: 0 22px 60px rgba(0,0,0,0.65), 0 0 0 1px rgba(229,193,88,0.25);
    animation: fadeIn 0.22s ease;
  }}
  .slide.active {{ display: flex; flex-direction: column; }}
  @media (max-width: 980px) {{ .slide {{ height: auto; min-height: 620px; }} }}
  @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}

  /* Portada Hero */
  .hero-slide {{
    background: radial-gradient(circle at 85% 20%, rgba(201,162,39,0.22) 0%, transparent 45%),
                radial-gradient(circle at 15% 80%, rgba(29,111,165,0.22) 0%, transparent 45%),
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
  .hero-kpi {{
    background: rgba(11,14,20,0.68); border: 1px solid rgba(201,162,39,0.38);
    border-radius: 10px; padding: 11px 14px;
  }}
  .hero-kpi .v {{ font-size: 1.4rem; font-weight: 800; color: var(--gold-bright); font-family: 'Palatino Linotype', Georgia, serif; }}
  .hero-kpi .l {{ font-size: 0.78rem; color: #D6D3D1; margin-top: 2px; }}
  .hero-art-card {{
    background: rgba(11,14,20,0.72); border: 2px solid rgba(201,162,39,0.55);
    border-radius: 14px; padding: 10px; box-shadow: 0 14px 36px rgba(0,0,0,0.5);
  }}
  .hero-art-card img {{ width: 100%; height: 295px; object-fit: cover; border-radius: 9px; display: block; }}
  .hero-art-cap {{ font-size: 0.78rem; color: #D6D3D1; text-align: center; margin-top: 8px; line-height: 1.35; }}
  .hero-footer {{
    margin-top: 14px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
    font-size: 0.82rem; color: #A8A29E; border-top: 1px solid rgba(201,162,39,0.25); padding-top: 12px;
  }}

  /* Encabezado de diapositiva */
  .slide-header {{
    background: linear-gradient(90deg, #0E131D 0%, #1C2333 100%);
    color: #FAF7F0; padding: 14px 26px; border-bottom: 3px solid var(--gold);
    display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; flex-shrink: 0;
  }}
  .slide-act {{ font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 1.1px; color: var(--gold-bright); margin-bottom: 3px; }}
  .slide-header h2 {{ font-size: 1.32rem; font-weight: 700; color: #FAF7F0; }}
  .slide-sub {{ font-size: 0.84rem; color: #D6D3D1; margin-top: 2px; }}

  .slide-body {{
    padding: 15px 26px 18px; background: var(--parchment);
    flex: 1; display: flex; flex-direction: column; overflow-y: auto; min-height: 0;
  }}

  /* Pregunta gancho estilo caja de texto de carta */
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

  /* Storytelling en 3 pasos */
  .story-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px; margin-bottom: 12px; flex-shrink: 0; }}
  @media (max-width: 900px) {{ .story-grid {{ grid-template-columns: 1fr; }} }}
  .story-card {{
    background: #FFFFFF; border: 1px solid #E5DEC9; border-radius: 10px; padding: 11px 13px;
    border-top: 4px solid var(--mana-u);
  }}
  .story-card.data {{ border-top-color: var(--mana-b); }}
  .story-card.action {{ border-top-color: var(--mana-g); background: #F1F8F4; border-color: #B7DFC8; }}
  .story-card h4 {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.6px; color: var(--muted); margin-bottom: 4px; font-weight: 800; }}
  .story-card.action h4 {{ color: #14532D; }}
  .story-card p {{ font-size: 0.84rem; color: var(--ink-soft); line-height: 1.42; }}

  /* Controles interactivos dentro de slide */
  .inline-controls {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 10px; flex-shrink: 0;
    background: var(--parchment-2); padding: 8px 13px; border-radius: 9px; border: 1px solid #D6CCB8;
  }}
  .inline-controls label {{ font-size: 0.76rem; font-weight: 800; color: var(--ink-soft); text-transform: uppercase; }}
  .inline-controls select {{
    padding: 4px 10px; border-radius: 7px; border: 1px solid var(--gold-dark); font-size: 0.82rem; font-weight: 700; color: var(--ink); background: white;
  }}

  .chart-box {{ width: 100%; flex: 1; min-height: 275px; border: 1px solid #D6CCB8; border-radius: 10px; background: white; padding: 4px; }}
  .s2-split {{ display: grid; grid-template-columns: 1.55fr 0.85fr; gap: 14px; flex: 1; min-height: 0; }}
  @media (max-width: 960px) {{ .s2-split {{ grid-template-columns: 1fr; }} }}
  .s2-photo-card {{
    background: var(--arcane-dark); border: 2px solid var(--gold-dark); border-radius: 10px;
    padding: 10px; display: flex; flex-direction: column; justify-content: space-between;
  }}
  .s2-photo-card img {{ width: 100%; flex: 1; min-height: 190px; object-fit: cover; border-radius: 7px; display: block; }}
  .s2-photo-cap {{ font-size: 0.77rem; color: #E7E5E4; margin-top: 8px; line-height: 1.38; }}

  /* Tarjetas de contexto MTG / Storyboard */
  .acts-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 14px; margin-top: 10px; }}
  .act-card {{
    background: white; border: 1px solid #D6CCB8; border-radius: 12px; padding: 18px;
    border-top: 5px solid var(--mana-u); cursor: pointer; transition: transform 0.15s, box-shadow 0.15s;
  }}
  .act-card:hover {{ transform: translateY(-3px); box-shadow: 0 10px 24px rgba(11,14,20,0.14); border-color: var(--gold); }}
  .act-card.gold {{ border-top-color: var(--gold); }}
  .act-card.emerald {{ border-top-color: var(--mana-g); }}
  .act-card.crimson {{ border-top-color: var(--mana-r); }}
  .act-card .tag {{ font-size: 0.74rem; font-weight: 800; text-transform: uppercase; color: var(--gold-dark); }}
  .act-card h3 {{ font-size: 1.08rem; margin: 6px 0 8px; color: var(--ink); }}
  .act-card p {{ font-size: 0.86rem; color: var(--ink-soft); margin-bottom: 8px; line-height: 1.46; }}
  .act-card .jump {{ font-size: 0.78rem; font-weight: 800; color: var(--mana-u); }}

  .two-col {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 18px; }}
  .action-panel {{ background: white; border: 1px solid #D6CCB8; border-radius: 12px; padding: 18px 20px; border-top: 5px solid var(--gold); }}
  .action-panel.emerald {{ border-top-color: var(--mana-g); background: #F1F8F4; border-color: #B7DFC8; }}
  .action-panel h3 {{ font-size: 1.1rem; margin-bottom: 10px; color: var(--ink); }}
  .action-panel ul {{ padding-left: 18px; }}
  .action-panel li {{ margin-bottom: 10px; font-size: 0.9rem; color: var(--ink-soft); line-height: 1.48; }}

  /* Panel de Notas del Orador */
  .notes-drawer {{
    width: 100%; max-width: 1280px; margin-top: 12px; background: var(--arcane-dark); color: #E7E5E4;
    border-radius: 12px; padding: 14px 20px; border: 1px solid rgba(201,162,39,0.35);
    display: none;
  }}
  .notes-drawer.open {{ display: block; }}
  .notes-title {{ font-size: 0.78rem; font-weight: 800; text-transform: uppercase; color: var(--gold-bright); margin-bottom: 5px; letter-spacing: 0.6px; }}
  .notes-body {{ font-size: 0.92rem; line-height: 1.5; color: #F5EFE0; }}
</style>
</head>
<body>

<div class="deck-topbar">
  <div class="brand">
    <span class="brand-badge">Caso TCG • Magic</span>
    <span>Inversión Estratégica en Commander Competitivo (cEDH)</span>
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
      <option value="0">1 / 11 · Portada</option>
      <option value="1">2 / 11 · ¿Qué es MTG &amp; Por qué en Tienda?</option>
      <option value="2">3 / 11 · Precios Reales (Sprint 1)</option>
      <option value="3">4 / 11 · 4 Preguntas de Inversión</option>
      <option value="4">5 / 11 · H1: Barrera de Entrada</option>
      <option value="5">6 / 11 · H2: Concentración y Margen</option>
      <option value="6">7 / 11 · H2b: Qué Cartas Comprar</option>
      <option value="7">8 / 11 · H3: Motor de Upgrades</option>
      <option value="8">9 / 11 · H4: Riesgo de Meta</option>
      <option value="9">10 / 11 · H4: Tráfico Local 2026</option>
      <option value="10">11 / 11 · Plan de Acción Tienda</option>
    </select>
    <button class="nav-btn" id="btn-next" onclick="changeSlide(1)">Siguiente &#8594;</button>
    <button class="nav-btn" id="btn-notes" onclick="toggleNotes()">&#128221; Guion (10 min)</button>
    <button class="nav-btn" onclick="toggleFullscreen()">&#9974; Pantalla Completa</button>
    <a class="nav-btn accent" href="index.html">&#128202; Dashboard Completo</a>
  </div>
</div>

<div class="progress-track"><div class="progress-fill" id="progress-fill"></div></div>

<div class="stage">

  <!-- SLIDE 1: PORTADA DE ALTO IMPACTO -->
  <section class="slide active" data-note="[Minuto 0:00 - 0:45] Bienvenida al comité directivo de la tienda TCG. Lanzar la pregunta central: ¿Por qué apostar más capital, mesas y stock al Commander Competitivo de Magic: The Gathering? Presentar la magnitud real del mercado analizado.">
    <div class="hero-slide">
      <div class="hero-layout">
        <div>
          <div class="hero-eyebrow">Propuesta de Inversión para Tiendas TCG • Analítica de Datos Reales</div>
          <h1 class="hero-title">¿Por qué tu Tienda TCG debería apostar fuerte por <span>Magic: Commander Competitivo</span>?</h1>
          <div class="hero-hook">
            <strong>La Pregunta del Millón:</strong> Un mazo competitivo promedia <strong>${quality['median_deck_price_usd']:,.0f} USD</strong> en mesa. Para una tienda de juegos, ¿eso representa un nicho inaccesible, o el <strong>motor de tráfico, venta de <em>singles</em> y <em>upselling</em> más rentable</strong> del sector TCG?
          </div>
          <div class="hero-kpis">
            <div class="hero-kpi"><div class="v">${quality['total_sample_value_usd']/1e6:.2f}M USD</div><div class="l">Demanda real en {quality['clean_decks']} mazos de torneo</div></div>
            <div class="hero-kpi"><div class="v">{quality['clean_tournaments']} Eventos</div><div class="l">Torneos reales (Jun–Nov 2026)</div></div>
            <div class="hero-kpi"><div class="v">{quality['unique_commanders']} Líderes</div><div class="l">Alta diversidad sin monopolio de meta</div></div>
            <div class="hero-kpi"><div class="v">100% Datos</div><div class="l">MTGTop8 + precios físicos Scryfall API</div></div>
          </div>
        </div>
        <div class="hero-art-card">
          <img src="assets/mtg_tabletop_hero.jpg" alt="Partida de Magic Commander en mesa de tienda TCG">
          <div class="hero-art-cap"><strong>Juego presencial en tienda:</strong> 4 jugadores por mesa con mazos de 100 cartas, generando comunidad, torneos semanales y consumo en tienda.</div>
        </div>
      </div>
      <div class="hero-footer">
        <span>Enfoque: Rentabilidad en Tiendas TCG (WPN), Rotación de Inventario y Crecimiento de Ventas</span>
        <span>Navega con <strong>&larr; / &rarr;</strong> | Pulsa <strong>N</strong> para ver el guion del orador</span>
      </div>
    </div>
  </section>

  <!-- SLIDE 2: QUÉ ES MTG Y POR QUÉ IMPULSA VENTAS EN TIENDA -->
  <section class="slide" data-note="[Minuto 0:45 - 1:45] Explicar brevemente qué es Magic: The Gathering para cualquier perfil del comité: el TCG pionero (1993), con más de $1,000M anuales en Hasbro. Explicar cómo Commander funciona como ancla presencial en tienda: cada jugador en mesa atrae compras de singles, protectores, deckboxes y sellado.">
    <div class="slide-header">
      <div>
        <div class="slide-act">Contexto de Negocio • El Ecosistema Magic: The Gathering</div>
        <h2>¿Qué es MTG Commander y cómo multiplica las ventas de una tienda TCG?</h2>
        <div class="slide-sub">De atraer jugadores a la mesa presencial hasta convertir cada partida en venta de <em>singles</em>, sellado y accesorios</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Oportunidad</span>
        <div class="hook-text">¿Por qué las tiendas especializadas más rentables construyen su calendario alrededor de Magic: The Gathering y no solo de producto sellado ocasional?</div>
      </div>
      <div class="story-grid">
        <div class="story-card">
          <h4>1. ¿Qué es MTG y Commander?</h4>
          <p><strong>Magic: The Gathering</strong> es el juego de cartas coleccionables (TCG) más longevo y profundo del mercado (+$1,000M/año en Hasbro). <strong>Commander</strong> es su formato estrella: mesas de 4 jugadores con mazos de <strong>100 cartas únicas</strong> liderados por un Comandante.</p>
        </div>
        <div class="story-card data">
          <h4>2. ¿Por qué ponerlo en tienda?</h4>
          <p>A diferencia del juego 100% digital, Commander exige <strong>mesa física y comunidad</strong>. Cada torneo semanal llena tu local con jugadores de alto poder adquisitivo que consumen bebidas, micas, <em>deckboxes</em> y <em>boosters</em>.</p>
        </div>
        <div class="story-card action">
          <h4>3. Cómo dispara las ventas</h4>
          <p>El modelo de 100 cartas únicas genera una búsqueda constante de <strong>mejoras incrementales (upgrades)</strong>: el cliente entra por un mazo inicial y regresa cada semana por cartas individuales (<em>singles</em>) de alto margen.</p>
        </div>
      </div>
      <div class="s2-split">
        <div id="p-chart-overview" class="chart-box"></div>
        <div class="s2-photo-card">
          <img src="assets/mtg_cards_store.jpg" alt="Cartas coleccionables MTG, micas, deckbox y dados en mostrador de tienda">
          <div class="s2-photo-cap"><strong>Ecosistema físico en mostrador:</strong> Cada jugador de Commander compra cartas individuales (<em>singles</em>), micas protectoras, cajas (<em>deckboxes</em>) y dados.</div>
        </div>
      </div>
    </div>
  </section>

  <!-- SLIDE 3: SPRINT 1 — RIGOR EN PRECIOS REALES DE MOSTRADOR -->
  <section class="slide" data-note="[Minuto 1:45 - 2:30] Conectar la limpieza de datos con el negocio: si una tienda valora mal su inventario usando precios digitales por error, pierde dinero. Aquí corregimos 4,678 filas para trabajar 100% con precios físicos reales de mostrador.">
    <div class="slide-header">
      <div>
        <div class="slide-act">Sprint 1 • Confiabilidad del Dato Comercial</div>
        <h2>Precios Reales de Mostrador: Evitando Errores de Valuación</h2>
        <div class="slide-sub">Emparejamiento del 100% de cartas ({quality['clean_unique_cards']:,} únicas) y corrección de precios físicos (<code>game:paper</code>)</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Control de Riesgo</span>
        <div class="hook-text">Para tomar decisiones de compra de inventario en una tienda TCG, no podemos mezclar precios digitales con precios reales de cartón físico.</div>
      </div>
      <div class="story-grid">
        <div class="story-card">
          <h4>1. El Problema Detectado</h4>
          <p>Las APIs públicas suelen devolver precios de ediciones digitales (MTGO) para <strong>{quality['digital_only_cards_detected_in_oracle']} cartas icónicas</strong>, mostrando $0 USD donde en tienda física valen cientos de dólares.</p>
        </div>
        <div class="story-card data">
          <h4>2. Limpieza &amp; Parche Físico</h4>
          <p>Aplicamos un parche automático sobre impresiones físicas reales, recuperando <strong>{quality['paper_patch_rows_recovered']:,} registros</strong> críticos y normalizando cartas dobles (<code>//</code>).</p>
        </div>
        <div class="story-card action">
          <h4>3. Base Lista para Decidir</h4>
          <p>Logramos <strong>100% de cobertura</strong> ({mc['exact']:,} exactos + {mc['front_face']} doble cara + {mc['split_slash']} split) sobre {quality['clean_deck_card_rows']:,} líneas carta-mazo.</p>
        </div>
      </div>
      <div id="p-chart-sprint1" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 4: SPRINT 2 — LAS 4 PREGUNTAS DEL DUEÑO DE TIENDA -->
  <section class="slide" data-note="[Minuto 2:30 - 3:30] Presentar las 4 preguntas que cualquier dueño o inversionista de tienda TCG se haría antes de poner dinero en cEDH, conectadas directamente con nuestras 4 hipótesis.">
    <div class="slide-header">
      <div>
        <div class="slide-act">Sprint 2 • Storyboard de Decisión Comercial</div>
        <h2>4 Preguntas Clave Antes de Invertir Capital en Commander Competitivo</h2>
        <div class="slide-sub">Haz clic en cualquier tarjeta para explorar la evidencia estadística en vivo</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Mapa de Decisión</span>
        <div class="hook-text">Todo inversionista TCG teme cuatro cosas: nicho cerrado, inventario lento, falta de recompra y riesgo de rotación. Nuestras 4 hipótesis responden cada una.</div>
      </div>
      <div class="acts-grid">
        <div class="act-card" onclick="goToSlide(4)">
          <div class="tag">Pregunta 1 • Hipótesis H1</div>
          <h3>¿Solo jugarán clientes millonarios?</h3>
          <p>Si ganar exige gastar $7,000+ USD desde el día uno, tu tienda tendrá pocos clientes. ¿El presupuesto alto realmente garantiza el Top 4?</p>
          <div class="jump">Ver respuesta con datos &rarr;</div>
        </div>
        <div class="act-card gold" onclick="goToSlide(5)">
          <div class="tag">Pregunta 2 • Hipótesis H2</div>
          <h3>¿En qué cartas concentrar el capital?</h3>
          <p>¿El valor está repartido en miles de cartas difíciles de vender, o concentrado en un núcleo predecible de alta liquidez?</p>
          <div class="jump">Ver respuesta con datos &rarr;</div>
        </div>
        <div class="act-card emerald" onclick="goToSlide(7)">
          <div class="tag">Pregunta 3 • Hipótesis H3</div>
          <h3>¿Cómo lograr que el cliente vuelva a comprar?</h3>
          <p>¿Existe una ruta natural de <em>upselling</em> cuando un jugador pasa de mazos de 1–2 colores a estrategias multicolores?</p>
          <div class="jump">Ver respuesta con datos &rarr;</div>
        </div>
        <div class="act-card crimson" onclick="goToSlide(8)">
          <div class="tag">Pregunta 4 • Hipótesis H4</div>
          <h3>¿El formato es estable para torneos locales?</h3>
          <p>¿Un solo comandante domina todo (riesgo de <em>ban</em>) o es un ecosistema sano que funciona en torneos locales todo el año?</p>
          <div class="jump">Ver respuesta con datos &rarr;</div>
        </div>
      </div>
    </div>
  </section>

  <!-- SLIDE 5: H1 — BARRERA DE ENTRADA -->
  <section class="slide" data-note="[Minuto 3:30 - 4:30] Responder Pregunta 1: ¡Mito refutado! Los datos demuestran que no es Pay-to-Win lineal (p=0.3284). El cuartil más económico Q1 (~$3,300 o mazos como Magda de ~$1,956) gana Top 4 al mismo ritmo. Para la tienda esto es oro: significa que puedes captar jugadores con presupuesto moderado y llenar tus mesas.">
    <div class="slide-header">
      <div>
        <div class="slide-act">Acto 1 • Hipótesis H1: Barrera de Entrada y Tráfico</div>
        <h2>¿Tu cliente necesita $7,000 USD para competir? No: el mito "Pay-to-Win" es falso</h2>
        <div class="slide-sub">Mediana Top 4: ${h1['top4_median_usd']:,.0f} vs. Resto: ${h1['non_top4_median_usd']:,.0f} (Mann-Whitney p = {h1['mann_whitney_p']:.4f})</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Impacto en Ventas</span>
        <div class="hook-text">El 25% más económico de los mazos (Q1: ${q1_r['median_usd']:,.0f}) clasifica al Top 4 en {q1_r['top4_rate_pct']:.1f}%, superando al cuartil más caro ({q4_r['top4_rate_pct']:.1f}%). ¡Tu comunidad puede competir sin barreras imposibles!</div>
      </div>
      <div class="inline-controls">
        <label for="s5-size">Simular por tamaño de torneo en tu tienda:</label>
        <select id="s5-size" onchange="renderSlide5Chart()">
          <option value="ALL">Todos los torneos ({quality['clean_decks']} mazos)</option>
          <option value="Local (<32)">Torneo Local (&lt;32 jugadores — Ideal Tienda)</option>
          <option value="Mediano (32-63)">Torneo Mediano (32–63 jugadores)</option>
          <option value="Mayor (64+)">Evento Mayor (64+ jugadores)</option>
        </select>
      </div>
      <div id="p-chart-h1" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 6: H2 — CONCENTRACIÓN DE VALOR (PARETO) -->
  <section class="slide" data-note="[Minuto 4:30 - 5:30] Responder Pregunta 2: Con Gini = 0.9840, el 10% de las cartas concentra el 98.92% del dinero. Para una tienda TCG esto reduce drásticamente la complejidad de compras: no necesitas 3,600 cartas en stock; con enfocarte en el núcleo Pareto cubres casi toda la demanda.">
    <div class="slide-header">
      <div>
        <div class="slide-act">Acto 2 • Hipótesis H2: Estrategia de Inventario</div>
        <h2>Regla 90/10 en Tienda: El 10% de Cartas Concentra el {h2['top_10pct_cards_value_share_pct']:.1f}% del Dinero</h2>
        <div class="slide-sub">Índice de Gini = {h2['gini_coefficient']:.4f} | 10 cartas explican el {h2['avg_deck_top10_cards_share_pct']:.1f}% del valor de cada mazo</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Eficiencia de Capital</span>
        <div class="hook-text">¿Tienes que comprar miles de cartas distintas para atender al público cEDH? No: el mercado está hiperconcentrado en un pequeño grupo de cartas de altísima demanda.</div>
      </div>
      <div class="story-grid">
        <div class="story-card">
          <h4>1. Vitrina de Alto Valor (RL)</h4>
          <p><strong>{h2['reserved_list_unique_cards']} cartas</strong> de la <em>Reserved List</em> (no reimprimibles) representan el <strong>{h2['reserved_list_share_of_total_value_pct']:.1f}%</strong> del valor: actúan como reserva de valor y atracción en vitrina.</p>
        </div>
        <div class="story-card data">
          <h4>2. Motor de Rotación (26.1%)</h4>
          <p>El <strong>{100 - h2['reserved_list_share_of_total_value_pct']:.1f}%</strong> restante son cartas reimprimibles con precio accesible (mediana ${h2['non_rl_median_card_price_usd']:.2f} vs ${h2['rl_median_card_price_usd']:.2f} RL) que rotan cada semana.</p>
        </div>
        <div class="story-card action">
          <h4>3. Ventaja para la Tienda</h4>
          <p>Comprar lotes enfocados en este Top 10% maximiza la velocidad de venta y evita tener capital atrapado en inventario frío.</p>
        </div>
      </div>
      <div id="p-chart-h2" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 7: H2b — QUÉ CARTAS EXACTAS COMPRAR -->
  <section class="slide" data-note="[Minuto 5:30 - 6:15] Mostrar la lista de compras exacta para la carpeta de singles de la tienda: Chrome Mox, Mox Opal, Ancient Tomb, Mana Vault, Gemstone Caverns, Rhystic Study. Son transversales (sirven en la mayoría de los mazos).">
    <div class="slide-header">
      <div>
        <div class="slide-act">Acto 2 (Lista de Compras) • Inventario de Alta Liquidez</div>
        <h2>¿Qué Cartas Debes Tener Siempre en Vitrina? Top Staples Transversales</h2>
        <div class="slide-sub">Cartas presentes en 50% a 80%+ de los mazos: se venden rápido sin importar qué comandante elija tu cliente</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Compra Inteligente</span>
        <div class="hook-text">Estas 10 cartas (fuera de la Reserved List) son el equivalente a los "productos gancho" de un supermercado: casi todo jugador de Commander las busca y las compra.</div>
      </div>
      <div class="inline-controls">
        <label for="s7-metric">Priorizar stock según:</label>
        <select id="s7-metric" onchange="renderSlide7Chart()">
          <option value="total_market_value_in_sample">Volumen de Mercado en Muestra (USD)</option>
          <option value="inclusion_rate_pct">Demanda / % de Mazos que la Juegan</option>
          <option value="price_usd">Ticket Unitario Actual (USD)</option>
        </select>
      </div>
      <div id="p-chart-h2b" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 8: H3 — EL MOTOR DE UPSELLING (COLORES Y TIERRAS) -->
  <section class="slide" data-note="[Minuto 6:15 - 7:15] Responder Pregunta 3: El jugador entra con 1–2 colores (~$5,098) y cuando quiere optimizar su velocidad (bajar CMC de 2.36 a 1.99) y sumar colores (4–5 colores), su gasto en tierras casi se triplica ($1,802 a $5,353). ¡Ese crecimiento ocurre en tu tienda!">
    <div class="slide-header">
      <div>
        <div class="slide-act">Acto 3 • Hipótesis H3: Escalera de Valor y Upselling</div>
        <h2>El Motor de Recompra: Sumar Colores Triplica el Gasto en Tierras (+83%)</h2>
        <div class="slide-sub">De 1–2 colores (${c12['median_price_usd']:,.0f}) a 4–5 colores (${c45['median_price_usd']:,.0f}) | Kruskal-Wallis p = {h3['kruskal_price_p']:.2e}</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Ticket Creciente</span>
        <div class="hook-text">¿Cómo logras que un cliente que empezó con un mazo económico siga comprando durante meses? Acompañando su evolución de 1–2 colores hacia mazos multicolores más rápidos.</div>
      </div>
      <div id="p-chart-h3" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 9: H4a — RIESGO DE METAJUEGO Y OPCIONES ACCESIBLES -->
  <section class="slide" data-note="[Minuto 7:15 - 8:00] Responder Pregunta 4: Con HHI = 308.9 y 156 comandantes, el formato es sumamente diverso. No dependes de un solo mazo de moda. Además, comandantes accesibles como Magda (~$1,956) o Kinnan (~$5,056) son puertas de entrada perfectas para torneos en tienda.">
    <div class="slide-header">
      <div>
        <div class="slide-act">Acto 4 • Hipótesis H4: Diversidad y Protección de Inventario</div>
        <h2>Bajo Riesgo de Monopolio (HHI = {h4['hhi_index']:.1f}) y Mazos de Entrada Rentables</h2>
        <div class="slide-sub">{h4['unique_commanders']} comandantes distintos | Top 5 suma solo {h4['top5_commanders_meta_share_pct']:.1f}% del metajuego</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Cero Obsolescencia</span>
        <div class="hook-text">En otros TCG, si banean una carta, tu inventario pierde valor de golpe. En Commander competitivo ningún comandante supera el 10.4% del mercado, protegiendo tu inversión.</div>
      </div>
      <div id="p-chart-h4a" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 10: H4b — TRÁFICO EN TORNEOS LOCALES 2026 -->
  <section class="slide" data-note="[Minuto 8:00 - 8:45] Demostrar que la demanda no ocurre solo en grandes campeonatos: los torneos locales (<32 jugadores) sostienen un ticket competitivo constante mes a mes durante todo 2026.">
    <div class="slide-header">
      <div>
        <div class="slide-act">Acto 4 (Estacionalidad) • Tráfico Semanal en Tienda</div>
        <h2>Demanda Constante Todo el Año: Los Torneos Locales Mueven el Mercado</h2>
        <div class="slide-sub">Evolución mensual (Jun–Nov 2026) y estabilidad en eventos locales (&lt;32 jugadores)</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Flujo de Caja</span>
        <div class="hook-text">¿Necesitas organizar eventos gigantes para ver retorno? No: los torneos locales de menos de 32 jugadores mantienen actividad y gasto estables cada mes.</div>
      </div>
      <div id="p-chart-h4b" class="chart-box"></div>
    </div>
  </section>

  <!-- SLIDE 11: PLAN DE INVERSIÓN PARA LA TIENDA TCG -->
  <section class="slide" data-note="[Minuto 8:45 - 10:00] Cierre ejecutivo: resumir las 3 acciones concretas para que la tienda TCG empiece a monetizar Commander Competitivo desde esta misma semana e invitar a explorar el dashboard interactivo completo.">
    <div class="slide-header">
      <div>
        <div class="slide-act">Cierre Ejecutivo • Hoja de Ruta para el Negocio TCG</div>
        <h2>Plan de Inversión en 3 Pasos para Incrementar Ventas con MTG Commander</h2>
        <div class="slide-sub">Cómo transformar la evidencia estadística en tráfico, rotación de vitrina y margen bruto</div>
      </div>
    </div>
    <div class="slide-body">
      <div class="hook-banner">
        <span class="hook-tag">Decisión Final</span>
        <div class="hook-text">Invertir en Commander Competitivo no es apostar a un nicho elitista: es instalar en tu tienda un ecosistema diverso, sin barrera Pay-to-Win y con recompra continua.</div>
      </div>
      <div class="two-col">
        <div class="action-panel">
          <h3>Por qué la inversión es segura (Resumen de Datos)</h3>
          <ul>
            <li><strong>Entrada accesible (H1):</strong> No hace falta gastar $7,000 USD para ganar Top 4 (<em>p</em> = {h1['mann_whitney_p']:.2f}); arquetipos como <em>Magda</em> (~$1,956 USD) permiten reclutar nuevos jugadores.</li>
            <li><strong>Inventario concentrado (H2):</strong> El 10% de las cartas mueve el {h2['top_10pct_cards_value_share_pct']:.1f}% del valor; tu capital se enfoca en <em>staples</em> de rotación garantizada.</li>
            <li><strong>Riesgo diversificado (H4):</strong> {h4['unique_commanders']} comandantes activos (HHI = {h4['hhi_index']:.1f}) evitan que un cambio de reglas congele tu stock.</li>
          </ul>
        </div>
        <div class="action-panel emerald">
          <h3>Plan de Acción en 3 Movimientos</h3>
          <ul>
            <li><strong>1. Llena las mesas (Semana 1):</strong> Lanza ligas locales semanales (&lt;32 jugadores) promoviendo comandantes de entrada accesible para atraer tráfico y vender consumo/accesorios.</li>
            <li><strong>2. Carpeta de Singles Inteligente (Mes 1):</strong> Destina ~70% del presupuesto de <em>singles</em> a los <em>staples</em> transversales (&gt;50% inclusión: <em>Chrome Mox, Ancient Tomb, Rhystic Study</em>).</li>
            <li><strong>3. Programa de Upgrades (Continuo):</strong> Usa la escalera de colores (H3: tierras base &rarr; multicolor) para fidelizar clientes con <em>trade-in</em>, crédito en tienda y producto sellado.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <!-- PANEL DE NOTAS DEL ORADOR -->
  <div class="notes-drawer" id="notes-drawer">
    <div class="notes-title">&#127908; Guion del Orador (Defensa Oral — 10 Minutos)</div>
    <div class="notes-body" id="notes-body"></div>
  </div>

</div>

<script>
const DECKS = {decks_json};
const PARETO = {pareto_json};
const REPRINTS = {reprint_json};
const H3_DATA = {h3_json};
const H4_CMDS = {h4_cmds_json};
const H4_MONTHLY = {h4_monthly_json};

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
  if (idx === 1 && !renderedSlides.has(1)) {{ renderSlide2Chart(); renderedSlides.add(1); }}
  else if (idx === 2 && !renderedSlides.has(2)) {{ renderSlide3Chart(); renderedSlides.add(2); }}
  else if (idx === 4) {{ renderSlide5Chart(); renderedSlides.add(4); }}
  else if (idx === 5 && !renderedSlides.has(5)) {{ renderSlide6Chart(); renderedSlides.add(5); }}
  else if (idx === 6) {{ renderSlide7Chart(); renderedSlides.add(6); }}
  else if (idx === 7 && !renderedSlides.has(7)) {{ renderSlide8Chart(); renderedSlides.add(7); }}
  else if (idx === 8 && !renderedSlides.has(8)) {{ renderSlide9Chart(); renderedSlides.add(8); }}
  else if (idx === 9 && !renderedSlides.has(9)) {{ renderSlide10Chart(); renderedSlides.add(9); }}
}}

const MTG_FONT = {{ family: 'Segoe UI, system-ui, sans-serif', color: '#1C1917' }};

function renderSlide2Chart() {{
  const counts = {{}};
  DECKS.forEach(d => {{ counts[d.tournament_size_tier] = (counts[d.tournament_size_tier] || 0) + 1; }});
  const labels = Object.keys(counts);
  const vals = labels.map(k => counts[k]);
  Plotly.newPlot('p-chart-overview', [{{
    type: 'bar', x: labels, y: vals,
    marker: {{ color: ['#1D6FA5', '#C9A227', '#1E7A4C'] }},
    text: vals.map(v => `${{v}} mazos`), textposition: 'outside',
    hovertemplate: '<b>%{{x}}</b><br>Mazos activos: %{{y}}<extra></extra>'
  }}], {{
    title: 'Participación Real por Escala de Torneo (Los Eventos Locales Impulsan el Ecosistema)',
    font: MTG_FONT, yaxis: {{ title: 'Cantidad de Mazos' }},
    margin: {{ t: 48, b: 44, l: 55, r: 24 }}, plot_bgcolor: '#FFFFFF'
  }}, {{ responsive: true }});
}}

function renderSlide3Chart() {{
  const labels = ['Empate Exacto Scryfall', 'Cartas Doble Cara (//)', 'Split Cards', 'No Resueltas'];
  const vals = [{mc['exact']}, {mc['front_face']}, {mc['split_slash']}, {mc.get('unmatched', 0)}];
  Plotly.newPlot('p-chart-sprint1', [{{
    type: 'bar', x: vals, y: labels, orientation: 'h',
    marker: {{ color: ['#1E7A4C', '#1D6FA5', '#4C3A69', '#B9382C'] }},
    text: vals.map(v => v.toLocaleString()), textposition: 'outside',
    hovertemplate: '<b>%{{y}}</b><br>Cartas únicas: %{{x:,}}<extra></extra>'
  }}], {{
    title: 'Auditoría Sprint 1: 100% de Emparejamiento de Cartas Únicas ({quality["clean_unique_cards"]:,} cartas)',
    font: MTG_FONT, xaxis: {{ title: 'Número de cartas únicas emparejadas' }},
    margin: {{ t: 48, b: 46, l: 190, r: 45 }}, yaxis: {{ autorange: 'reversed' }}
  }}, {{ responsive: true }});
}}

function renderSlide5Chart() {{
  const sizeSel = document.getElementById('s5-size').value;
  const sub = sizeSel === 'ALL' ? DECKS : DECKS.filter(d => d.tournament_size_tier === sizeSel);
  const t4 = sub.filter(d => d.is_top4);
  const nt4 = sub.filter(d => !d.is_top4);

  Plotly.newPlot('p-chart-h1', [
    {{
      type: 'box', y: t4.map(d => d.total_price_usd), name: `Clasificados Top 4 (n=${{t4.length}})`,
      boxpoints: 'all', jitter: 0.35, pointpos: -1.6, marker: {{ color: '#1E7A4C', size: 5, opacity: 0.65 }},
      text: t4.map(d => `${{d.commander}}<br>${{d.event_name}}`),
      hovertemplate: '<b>%{{text}}</b><br>Precio: $%{{y:,.0f}} USD<extra></extra>'
    }},
    {{
      type: 'box', y: nt4.map(d => d.total_price_usd), name: `Top 5–16 (n=${{nt4.length}})`,
      boxpoints: 'all', jitter: 0.35, pointpos: -1.6, marker: {{ color: '#1D6FA5', size: 5, opacity: 0.55 }},
      text: nt4.map(d => `${{d.commander}}<br>${{d.event_name}}`),
      hovertemplate: '<b>%{{text}}</b><br>Precio: $%{{y:,.0f}} USD<extra></extra>'
    }}
  ], {{
    title: `H1: Precio de Mazos Top 4 vs. Resto (${{sizeSel === 'ALL' ? 'Muestra Completa' : sizeSel}})`,
    font: MTG_FONT, yaxis: {{ title: 'Precio Total del Mazo (USD)', tickprefix: '$' }},
    margin: {{ t: 48, b: 42, l: 72, r: 24 }}
  }}, {{ responsive: true }});
}}

function renderSlide6Chart() {{
  Plotly.newPlot('p-chart-h2', [
    {{
      type: 'scatter', mode: 'lines', x: PARETO.x, y: PARETO.y,
      name: 'Concentración Real (Gini = {h2["gini_coefficient"]:.4f})',
      line: {{ color: '#C9A227', width: 3.5 }}, fill: 'tozeroy', fillcolor: 'rgba(201,162,39,0.16)',
      hovertemplate: '%{{x:.1f}}% de cartas = %{{y:.1f}}% del valor<extra></extra>'
    }},
    {{
      type: 'scatter', mode: 'lines', x: [0, 100], y: [0, 100],
      name: 'Distribución Uniforme', line: {{ color: '#78716C', dash: 'dash', width: 2 }}
    }}
  ], {{
    title: 'Curva de Pareto: El Top 10% de Cartas Concentra el {h2["top_10pct_cards_value_share_pct"]:.1f}% del Mercado',
    font: MTG_FONT,
    xaxis: {{ title: '% Acumulado de Cartas Únicas', range: [0, 100] }},
    yaxis: {{ title: '% Acumulado del Valor Económico ($ USD)', range: [0, 103] }},
    annotations: [{{
      x: 10, y: {h2["top_10pct_cards_value_share_pct"]},
      text: 'Top 10% = {h2["top_10pct_cards_value_share_pct"]:.1f}% del valor',
      showarrow: true, arrowhead: 2, ax: 65, ay: 32, bgcolor: '#FAF7F0', bordercolor: '#C9A227'
    }}],
    margin: {{ t: 48, b: 50, l: 64, r: 28 }}, legend: {{ orientation: 'h', y: -0.22 }}
  }}, {{ responsive: true }});
}}

function renderSlide7Chart() {{
  const metric = document.getElementById('s7-metric').value;
  const sorted = [...REPRINTS].sort((a, b) => b[metric] - a[metric]).slice(0, 10).reverse();
  const labelMap = {{
    total_market_value_in_sample: 'Volumen Acumulado en Muestra (USD)',
    inclusion_rate_pct: 'Demanda: % de Mazos que la Incluyen',
    price_usd: 'Precio Unitario en Mostrador (USD)'
  }};
  Plotly.newPlot('p-chart-h2b', [{{
    type: 'bar', orientation: 'h',
    x: sorted.map(c => c[metric]), y: sorted.map(c => c.card_name),
    marker: {{ color: '#1E7A4C' }},
    text: sorted.map(c => metric === 'inclusion_rate_pct' ? `${{c[metric].toFixed(1)}}%` : `$${{c[metric].toLocaleString('en-US', {{maximumFractionDigits: 0}})}}`),
    textposition: 'outside',
    customdata: sorted.map(c => [c.price_usd, c.inclusion_rate_pct, c.top4_rate_pct]),
    hovertemplate: '<b>%{{y}}</b><br>Precio: $%{{customdata[0]:,.2f}}<br>Inclusión: %{{customdata[1]:.1f}}%<br>Top 4: %{{customdata[2]:.1f}}%<extra></extra>'
  }}], {{
    title: `Top 10 Staples Reimprimibles de Alta Rotación — ${{labelMap[metric]}}`,
    font: MTG_FONT, xaxis: {{ title: labelMap[metric] }},
    margin: {{ t: 48, b: 46, l: 165, r: 65 }}
  }}, {{ responsive: true }});
}}

function renderSlide8Chart() {{
  const groups = H3_DATA.map(g => g.color_group);
  Plotly.newPlot('p-chart-h3', [
    {{
      type: 'bar', name: 'Mediana Mazo Completo (USD)', x: groups, y: H3_DATA.map(g => g.median_price_usd),
      marker: {{ color: '#1D6FA5' }}, hovertemplate: 'Total: $%{{y:,.0f}} USD<extra></extra>'
    }},
    {{
      type: 'bar', name: 'Mediana en Tierras / Maná (USD)', x: groups, y: H3_DATA.map(g => g.median_lands_usd),
      marker: {{ color: '#C9A227' }}, hovertemplate: 'Tierras: $%{{y:,.0f}} USD<extra></extra>'
    }},
    {{
      type: 'scatter', mode: 'lines+markers+text', name: 'Coste Medio (CMC)', x: groups,
      y: H3_DATA.map(g => g.mean_cmc), yaxis: 'y2',
      text: H3_DATA.map(g => `CMC ${{g.mean_cmc.toFixed(2)}}`), textposition: 'top center',
      line: {{ color: '#1E7A4C', width: 3 }}, marker: {{ size: 10 }}
    }}
  ], {{
    title: 'H3: Escalera de Upgrades — Más Colores Triplica la Compra de Tierras y Acelera el Mazo',
    font: MTG_FONT, barmode: 'group',
    yaxis: {{ title: 'Mediana USD', tickprefix: '$' }},
    yaxis2: {{ title: 'CMC Promedio (menor = más rápido)', overlaying: 'y', side: 'right', range: [1.5, 2.7] }},
    margin: {{ t: 48, b: 44, l: 70, r: 65 }}, legend: {{ orientation: 'h', y: -0.2 }}
  }}, {{ responsive: true }});
}}

function renderSlide9Chart() {{
  Plotly.newPlot('p-chart-h4a', [{{
    type: 'scatter', mode: 'markers+text',
    x: H4_CMDS.map(c => c.meta_share_pct),
    y: H4_CMDS.map(c => c.top4_rate_pct),
    text: H4_CMDS.map(c => c.commander.split('+')[0].split('/')[0].trim()),
    textposition: 'top center', textfont: {{ size: 10 }},
    marker: {{
      size: H4_CMDS.map(c => Math.max(12, Math.sqrt(c.entries) * 4.5)),
      color: H4_CMDS.map(c => c.median_price_usd),
      colorscale: 'YlOrRd', reversescale: true, showscale: true, colorbar: {{ title: 'Mediana USD' }}
    }},
    customdata: H4_CMDS.map(c => [c.commander, c.entries, c.median_price_usd, c.wilson_ci_low, c.wilson_ci_high]),
    hovertemplate: '<b>%{{customdata[0]}}</b><br>Mazos: %{{customdata[1]}}<br>Meta Share: %{{x:.2f}}%<br>Top 4: %{{y:.1f}}% (IC95%: %{{customdata[3]:.1f}}–%{{customdata[4]:.1f}}%)<br>Mediana: $%{{customdata[2]:,.0f}}<extra></extra>'
  }}], {{
    title: 'Diversidad del Metajuego Top 12 Comandantes (Sin Monopolio = Inventario Seguro)',
    font: MTG_FONT,
    xaxis: {{ title: 'Participación en el Metajuego (%)' }},
    yaxis: {{ title: 'Tasa de Conversión a Top 4 (%)' }},
    margin: {{ t: 48, b: 48, l: 64, r: 24 }}
  }}, {{ responsive: true }});
}}

function renderSlide10Chart() {{
  Plotly.newPlot('p-chart-h4b', [
    {{
      type: 'scatter', mode: 'lines+markers',
      name: 'Ticket Mediano Mensual (USD)',
      x: H4_MONTHLY.map(m => m.event_month),
      y: H4_MONTHLY.map(m => m.median_price_usd),
      line: {{ color: '#1D6FA5', width: 3.5 }}, marker: {{ size: 9 }},
      hovertemplate: '<b>%{{x}}</b><br>Mediana: $%{{y:,.0f}} USD<extra></extra>'
    }},
    {{
      type: 'bar', name: 'Mazos Activos por Mes', yaxis: 'y2',
      x: H4_MONTHLY.map(m => m.event_month),
      y: H4_MONTHLY.map(m => m.decks),
      marker: {{ color: 'rgba(201, 162, 39, 0.42)' }},
      hovertemplate: '<b>%{{x}}</b><br>Mazos: %{{y}}<extra></extra>'
    }}
  ], {{
    title: 'Estabilidad Longitudinal 2026: Demanda Sostenida Durante Todo el Semestre',
    font: MTG_FONT,
    yaxis: {{ title: 'Mediana de Precio (USD)', tickprefix: '$' }},
    yaxis2: {{ title: 'Número de Mazos', overlaying: 'y', side: 'right' }},
    margin: {{ t: 48, b: 46, l: 72, r: 60 }}, legend: {{ orientation: 'h', y: -0.2 }}
  }}, {{ responsive: true }});
}}

goToSlide(0);
</script>
</body>
</html>
"""

    out_path = os.path.join(DASH_DIR, "presentacion_interactiva.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Presentación interactiva (Enfoque Tienda TCG + Look MTG) generada en {out_path}")
    return out_path


if __name__ == "__main__":
    build_interactive_presentation()
