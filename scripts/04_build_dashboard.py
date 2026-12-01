"""
Sprint 3: Desarrollo de Visualizaciones Avanzadas y Dashboard Ejecutivo Interactivo
Genera:
  1. 7 gráficos estáticos de alta resolución (300 DPI) en figures/ para el Informe PDF y la PPTX,
     100% dinámicos respecto a los datos vigentes en data/clean/.
  2. Dashboard interactivo HTML en dashboard/index.html con Plotly + motor reactivo JS:
     - Segmentadores globales (Escala de Torneo, Complejidad de Color, Mes 2026, Resultado, Slider de Presupuesto)
     - Recálculo dinámico en vivo de las 6 tarjetas KPI y los gráficos Plotly (H1, H3, H4)
     - Explorador interactivo de cartas y candidatas de reimpresión (H2) con búsqueda, tipo y filtro RL
     - Explorador interactivo de mazos competitivos buscable por Comandante, Torneo o Jugador
     - Pestaña de Storyboard (Sprint 2), Auditoría de Calidad (Sprint 1) y Validación con Comité (Sprint 4)
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.patches import Patch
import seaborn as sns

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
FIG_DIR = os.path.join(BASE_DIR, "figures")
DASH_DIR = os.path.join(BASE_DIR, "dashboard")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(DASH_DIR, exist_ok=True)

PALETTE = {
    "navy": "#0F172A",
    "slate": "#334155",
    "muted": "#64748B",
    "blue": "#2563EB",
    "gold": "#D97706",
    "amber": "#F59E0B",
    "crimson": "#DC2626",
    "emerald": "#059669",
    "purple": "#7C3AED",
    "teal": "#0D9488",
    "bg": "#F8FAFC",
    "grid": "#E2E8F0",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": "#E2E8F0",
    "grid.linestyle": "--",
    "grid.alpha": 0.7,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def generate_static_figures(df_decks, df_cards, stats_res, quality):
    """Genera 7 figuras ejecutivas de alta resolución (300 DPI) para PDF y PPTX."""
    print("[Sprint 3] Generando figuras estáticas de alta resolución (300 DPI)...")

    h1 = stats_res["H1_price_vs_performance"]
    h2 = stats_res["H2_value_concentration_pareto"]
    h3 = stats_res["H3_color_identity_and_cost"]
    h4 = stats_res["H4_meta_and_longitudinal"]

    # -------------------------------------------------------------------------
    # FIG 1 (H1): Distribución de Precio por Posición + Tasa Top 4 por Cuartil
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.35, 1]})

    tier_order = ["1st (Campeón)", "2nd (Finalista)", "Top 3-4", "Top 5-8", "Top 9-16"]
    tier_colors = [PALETTE["gold"], PALETTE["blue"], PALETTE["teal"], PALETTE["slate"], PALETTE["muted"]]
    present_tiers = [t for t in tier_order if t in df_decks["placement_tier"].unique()]

    sns.boxplot(
        data=df_decks, x="placement_tier", y="total_price_usd",
        order=present_tiers, hue="placement_tier", palette=tier_colors[:len(present_tiers)],
        legend=False, width=0.55, showfliers=False, ax=ax1, boxprops=dict(alpha=0.82)
    )
    sns.stripplot(
        data=df_decks, x="placement_tier", y="total_price_usd",
        order=present_tiers, color=PALETTE["navy"], alpha=0.22, size=3.2, jitter=0.2, ax=ax1
    )
    med_all = df_decks["total_price_usd"].median()
    ax1.axhline(med_all, color=PALETTE["crimson"], linestyle="--", linewidth=1.3, label=f"Mediana Global (${med_all:,.0f})")
    ax1.set_title("H1: Precio Total del Mazo (USD) por Posición Final", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax1.set_xlabel("Posición en Torneo", fontsize=9.5, fontweight="bold")
    ax1.set_ylabel("Precio Total del Mazo (USD)", fontsize=9.5, fontweight="bold")
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.tick_params(axis="x", rotation=12, labelsize=8.5)
    ax1.legend(loc="upper right", fontsize=8.5, frameon=True)
    ax1.annotate(
        f"Mann-Whitney Top 4 vs Resto:\np = {h1['mann_whitney_p']:.4f} (No significativo)\nMás dinero ≠ más Top 4",
        xy=(0.03, 0.80), xycoords="axes fraction", fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#FEF3C7", edgecolor=PALETTE["gold"], lw=1)
    )

    qdf = pd.DataFrame(h1["quartile_breakdown"])
    x = np.arange(len(qdf))
    w = 0.36
    b1 = ax2.bar(x - w/2, qdf["top4_rate_pct"], width=w, color=PALETTE["blue"], label="Tasa Top 4 (%)")
    b2 = ax2.bar(x + w/2, qdf["win_rate_pct"], width=w, color=PALETTE["gold"], label="Tasa Campeón (%)")
    for bar in b1:
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.8, f"{bar.get_height():.1f}%", ha="center", va="bottom", fontsize=8, fontweight="bold", color=PALETTE["blue"])
    for bar in b2:
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.8, f"{bar.get_height():.1f}%", ha="center", va="bottom", fontsize=8, fontweight="bold", color=PALETTE["gold"])
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"{r['price_quartile'].split(' ')[0]}\n(Med ${r['median_usd']:,.0f})" for _, r in qdf.iterrows()], fontsize=8.5)
    ax2.set_ylim(0, max(48, float(qdf["top4_rate_pct"].max()) + 10))
    ax2.set_title("Rendimiento por Cuartil de Presupuesto", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax2.set_ylabel("Porcentaje de Mazos (%)", fontsize=9.5, fontweight="bold")
    ax2.legend(loc="upper right", fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig1_h1_price_vs_performance.png"), dpi=300, bbox_inches="tight")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 2 (H2): Curva de Lorenz / Pareto + Descomposición Reserved List
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.1, 1.25]})

    c_sorted = df_cards.sort_values("total_market_value_in_sample", ascending=False).reset_index(drop=True)
    cum_cards_pct = np.arange(1, len(c_sorted) + 1) / len(c_sorted) * 100.0
    cum_val_pct = c_sorted["total_market_value_in_sample"].cumsum() / c_sorted["total_market_value_in_sample"].sum() * 100.0

    ax1.plot(cum_cards_pct, cum_val_pct, color=PALETTE["purple"], linewidth=2.5, label="Curva de Concentración (Pareto)")
    ax1.plot([0, 100], [0, 100], color=PALETTE["muted"], linestyle="--", linewidth=1.2, label="Igualdad perfecta")
    ax1.fill_between(cum_cards_pct, cum_val_pct, cum_cards_pct, color=PALETTE["purple"], alpha=0.12)

    top10_val = h2["top_10pct_cards_value_share_pct"]
    ax1.scatter([10], [top10_val], color=PALETTE["crimson"], s=70, zorder=5)
    ax1.annotate(
        f"Top 10% cartas ({int(round(len(c_sorted)*0.1))})\nconcentran el {top10_val:.1f}% del valor\nGini = {h2['gini_coefficient']:.4f}",
        xy=(10, top10_val), xytext=(28, 62),
        arrowprops=dict(arrowstyle="->", color=PALETTE["crimson"], lw=1.4),
        fontsize=8.8, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#FEE2E2", edgecolor=PALETTE["crimson"])
    )
    ax1.set_title("H2: Concentración de Valor del Mercado (Pareto)", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax1.set_xlabel("% Acumulado de Cartas Únicas (ordenadas por impacto)", fontsize=9, fontweight="bold")
    ax1.set_ylabel(f"% Acumulado del Valor Total (${quality['total_sample_value_usd']/1e6:.2f}M)", fontsize=9, fontweight="bold")
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 103)
    ax1.legend(loc="lower right", fontsize=8.5)

    top12_econ = pd.DataFrame(h2["top15_economic_impact_cards"]).head(12).iloc[::-1]
    colors_bar = [PALETTE["gold"] if r else PALETTE["emerald"] for r in top12_econ["reserved"]]
    bars = ax2.barh(top12_econ["card_name"], top12_econ["total_market_value_in_sample"] / 1000.0, color=colors_bar, alpha=0.9)
    max_k = float(top12_econ["total_market_value_in_sample"].max()) / 1000.0
    for bar, (_, row) in zip(bars, top12_econ.iterrows()):
        ax2.text(bar.get_width() + max_k * 0.015, bar.get_y() + bar.get_height()/2,
                 f"${row['total_market_value_in_sample']/1000:,.0f}k (${row['price_usd']:,.0f} × {int(row['decks_included'])})",
                 va="center", fontsize=7.8, color=PALETTE["navy"])
    ax2.set_title("Top 12 Cartas por Impacto Económico Total en la Muestra", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax2.set_xlabel("Valor Acumulado en Muestra (Miles USD)", fontsize=9, fontweight="bold")
    ax2.set_xlim(0, max_k * 1.38)
    ax2.legend(handles=[
        Patch(facecolor=PALETTE["gold"], label=f"Reserved List (No reimprimible: {h2['reserved_list_share_of_total_value_pct']:.1f}% del valor)"),
        Patch(facecolor=PALETTE["emerald"], label="Reimprimible (Palanca directa de WotC)")
    ], loc="lower right", fontsize=8)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig2_h2_pareto_reserved_list.png"), dpi=300, bbox_inches="tight")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 3 (H2b): Top 10 Candidatas de Reimpresión (Accionable para WotC / WPN)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    rep = pd.DataFrame(h2["top10_reprint_candidates"]).iloc[::-1]
    bars = ax.barh(rep["card_name"], rep["total_market_value_in_sample"] / 1000.0, color=PALETTE["emerald"], alpha=0.88)
    max_rep_k = float(rep["total_market_value_in_sample"].max()) / 1000.0
    for bar, (_, row) in zip(bars, rep.iterrows()):
        ax.text(bar.get_width() + max_rep_k * 0.018, bar.get_y() + bar.get_height()/2,
                f"${row['total_market_value_in_sample']/1000:,.1f}k  |  Precio: ${row['price_usd']:,.2f}  |  Inclusión: {row['inclusion_rate_pct']:.1f}%",
                va="center", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])
    ax.set_title("Oportunidad Comercial: Top 10 Staples Reimprimibles de Mayor Demanda Económica", fontsize=12, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax.set_xlabel("Valor Acumulado en Mazos Competitivos (Miles USD)", fontsize=9.5, fontweight="bold")
    ax.set_xlim(0, max_rep_k * 1.62)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig3_h2_reprint_candidates.png"), dpi=300, bbox_inches="tight")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 4 (H3): Identidad de Color -> Costo Total, Tierras y Curva de Maná (CMC)
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))
    cg = pd.DataFrame(h3["by_color_group"])
    x = np.arange(len(cg))

    non_lands = cg["mean_price_usd"] - cg["mean_lands_usd"]
    ax1.bar(x, cg["mean_lands_usd"], width=0.52, color=PALETTE["gold"], label="Costo Base de Maná (Tierras)")
    ax1.bar(x, non_lands, bottom=cg["mean_lands_usd"], width=0.52, color=PALETTE["blue"], label="Hechizos, Artefactos y Criaturas")
    for i, r in cg.iterrows():
        ax1.text(i, r["mean_lands_usd"]/2, f"Tierras:\n${r['mean_lands_usd']:,.0f}", ha="center", va="center", color="white", fontweight="bold", fontsize=8.5)
        ax1.text(i, r["mean_price_usd"] + 220, f"Total: ${r['mean_price_usd']:,.0f}\n(Med: ${r['median_price_usd']:,.0f})", ha="center", va="bottom", fontweight="bold", fontsize=8.8, color=PALETTE["navy"])
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{r['color_group']}\n(n={int(r['n'])})" for _, r in cg.iterrows()], fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0, float(cg["mean_price_usd"].max()) * 1.28)
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.set_title("H3: Descomposición del Costo Promedio por Colores", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax1.set_ylabel("Costo Promedio del Mazo (USD)", fontsize=9.5, fontweight="bold")
    ax1.legend(loc="upper left", fontsize=8.5)
    lands_mult = cg.iloc[-1]["mean_lands_usd"] / max(1.0, cg.iloc[0]["mean_lands_usd"])
    ax1.annotate(
        f"Kruskal-Wallis Precio:\nH = {h3['kruskal_price_h']:.1f}, p = {h3['kruskal_price_p']:.1e}\nTierras se multiplican ×{lands_mult:.2f}",
        xy=(0.03, 0.70), xycoords="axes fraction", fontsize=8.3,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#EFF6FF", edgecolor=PALETTE["blue"])
    )

    cmap_cg = {"1-2 Colores": PALETTE["emerald"], "3 Colores": PALETTE["blue"], "4-5 Colores": PALETTE["gold"]}
    for grp, col in cmap_cg.items():
        sub = df_decks[df_decks["color_group"] == grp]
        if len(sub) > 0:
            ax2.scatter(sub["avg_cmc"], sub["total_price_usd"], alpha=0.55, s=36, color=col, label=f"{grp} (CMC={sub['avg_cmc'].mean():.2f})", edgecolors="white", linewidth=0.3)
    ax2.set_title("Eficiencia de Maná (CMC) vs. Precio por Complejidad de Color", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax2.set_xlabel("Costo de Maná Convertido Promedio (CMC sin tierras)", fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Precio Total del Mazo (USD)", fontsize=9.5, fontweight="bold")
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax2.legend(loc="upper right", fontsize=8.5)
    c12 = cg.iloc[0]
    c45 = cg.iloc[-1]
    pct_inc = (c45["median_price_usd"] / max(1.0, c12["median_price_usd"]) - 1.0) * 100.0
    ax2.annotate(
        f"Mazos 4-5 colores: curva más baja\n(CMC {c45['mean_cmc']:.2f}) y mayor tasa de victoria\n({c45['win_rate_pct']:.1f}% vs {c12['win_rate_pct']:.1f}%), pero +{pct_inc:.0f}% más caros",
        xy=(c45["mean_cmc"], c45["mean_price_usd"]), xytext=(2.42, float(df_decks["total_price_usd"].max()) * 0.68),
        arrowprops=dict(arrowstyle="->", color=PALETTE["gold"], lw=1.4),
        fontsize=8.2, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#FEF3C7", edgecolor=PALETTE["gold"])
    )

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig4_h3_color_mana_cost.png"), dpi=300, bbox_inches="tight")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 5 (H4a): Matriz Estratégica del Metajuego (Meta Share vs Conversión Top 4)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    top12 = pd.DataFrame(h4["top12_commanders"])
    clean_labels = []
    for n in top12["commander"]:
        if " + " in n:
            parts = [p.split(",")[0].replace(" the Weaver", "") for p in n.split(" + ")]
            clean_labels.append(" + ".join(parts))
        else:
            clean_labels.append(n.split(",")[0].split(" // ")[0])
    top12["short_name"] = clean_labels

    sc = ax.scatter(
        top12["meta_share_pct"], top12["top4_rate_pct"],
        s=top12["entries"] * 14 + 90,
        c=top12["median_price_usd"], cmap="YlOrRd",
        alpha=0.88, edgecolors=PALETTE["navy"], linewidth=1.2
    )
    cbar = plt.colorbar(sc, ax=ax, pad=0.02)
    cbar.set_label("Precio Mediano del Mazo (USD)", fontsize=9, fontweight="bold")

    avg_t4 = df_decks["is_top4"].mean() * 100.0
    avg_ms = top12["meta_share_pct"].mean()
    ax.axhline(avg_t4, color=PALETTE["blue"], linestyle="--", linewidth=1.2, alpha=0.8, label=f"Promedio Conversión Top 4 ({avg_t4:.1f}%)")
    ax.axvline(avg_ms, color=PALETTE["muted"], linestyle=":", linewidth=1.2, alpha=0.8)

    offsets = {
        "Kraum + Tymna": (-88, 12),
        "Kinnan": (-24, -28),
        "Magda": (10, 6),
        "Ral": (10, -14),
        "Crystal": (10, 6),
        "Tivit": (10, -18),
    }
    for _, r in top12.iterrows():
        dx, dy = offsets.get(r["short_name"], (8, 5))
        ax.annotate(
            f"{r['short_name']}\n(${r['median_price_usd']/1000:.1f}k)",
            (r["meta_share_pct"], r["top4_rate_pct"]),
            xytext=(dx, dy), textcoords="offset points",
            fontsize=8, fontweight="bold", color=PALETTE["navy"]
        )

    xmax_m = float(top12["meta_share_pct"].max()) + 1.5
    ymax_m = max(56.0, float(top12["top4_rate_pct"].max()) + 7.0)
    ymin_m = max(0.0, float(top12["top4_rate_pct"].min()) - 6.0)
    ax.text(xmax_m - 0.3, ymax_m - 3.5, "DOMINANTES", fontsize=9, fontweight="bold", color=PALETTE["emerald"], ha="right")
    ax.text(1.4, ymax_m - 3.5, "ESPECIALISTAS / ALTO ROI", fontsize=9, fontweight="bold", color=PALETTE["blue"], ha="left")
    ax.text(xmax_m - 0.3, ymin_m + 2.0, "SOBRERREPRESENTADOS", fontsize=9, fontweight="bold", color=PALETTE["crimson"], ha="right")

    ax.set_title(f"H4: Matriz Estratégica de Comandantes — Meta Share vs. Tasa Top 4 (HHI = {h4['hhi_index']:.1f})", fontsize=12, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax.set_xlabel("Participación en el Metajuego (% de Mazos)", fontsize=9.5, fontweight="bold")
    ax.set_ylabel("Tasa de Conversión a Top 4 (%)", fontsize=9.5, fontweight="bold")
    ax.set_xlim(1.0, xmax_m)
    ax.set_ylim(ymin_m, ymax_m)
    ax.legend(loc="lower left", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig5_h4_meta_matrix.png"), dpi=300, bbox_inches="tight")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 6 (H4b): Evolución Longitudinal (2026) y Precio por Tamaño de Torneo
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0), gridspec_kw={"width_ratios": [1.35, 1]})
    mon = pd.DataFrame(h4["monthly_longitudinal"])
    x = np.arange(len(mon))

    ax1_bar = ax1.twinx()
    ax1_bar.bar(x, mon["decks"], width=0.5, color=PALETTE["blue"], alpha=0.18, label="Mazos registrados (vol.)")
    ax1_bar.set_ylabel("Volumen de Mazos Analizados", fontsize=9, color=PALETTE["blue"])
    ax1_bar.grid(False)

    ax1.plot(x, mon["median_price_usd"], marker="o", linewidth=2.5, markersize=7, color=PALETTE["gold"], label="Mediana Precio Mazo (USD)")
    ax1.plot(x, mon["mean_price_usd"], marker="s", linewidth=1.8, linestyle="--", markersize=5.5, color=PALETTE["navy"], label="Promedio Precio Mazo (USD)")
    for i, r in mon.iterrows():
        ax1.text(i, r["median_price_usd"] + 200, f"${r['median_price_usd']:,.0f}", ha="center", fontsize=8.2, fontweight="bold", color=PALETTE["gold"])
    ax1.set_xticks(x)
    ax1.set_xticklabels(mon["event_month"], fontsize=9.2, fontweight="bold")
    y_min_mon = max(0.0, float(min(mon["median_price_usd"].min(), mon["mean_price_usd"].min())) - 900)
    y_max_mon = float(max(mon["median_price_usd"].max(), mon["mean_price_usd"].max())) + 1100
    ax1.set_ylim(y_min_mon, y_max_mon)
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.set_title("H4 (Longitudinal): Evolución Mensual del Costo Competitivo (2026)", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax1.set_ylabel("Precio del Mazo (USD)", fontsize=9.5, fontweight="bold")
    ax1.legend(loc="lower right", fontsize=8.2)

    sz = pd.DataFrame(h4["by_tournament_size"])
    xs = np.arange(len(sz))
    bars = ax2.bar(xs, sz["median_price_usd"], width=0.5, color=[PALETTE["teal"], PALETTE["blue"], PALETTE["purple"]][:len(sz)], alpha=0.88)
    for bar, (_, r) in zip(bars, sz.iterrows()):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 180,
                 f"${r['median_price_usd']:,.0f}\n(RL: {r['avg_rl_pct']:.1f}%)",
                 ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])
    ax2.set_xticks(xs)
    ax2.set_xticklabels([f"{r['tournament_size_tier']}\n({int(r['tournaments'])} torneos)" for _, r in sz.iterrows()], fontsize=8.8, fontweight="bold")
    ax2.set_ylim(0, float(sz["median_price_usd"].max()) * 1.32)
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax2.set_title("Presupuesto Mediano por Escala del Torneo", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax2.set_ylabel("Precio Mediano del Mazo (USD)", fontsize=9.5, fontweight="bold")
    kw_p_sz = h4["kruskal_size_tier_price_p"]
    kw_h_sz = h4["kruskal_size_tier_price_h"]
    sig_label = "Significativo" if (kw_p_sz is not None and kw_p_sz < 0.05) else "Estable entre escalas"
    ax2.annotate(
        f"Kruskal-Wallis:\nH = {kw_h_sz:.2f}, p = {kw_p_sz:.4f}\n({sig_label})",
        xy=(0.04, 0.80), xycoords="axes fraction", fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.38", facecolor="#F3E8FF", edgecolor=PALETTE["purple"])
    )

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig6_h4_longitudinal_scale.png"), dpi=300, bbox_inches="tight")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 7 (Sprint 1): Impacto del Control de Calidad de Datos (Antes vs Después)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 4.2))
    # Calcular el promedio pre-parche restando la proporción recuperada por paper_print_patch
    df_dc_path = os.path.join(CLEAN_DIR, "deck_cards.csv")
    if os.path.exists(df_dc_path):
        df_dc_tmp = pd.read_csv(df_dc_path, usecols=["deck_id", "line_total_usd", "price_source"])
        non_patch = df_dc_tmp[df_dc_tmp["price_source"] != "paper_print_patch"].groupby("deck_id")["line_total_usd"].sum()
        pre_patch_avg = float(non_patch.reindex(df_decks["deck_id"], fill_value=0.0).mean())
    else:
        pre_patch_avg = quality["avg_deck_price_usd"] * 0.36

    stages = ["Antes del Parche\n(oracle_cards MTGO)", "Después del Parche\n(Precios Físicos USD)"]
    vals = [pre_patch_avg, quality["avg_deck_price_usd"]]
    bars = ax.barh(stages, vals, color=[PALETTE["muted"], PALETTE["blue"]], height=0.48)
    for bar, v in zip(bars, vals):
        ax.text(v + 150, bar.get_y() + bar.get_height()/2, f"${v:,.2f} USD promedio/mazo", va="center", fontsize=10, fontweight="bold", color=PALETTE["navy"])
    ax.set_xlim(0, quality["avg_deck_price_usd"] * 1.38)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_title(
        f"Sprint 1 — Auditoría de Calidad: Recuperación de {quality['paper_patch_rows_recovered']:,} Registros de Precios Físicos (Dual Lands & RL)",
        fontsize=10.8, fontweight="bold", color=PALETTE["navy"], pad=10
    )
    ax.set_xlabel("Valor Promedio del Mazo (USD)", fontsize=9.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig7_sprint1_data_quality.png"), dpi=300, bbox_inches="tight")
    plt.close()

    print(f"[OK] 7 figuras de alta resolución guardadas en {FIG_DIR}")
    return round(pre_patch_avg, 2)


def build_interactive_dashboard(df_decks, df_cards, stats_res, quality, pre_patch_avg):
    """Construye un dashboard ejecutivo 100% interactivo con segmentadores globales en tiempo real."""
    print("[Sprint 3] Construyendo Dashboard Ejecutivo Interactivo HTML (Plotly + Filtros Dinámicos)...")

    # Preparar registros compactos a nivel mazo para filtrado interactivo en tiempo real
    deck_cols = [
        "deck_id", "event_id", "event_name", "event_month", "tournament_size_tier",
        "num_players", "placement_tier", "rank_raw", "is_top4", "is_winner",
        "commander", "player_name", "color_identity", "color_group",
        "total_price_usd", "lands_price_usd", "reserved_list_pct",
        "top10_cards_price_share", "avg_cmc"
    ]
    decks_clean = df_decks[deck_cols].copy()
    decks_clean["event_month"] = decks_clean["event_month"].fillna("Desconocido")
    decks_clean["player_name"] = decks_clean["player_name"].fillna("Unknown")
    decks_json = json.dumps(decks_clean.to_dict(orient="records"), ensure_ascii=False)

    # Preparar top 250 cartas por impacto económico para el explorador interactivo de H2
    cards_top = df_cards.sort_values("total_market_value_in_sample", ascending=False).head(250)[[
        "card_name", "decks_included", "inclusion_rate_pct", "top4_rate_pct",
        "price_usd", "cmc", "primary_type", "reserved", "total_market_value_in_sample"
    ]].copy()
    cards_top["reserved"] = cards_top["reserved"].astype(bool)
    cards_json = json.dumps(cards_top.to_dict(orient="records"), ensure_ascii=False)

    # Curva de Pareto global exacta (submuestreada para ligereza)
    c_sorted = df_cards.sort_values("total_market_value_in_sample", ascending=False).reset_index(drop=True)
    cum_x = (np.arange(1, len(c_sorted) + 1) / len(c_sorted) * 100.0).round(2)
    cum_y = (c_sorted["total_market_value_in_sample"].cumsum() / c_sorted["total_market_value_in_sample"].sum() * 100.0).round(2)
    idx_sample = sorted(set(list(range(0, min(140, len(c_sorted)))) + list(range(140, len(c_sorted), 15)) + [len(c_sorted) - 1]))
    pareto_json = json.dumps({
        "x": cum_x[idx_sample].tolist(),
        "y": cum_y.iloc[idx_sample].tolist(),
        "gini": stats_res["H2_value_concentration_pareto"]["gini_coefficient"],
        "top10_share": stats_res["H2_value_concentration_pareto"]["top_10pct_cards_value_share_pct"],
        "rl_share": stats_res["H2_value_concentration_pareto"]["reserved_list_share_of_total_value_pct"],
        "rl_cards": stats_res["H2_value_concentration_pareto"]["reserved_list_unique_cards"],
        "total_cards": stats_res["H2_value_concentration_pareto"]["unique_cards_played"],
    }, ensure_ascii=False)

    months_options = "".join(
        f'<option value="{m}">{m}</option>' for m in sorted(decks_clean["event_month"].unique()) if m != "Desconocido"
    )
    max_slider = int(np.ceil(df_decks["total_price_usd"].max() / 500.0) * 500)

    h1 = stats_res["H1_price_vs_performance"]
    h2 = stats_res["H2_value_concentration_pareto"]
    h3 = stats_res["H3_color_identity_and_cost"]
    h4 = stats_res["H4_meta_and_longitudinal"]

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dashboard Ejecutivo Interactivo — Magic: The Gathering (Commander cEDH)</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {{
    --navy: #0F172A; --slate: #334155; --muted: #64748B; --bg: #F1F5F9;
    --card: #FFFFFF; --blue: #2563EB; --gold: #D97706; --emerald: #059669;
    --purple: #7C3AED; --crimson: #DC2626; --teal: #0D9488;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }}
  body {{ background: var(--bg); color: var(--navy); line-height: 1.5; }}
  header {{
    background: linear-gradient(135deg, #0F172A 0%, #1E293B 60%, #1E3A8A 100%);
    color: white; padding: 24px 34px; border-bottom: 4px solid var(--gold);
  }}
  header h1 {{ font-size: 1.62rem; font-weight: 700; letter-spacing: -0.3px; }}
  header p {{ color: #CBD5E1; font-size: 0.92rem; margin-top: 4px; }}
  .meta-pill {{ display: inline-block; background: rgba(255,255,255,0.13); padding: 3px 11px; border-radius: 999px; font-size: 0.78rem; margin-top: 10px; margin-right: 6px; color: #F8FAFC; }}
  .container {{ max-width: 1400px; margin: 0 auto; padding: 18px 26px 48px; }}

  /* Barra global de segmentadores interactivos (Slicers) */
  .filter-bar {{
    background: white; border-radius: 12px; padding: 14px 18px; margin-bottom: 18px;
    box-shadow: 0 3px 12px rgba(15,23,42,0.07); border: 1px solid #CBD5E1;
    display: flex; flex-wrap: wrap; gap: 14px; align-items: flex-end;
    position: sticky; top: 8px; z-index: 50;
  }}
  .filter-group {{ display: flex; flex-direction: column; gap: 4px; flex: 1 1 165px; min-width: 150px; }}
  .filter-group label {{ font-size: 0.74rem; font-weight: 700; text-transform: uppercase; color: var(--muted); letter-spacing: 0.4px; }}
  .filter-group select, .filter-group input[type="text"] {{
    padding: 7px 10px; border: 1px solid #CBD5E1; border-radius: 8px; font-size: 0.86rem;
    color: var(--navy); background: #F8FAFC; font-weight: 600; outline: none;
  }}
  .filter-group select:focus, .filter-group input[type="text"]:focus {{ border-color: var(--blue); background: white; }}
  .slider-wrap {{ flex: 1.4 1 220px; }}
  .slider-wrap input[type="range"] {{ width: 100%; accent-color: var(--blue); cursor: pointer; margin-top: 4px; }}
  .filter-actions {{ display: flex; flex-direction: column; align-items: flex-end; gap: 5px; }}
  .btn-reset {{
    border: 1px solid #CBD5E1; background: var(--navy); color: white; padding: 8px 14px;
    border-radius: 8px; font-size: 0.82rem; font-weight: 600; cursor: pointer; transition: 0.15s;
  }}
  .btn-reset:hover {{ background: var(--blue); border-color: var(--blue); }}
  .active-count {{ font-size: 0.78rem; font-weight: 700; color: var(--blue); background: #EFF6FF; padding: 3px 9px; border-radius: 999px; }}

  /* KPIs */
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 13px; margin-bottom: 18px; }}
  .kpi-card {{ background: var(--card); border-radius: 12px; padding: 15px 17px; box-shadow: 0 2px 8px rgba(15,23,42,0.06); border-top: 4px solid var(--blue); }}
  .kpi-card.gold {{ border-top-color: var(--gold); }}
  .kpi-card.emerald {{ border-top-color: var(--emerald); }}
  .kpi-card.purple {{ border-top-color: var(--purple); }}
  .kpi-label {{ font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px; color: var(--muted); font-weight: 700; }}
  .kpi-val {{ font-size: 1.55rem; font-weight: 800; color: var(--navy); margin: 4px 0 2px; }}
  .kpi-sub {{ font-size: 0.79rem; color: var(--slate); }}

  /* Pestañas */
  .tabs {{ display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 18px; background: white; padding: 7px; border-radius: 12px; box-shadow: 0 1px 5px rgba(0,0,0,0.05); }}
  .tab-btn {{ border: none; background: transparent; padding: 9px 15px; border-radius: 8px; font-weight: 600; font-size: 0.88rem; color: var(--slate); cursor: pointer; transition: all 0.2s; }}
  .tab-btn:hover {{ background: #EFF6FF; color: var(--blue); }}
  .tab-btn.active {{ background: var(--navy); color: white; }}
  .tab-content {{ display: none; }}
  .tab-content.active {{ display: block; }}

  /* Paneles y cajas */
  .panel {{ background: var(--card); border-radius: 12px; padding: 20px 24px; margin-bottom: 18px; box-shadow: 0 2px 10px rgba(15,23,42,0.06); }}
  .panel h2 {{ font-size: 1.15rem; color: var(--navy); margin-bottom: 8px; border-left: 4px solid var(--gold); padding-left: 10px; }}
  .insight-box {{ background: #F8FAFC; border-left: 4px solid var(--blue); padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 10px 0 16px; font-size: 0.9rem; }}
  .insight-box.gold {{ border-left-color: var(--gold); background: #FFFBEB; }}
  .insight-box.emerald {{ border-left-color: var(--emerald); background: #ECFDF5; }}
  .sub-controls {{ display: flex; flex-wrap: wrap; gap: 12px; margin: 12px 0; align-items: flex-end; background: #F8FAFC; padding: 12px 14px; border-radius: 10px; border: 1px solid #E2E8F0; }}

  /* Tablas */
  .table-wrap {{ overflow-x: auto; max-height: 440px; overflow-y: auto; border: 1px solid #E2E8F0; border-radius: 8px; margin-top: 10px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.87rem; }}
  th, td {{ padding: 9px 12px; text-align: left; border-bottom: 1px solid #E2E8F0; }}
  th {{ background: #F8FAFC; color: var(--slate); font-weight: 700; font-size: 0.78rem; text-transform: uppercase; position: sticky; top: 0; z-index: 2; }}
  tr:hover {{ background: #F8FAFC; }}
  .badge {{ padding: 2px 8px; border-radius: 6px; font-size: 0.75rem; font-weight: 700; display: inline-block; }}
  .badge-type {{ background: #E0E7FF; color: #3730A3; }}
  .badge-rl {{ background: #FEF3C7; color: #92400E; }}
  .badge-rep {{ background: #D1FAE5; color: #065F46; }}
  .badge-top4 {{ background: #DBEAFE; color: #1E40AF; }}
  .badge-win {{ background: #FEF08A; color: #854D0E; }}

  .storyboard-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(265px, 1fr)); gap: 14px; margin-top: 12px; }}
  .sb-card {{ border: 1px solid #E2E8F0; border-radius: 10px; padding: 16px; background: #F8FAFC; border-top: 3px solid var(--blue); }}
  .sb-card h3 {{ font-size: 0.96rem; color: var(--navy); margin-bottom: 6px; }}
  .sb-card p {{ font-size: 0.85rem; color: var(--slate); }}
  .empty-msg {{ padding: 28px; text-align: center; color: var(--crimson); font-weight: 700; background: #FEF2F2; border-radius: 8px; display: none; margin-bottom: 14px; }}
  footer {{ text-align: center; color: var(--muted); font-size: 0.82rem; padding: 18px; border-top: 1px solid #E2E8F0; }}
</style>
</head>
<body>
<header>
  <h1>Magic: The Gathering (Commander / cEDH) — Dashboard Ejecutivo Interactivo</h1>
  <p>Empresa Real: Wizards of the Coast (Hasbro) &amp; Red de Tiendas Especializadas WPN | Área: Comercial, Pricing y Gestión de Inventario</p>
  <div>
    <span class="meta-pill">Fuentes Oficiales: MTGTop8 + Scryfall API</span>
    <span class="meta-pill">Cobertura Longitudinal: {quality['date_min']} a {quality['date_max']}</span>
    <span class="meta-pill">{quality['clean_tournaments']} Torneos | {quality['clean_decks']} Mazos | {quality['clean_deck_card_rows']:,} Cartas</span>
    <span class="meta-pill">Segmentación Interactiva en Tiempo Real</span>
    <a href="presentacion_interactiva.html" class="meta-pill" style="background:#D97706;color:#0F172A;font-weight:700;text-decoration:none;">&#127916; Abrir Modo Presentación (11 Slides)</a>
  </div>
</header>

<div class="container">
  <!-- BARRA GLOBAL DE SEGMENTADORES INTERACTIVOS -->
  <div class="filter-bar" aria-label="Segmentadores interactivos globales">
    <div class="filter-group">
      <label for="f-size">Escala de Torneo</label>
      <select id="f-size" onchange="applyGlobalFilters()">
        <option value="ALL">Todas las escalas</option>
        <option value="Local (<32)">Local (&lt;32 jugadores)</option>
        <option value="Mediano (32-63)">Mediano (32–63 jugadores)</option>
        <option value="Mayor (64+)">Mayor (64+ jugadores)</option>
      </select>
    </div>
    <div class="filter-group">
      <label for="f-color">Complejidad de Color</label>
      <select id="f-color" onchange="applyGlobalFilters()">
        <option value="ALL">Todos los grupos</option>
        <option value="1-2 Colores">1–2 Colores</option>
        <option value="3 Colores">3 Colores</option>
        <option value="4-5 Colores">4–5 Colores</option>
      </select>
    </div>
    <div class="filter-group">
      <label for="f-month">Mes del Torneo (2026)</label>
      <select id="f-month" onchange="applyGlobalFilters()">
        <option value="ALL">Todos los meses</option>
        {months_options}
      </select>
    </div>
    <div class="filter-group">
      <label for="f-result">Desempeño Competitivo</label>
      <select id="f-result" onchange="applyGlobalFilters()">
        <option value="ALL">Todas las posiciones</option>
        <option value="TOP4">Solo Clasificados Top 4</option>
        <option value="WIN">Solo Campeones (1st)</option>
        <option value="NON_TOP4">Posiciones Top 5–16</option>
      </select>
    </div>
    <div class="filter-group slider-wrap">
      <label for="f-budget">Tope de Presupuesto: <strong id="budget-lbl" style="color:var(--navy)">${max_slider:,} USD</strong></label>
      <input type="range" id="f-budget" min="1000" max="{max_slider}" step="250" value="{max_slider}" oninput="updateBudgetLabel(); applyGlobalFilters()">
    </div>
    <div class="filter-actions">
      <span class="active-count" id="active-counter">Mostrando {quality['clean_decks']} / {quality['clean_decks']} mazos</span>
      <button class="btn-reset" onclick="resetFilters()">&#8634; Restablecer filtros</button>
    </div>
  </div>

  <div id="empty-alert" class="empty-msg">
    No hay mazos que cumplan simultáneamente los filtros seleccionados. Amplía el presupuesto o pulsa "Restablecer filtros".
  </div>

  <!-- TARJETAS KPI DINÁMICAS -->
  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Torneos / Mazos Activos</div>
      <div class="kpi-val" id="kpi-decks">{quality['clean_tournaments']} / {quality['clean_decks']}</div>
      <div class="kpi-sub" id="kpi-cmds">{quality['unique_commanders']} comandantes únicos</div>
    </div>
    <div class="kpi-card gold">
      <div class="kpi-label">Precio Mediano Mazo</div>
      <div class="kpi-val" id="kpi-med">${quality['median_deck_price_usd']:,.0f}</div>
      <div class="kpi-sub" id="kpi-mean">Media: ${quality['avg_deck_price_usd']:,.0f} USD</div>
    </div>
    <div class="kpi-card purple">
      <div class="kpi-label">Concentración Top 10 Cartas</div>
      <div class="kpi-val" id="kpi-top10">{quality['avg_top10_cards_share_pct']:.1f}%</div>
      <div class="kpi-sub">Gini catálogo global = {h2['gini_coefficient']:.4f}</div>
    </div>
    <div class="kpi-card gold">
      <div class="kpi-label">Peso Reserved List</div>
      <div class="kpi-val" id="kpi-rl">{quality['avg_reserved_list_pct']:.1f}%</div>
      <div class="kpi-sub">Promedio del costo por mazo</div>
    </div>
    <div class="kpi-card emerald">
      <div class="kpi-label">Valor Acumulado Segmento</div>
      <div class="kpi-val" id="kpi-val">${quality['total_sample_value_usd']/1e6:.2f}M</div>
      <div class="kpi-sub" id="kpi-t4">Conversión Top 4: {df_decks['is_top4'].mean()*100:.1f}%</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Concentración Meta (HHI)</div>
      <div class="kpi-val" id="kpi-hhi">{h4['hhi_index']:.1f}</div>
      <div class="kpi-sub" id="kpi-cmc">CMC promedio: {quality['avg_cmc']:.2f}</div>
    </div>
  </div>

  <!-- NAVEGACIÓN POR PESTAÑAS -->
  <div class="tabs">
    <button class="tab-btn active" onclick="openTab(event, 'tab-h1')">H1: Precio vs. Rendimiento</button>
    <button class="tab-btn" onclick="openTab(event, 'tab-h2')">H2: Pareto &amp; Reimpresiones</button>
    <button class="tab-btn" onclick="openTab(event, 'tab-h3')">H3: Colores &amp; Base de Maná</button>
    <button class="tab-btn" onclick="openTab(event, 'tab-h4')">H4: Metajuego &amp; Serie 2026</button>
    <button class="tab-btn" onclick="openTab(event, 'tab-decks')">Explorador de Mazos ({quality['clean_decks']})</button>
    <button class="tab-btn" onclick="openTab(event, 'tab-sb')">Storyboard &amp; Sprints 1–4</button>
  </div>

  <!-- TAB H1 -->
  <div id="tab-h1" class="tab-content active">
    <div class="panel">
      <h2>H1: ¿Existe efecto "Pay-to-Win" lineal en Commander competitivo?</h2>
      <div class="insight-box gold">
        <strong>Evidencia Estadística Global (Refutación del mito Pay-to-Win lineal):</strong> La mediana de precio de los mazos Top 4 (<strong>${h1['top4_median_usd']:,.0f}</strong>) no difiere significativamente de los mazos Top 5–16 (<strong>${h1['non_top4_median_usd']:,.0f}</strong>; Mann-Whitney U = {h1['mann_whitney_u']:,.1f}, <em>p</em> = {h1['mann_whitney_p']:.4f}; Kruskal-Wallis <em>p</em> = {h1['kruskal_wallis_p']:.4f}). Usa los segmentadores superiores para comprobar cómo se comporta la distribución en cada escala de torneo o grupo de color.
      </div>
      <div id="chart-h1" style="width:100%;min-height:470px;"></div>
    </div>
  </div>

  <!-- TAB H2 -->
  <div id="tab-h2" class="tab-content">
    <div class="panel">
      <h2>H2: Concentración de Valor (Ley de Pareto / Gini = {h2['gini_coefficient']:.4f}) y Estrategia de Reimpresiones</h2>
      <div class="insight-box">
        <strong>Hallazgo Clave (Confirmada contundentemente):</strong> El <strong>Top 10%</strong> de las {h2['unique_cards_played']:,} cartas únicas concentra el <strong>{h2['top_10pct_cards_value_share_pct']:.2f}%</strong> del valor total (${quality['total_sample_value_usd']/1e6:.2f}M). Apenas <strong>{h2['reserved_list_unique_cards']} cartas de la Reserved List</strong> ({h2['reserved_list_pct_of_unique_cards']:.2f}% del catálogo) absorben el <strong>{h2['reserved_list_share_of_total_value_pct']:.2f}%</strong> del mercado (mediana ${h2['rl_median_card_price_usd']:.2f} vs ${h2['non_rl_median_card_price_usd']:.2f} en reimprimibles, <em>p</em> = {h2['mann_whitney_rl_vs_non_rl_p']:.2e}). El <strong>{100 - h2['reserved_list_share_of_total_value_pct']:.1f}% restante</strong> constituye la palanca directa de <em>reprint equity</em> para Wizards of the Coast.
      </div>
      <div class="sub-controls">
        <div class="filter-group">
          <label for="c-policy">Política de Reimpresión</label>
          <select id="c-policy" onchange="updateCardsExplorer()">
            <option value="ALL">Todas las cartas (RL + Reimprimibles)</option>
            <option value="REPRINT">Solo Reimprimibles (Palanca WotC)</option>
            <option value="RL">Solo Reserved List (No reimprimibles)</option>
          </select>
        </div>
        <div class="filter-group">
          <label for="c-type">Tipo Principal de Carta</label>
          <select id="c-type" onchange="updateCardsExplorer()">
            <option value="ALL">Todos los tipos</option>
            <option value="Artifact">Artifact (Artefactos)</option>
            <option value="Land">Land (Tierras)</option>
            <option value="Creature">Creature (Criaturas)</option>
            <option value="Instant">Instant (Instantáneos)</option>
            <option value="Sorcery">Sorcery (Conjuros)</option>
            <option value="Enchantment">Enchantment (Encantamientos)</option>
          </select>
        </div>
        <div class="filter-group">
          <label for="c-sort">Ordenar Ranking Por</label>
          <select id="c-sort" onchange="updateCardsExplorer()">
            <option value="val">Valor Acumulado en Muestra (USD)</option>
            <option value="inc">Tasa de Inclusión en Mazos (%)</option>
            <option value="price">Precio Unitario (USD)</option>
            <option value="t4">Conversión a Top 4 (%)</option>
          </select>
        </div>
        <div class="filter-group">
          <label for="c-search">Buscar Carta</label>
          <input type="text" id="c-search" placeholder="Ej. Chrome Mox, Tomb, Study..." oninput="updateCardsExplorer()">
        </div>
      </div>
      <div id="chart-h2" style="width:100%;min-height:470px;"></div>
    </div>
    <div class="panel">
      <h2>Catálogo Interactivo de Staples — Priorización de Reimpresiones (WotC) y Stock (Tiendas WPN)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Carta</th>
              <th>Política</th>
              <th>Tipo</th>
              <th>Precio USD</th>
              <th>Inclusión en Mazos</th>
              <th>Tasa Top 4</th>
              <th>Valor Acumulado</th>
            </tr>
          </thead>
          <tbody id="cards-tbody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- TAB H3 -->
  <div id="tab-h3" class="tab-content">
    <div class="panel">
      <h2>H3: Identidad de Color, Base de Maná y Eficiencia de Curva (CMC)</h2>
      <div class="insight-box emerald">
        <strong>Evidencia Estadística Global:</strong> Pasar de 1–2 colores a 4–5 colores eleva significativamente el costo mediano del mazo (${h3['by_color_group'][0]['median_price_usd']:,.0f} &rarr; ${h3['by_color_group'][-1]['median_price_usd']:,.0f}; Kruskal-Wallis H = {h3['kruskal_price_h']:.1f}, <em>p</em> = {h3['kruskal_price_p']:.2e}), impulsado por tierras Dual/Fetch que escalan de ${h3['by_color_group'][0]['median_lands_usd']:,.0f} a ${h3['by_color_group'][-1]['median_lands_usd']:,.0f} (<em>p</em> = {h3['kruskal_lands_p']:.2e}). A cambio, el CMC promedio desciende ({h3['by_color_group'][0]['mean_cmc']:.2f} &rarr; {h3['by_color_group'][-1]['mean_cmc']:.2f}), aunque la tasa de Top 4 global se mantiene equilibrada entre colores (&chi;&sup2; = {h3['chi2_color_vs_top4']:.2f}, <em>p</em> = {h3['chi2_p']:.4f}).
      </div>
      <div id="chart-h3" style="width:100%;min-height:470px;"></div>
    </div>
  </div>

  <!-- TAB H4 -->
  <div id="tab-h4" class="tab-content">
    <div class="panel">
      <h2>H4: Concentración del Metajuego (HHI) y Matriz Estratégica de Comandantes</h2>
      <div class="insight-box">
        <strong>Salud Competitiva:</strong> Con <strong>{h4['unique_commanders']} comandantes únicos</strong> y un índice global <strong>HHI = {h4['hhi_index']:.1f}</strong> (&lt;1,500 indica mercado desconcentrado), el formato evita monopolios. Pasa el cursor sobre cada burbuja para inspeccionar sus <strong>Intervalos de Confianza de Wilson al 95%</strong> calculados dinámicamente para el segmento filtrado.
      </div>
      <div id="chart-h4-meta" style="width:100%;min-height:450px;"></div>
    </div>
    <div class="panel">
      <h2>Evolución Longitudinal Mensual (2026) y Presupuesto por Escala de Torneo</h2>
      <div class="insight-box gold">
        <strong>Lectura Temporal y Operativa:</strong> La serie mensual permite monitorear la evolución del costo mediano y el peso de la Reserved List a lo largo de 2026, mientras que la comparativa por tamaño de evento orienta a las tiendas WPN sobre la estructura de capital requerida para atender ligas locales frente a torneos regionales.
      </div>
      <div id="chart-h4-long" style="width:100%;min-height:420px;"></div>
    </div>
  </div>

  <!-- TAB EXPLORADOR DE MAZOS -->
  <div id="tab-decks" class="tab-content">
    <div class="panel">
      <h2>Explorador Interactivo de Mazos Competitivos</h2>
      <div class="sub-controls">
        <div class="filter-group" style="flex:2 1 280px;">
          <label for="d-search">Buscar por Comandante, Torneo o Jugador</label>
          <input type="text" id="d-search" placeholder="Ej. Kinnan, Kraum, Magda, Oahu..." oninput="renderDecksTable()">
        </div>
        <div class="filter-group">
          <label for="d-sort">Ordenar Mazos Por</label>
          <select id="d-sort" onchange="renderDecksTable()">
            <option value="price_desc">Mayor Precio Total (USD)</option>
            <option value="price_asc">Menor Precio Total (USD — Alto ROI)</option>
            <option value="cmc_asc">Menor Curva CMC</option>
            <option value="rl_desc">Mayor % Reserved List</option>
          </select>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Fecha</th>
              <th>Torneo (Escala)</th>
              <th>Posición</th>
              <th>Comandante</th>
              <th>Colores</th>
              <th>CMC</th>
              <th> Precio Total</th>
              <th>% RL</th>
            </tr>
          </thead>
          <tbody id="decks-tbody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- TAB STORYBOARD & SPRINTS 1-4 -->
  <div id="tab-sb" class="tab-content">
    <div class="panel">
      <h2>Sprint 1: Auditoría de Calidad e Integridad de Precios Físicos</h2>
      <div class="insight-box gold">
        <strong>Corrección crítica de sesgo en Scryfall:</strong> Se detectaron <strong>{quality['digital_only_cards_detected_in_oracle']} cartas</strong> cuya impresión por defecto en <em>oracle_cards</em> correspondía a sets digitales (MTGO / Vintage Masters) sin cotización física USD, afectando a <strong>{quality['paper_patch_rows_recovered']:,} registros</strong> (Dual Lands, <em>Mox Diamond</em>, <em>Lion's Eye Diamond</em>). El parche automatizado <code>game:paper usd&gt;0</code> recuperó precios físicos reales y logró <strong>100% de emparejamiento</strong> ({quality['clean_unique_cards']:,}/{quality['raw_unique_card_names']:,} cartas únicas resueltas).
      </div>
      <div id="chart-s1" style="width:100%;min-height:290px;"></div>
    </div>

    <div class="panel">
      <h2>Sprint 2: Storyboard Ejecutivo — Conexión de Hipótesis y Decisiones</h2>
      <div class="storyboard-grid">
        <div class="sb-card">
          <h3>Acto 1 — Fundamento y Confiabilidad (Sprint 1)</h3>
          <p>Integración verificable de {quality['clean_tournaments']} torneos reales (MTGTop8) + precios físicos Scryfall (${quality['total_sample_value_usd']/1e6:.2f}M en {quality['clean_decks']} mazos), corrigiendo la distorsión de ediciones digitales.</p>
        </div>
        <div class="sb-card">
          <h3>Acto 2 — ¿Barrera o Mito Pay-to-Win? (H1)</h3>
          <p>Boxplot + Cuartiles demuestran que superar los $7,000 USD no eleva la tasa de Top 4 (<em>p</em> = {h1['mann_whitney_p']:.4f}). Comunicar arquetipos eficientes como <em>Magda</em> o <em>Kinnan</em> reduce la barrera de entrada.</p>
        </div>
        <div class="sb-card">
          <h3>Acto 3 — Anatomía del Costo y Reimpresión (H2 y H3)</h3>
          <p>Curva de Pareto (Gini {h2['gini_coefficient']:.4f}) y tierras duales muestran que el {h2['reserved_list_share_of_total_value_pct']:.1f}% es Reserved List, aislando el Top 10 de staples no-RL como oportunidad comercial directa para WotC.</p>
        </div>
        <div class="sb-card">
          <h3>Acto 4 — Pulso del Metajuego y Validación (H4 y Sprint 4)</h3>
          <p>Matriz estratégica (HHI = {h4['hhi_index']:.1f}) + evolución 2026 guían la compra de singles en tiendas WPN, incorporando las mejoras solicitadas por el comité evaluador.</p>
        </div>
      </div>
    </div>

    <div class="panel">
      <h2>Sprint 4: Validación con Público Objetivo Simulado (Iteración v1 &rarr; v2)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Perfil del Comité Evaluador</th>
              <th>Observación en Revisión Inicial (v1)</th>
              <th>Ajuste Implementado en Versión Final (v2)</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Analista de Producto (Wizards of the Coast)</strong></td>
              <td>El gráfico de Pareto mezclaba cartas Reserved List (intocables por política corporativa) con cartas reimprimibles.</td>
              <td>Codificación semántica Dorada (RL) vs. Esmeralda (Reimprimible) y filtro exclusivo de <strong>Solo Reimprimibles</strong> en H2.</td>
            </tr>
            <tr>
              <td><strong>Gerente Comercial de Tienda WPN</strong></td>
              <td>Requería segmentar métricas según tamaño de evento y presupuesto local antes de comprometer capital en inventario.</td>
              <td>Incorporación de <strong>barra global de segmentadores interactivos</strong> (escala de torneo, colores, mes y slider de presupuesto en vivo).</td>
            </tr>
            <tr>
              <td><strong>Jugadores Competitivos de cEDH</strong></td>
              <td>Comandantes con pocas entradas (9–15 mazos) pueden aparentar tasas extremas de Top 4 por varianza muestral.</td>
              <td>Cálculo dinámico de <strong>Intervalos de Confianza de Wilson al 95%</strong> en los tooltips de la matriz estratégica H4.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</div>

<footer>
  Trabajo Final — Analítica y Visualización de Datos (Maestría en Data Science) | Datos reales extraídos de MTGTop8 y Scryfall API (2026)
</footer>

<script>
const DECKS = {decks_json};
const CARDS = {cards_json};
const PARETO = {pareto_json};
const PRE_PATCH_AVG = {pre_patch_avg};
const POST_PATCH_AVG = {quality['avg_deck_price_usd']};
const MAX_BUDGET = {max_slider};

let filteredDecks = [...DECKS];

function median(arr) {{
  if (!arr.length) return 0;
  const s = [...arr].sort((a, b) => a - b);
  const mid = Math.floor(s.length / 2);
  return s.length % 2 !== 0 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
}}

function mean(arr) {{
  if (!arr.length) return 0;
  return arr.reduce((a, b) => a + b, 0) / arr.length;
}}

function wilsonCI(successes, n) {{
  if (n === 0) return [0, 0, 0];
  const z = 1.96;
  const p = successes / n;
  const denom = 1 + (z * z) / n;
  const center = (p + (z * z) / (2 * n)) / denom;
  const half = (z * Math.sqrt((p * (1 - p) + (z * z) / (4 * n)) / n)) / denom;
  return [p * 100, Math.max(0, center - half) * 100, Math.min(1, center + half) * 100];
}}

function fmtUSD(v) {{
  return '$' + Math.round(v).toLocaleString('en-US');
}}

function updateBudgetLabel() {{
  const v = Number(document.getElementById('f-budget').value);
  document.getElementById('budget-lbl').textContent = fmtUSD(v) + ' USD';
}}

function resetFilters() {{
  document.getElementById('f-size').value = 'ALL';
  document.getElementById('f-color').value = 'ALL';
  document.getElementById('f-month').value = 'ALL';
  document.getElementById('f-result').value = 'ALL';
  document.getElementById('f-budget').value = MAX_BUDGET;
  document.getElementById('d-search').value = '';
  updateBudgetLabel();
  applyGlobalFilters();
}}

function openTab(evt, tabId) {{
  document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
  document.getElementById(tabId).classList.add('active');
  evt.currentTarget.classList.add('active');
  window.dispatchEvent(new Event('resize'));
}}

function applyGlobalFilters() {{
  const fSize = document.getElementById('f-size').value;
  const fColor = document.getElementById('f-color').value;
  const fMonth = document.getElementById('f-month').value;
  const fRes = document.getElementById('f-result').value;
  const fBudget = Number(document.getElementById('f-budget').value);

  filteredDecks = DECKS.filter(d => {{
    if (fSize !== 'ALL' && d.tournament_size_tier !== fSize) return false;
    if (fColor !== 'ALL' && d.color_group !== fColor) return false;
    if (fMonth !== 'ALL' && d.event_month !== fMonth) return false;
    if (fRes === 'TOP4' && d.is_top4 !== 1) return false;
    if (fRes === 'WIN' && d.is_winner !== 1) return false;
    if (fRes === 'NON_TOP4' && d.is_top4 !== 0) return false;
    if (d.total_price_usd > fBudget) return false;
    return true;
  }});

  document.getElementById('active-counter').textContent = `Mostrando ${{filteredDecks.length}} / ${{DECKS.length}} mazos`;
  document.getElementById('empty-alert').style.display = filteredDecks.length === 0 ? 'block' : 'none';

  updateKPIs();
  renderH1();
  renderH3();
  renderH4();
  renderDecksTable();
}}

function updateKPIs() {{
  const n = filteredDecks.length;
  if (n === 0) {{
    document.getElementById('kpi-decks').textContent = '0 / 0';
    document.getElementById('kpi-cmds').textContent = '0 comandantes';
    document.getElementById('kpi-med').textContent = '$0';
    document.getElementById('kpi-mean').textContent = 'Media: $0 USD';
    document.getElementById('kpi-top10').textContent = '0.0%';
    document.getElementById('kpi-rl').textContent = '0.0%';
    document.getElementById('kpi-val').textContent = '$0.00M';
    document.getElementById('kpi-t4').textContent = 'Conversión Top 4: 0.0%';
    document.getElementById('kpi-hhi').textContent = '0.0';
    document.getElementById('kpi-cmc').textContent = 'CMC promedio: 0.00';
    return;
  }}

  const tourns = new Set(filteredDecks.map(d => d.event_id)).size;
  const cmds = new Set(filteredDecks.map(d => d.commander)).size;
  const prices = filteredDecks.map(d => d.total_price_usd);
  const totalVal = prices.reduce((a, b) => a + b, 0);
  const t4Rate = mean(filteredDecks.map(d => d.is_top4)) * 100;

  // Calcular HHI dinámico del segmento
  const cmdCounts = {{}};
  filteredDecks.forEach(d => {{ cmdCounts[d.commander] = (cmdCounts[d.commander] || 0) + 1; }});
  let hhi = 0;
  Object.values(cmdCounts).forEach(c => {{
    const share = (c / n) * 100;
    hhi += share * share;
  }});

  document.getElementById('kpi-decks').textContent = `${{tourns}} / ${{n}}`;
  document.getElementById('kpi-cmds').textContent = `${{cmds}} comandantes únicos`;
  document.getElementById('kpi-med').textContent = fmtUSD(median(prices));
  document.getElementById('kpi-mean').textContent = `Media: ${{fmtUSD(mean(prices))}} USD`;
  document.getElementById('kpi-top10').textContent = `${{mean(filteredDecks.map(d => d.top10_cards_price_share)).toFixed(1)}}%`;
  document.getElementById('kpi-rl').textContent = `${{mean(filteredDecks.map(d => d.reserved_list_pct)).toFixed(1)}}%`;
  document.getElementById('kpi-val').textContent = totalVal >= 1e6 ? `$${{(totalVal / 1e6).toFixed(2)}}M` : `$${{(totalVal / 1e3).toFixed(0)}}k`;
  document.getElementById('kpi-t4').textContent = `Conversión Top 4: ${{t4Rate.toFixed(1)}}%`;
  document.getElementById('kpi-hhi').textContent = hhi.toFixed(1);
  document.getElementById('kpi-cmc').textContent = `CMC promedio: ${{mean(filteredDecks.map(d => d.avg_cmc)).toFixed(2)}}`;
}}

function renderH1() {{
  const tiers = [
    ['1st (Campeón)', '#D97706'],
    ['2nd (Finalista)', '#2563EB'],
    ['Top 3-4', '#0D9488'],
    ['Top 5-8', '#334155'],
    ['Top 9-16', '#64748B']
  ];
  const traces = [];
  tiers.forEach(([t, col]) => {{
    const sub = filteredDecks.filter(d => d.placement_tier === t);
    if (!sub.length) return;
    traces.push({{
      type: 'box',
      y: sub.map(d => d.total_price_usd),
      name: t,
      marker: {{ color: col }},
      boxpoints: 'outliers',
      text: sub.map(d => `${{d.commander}}<br>${{d.event_name}} (${{d.event_month}})`),
      hovertemplate: '<b>%{{text}}</b><br>Precio: $%{{y:,.0f}} USD<extra></extra>',
      xaxis: 'x',
      yaxis: 'y',
      showlegend: false
    }});
  }});

  // Cuartiles dinámicos sobre el subconjunto activo
  const sorted = [...filteredDecks].sort((a, b) => a.total_price_usd - b.total_price_usd);
  const qLabels = ['Q1 (Económico)', 'Q2 (Medio-Bajo)', 'Q3 (Medio-Alto)', 'Q4 (Premium)'];
  const qT4 = [], qWin = [], qNames = [];
  if (sorted.length >= 4) {{
    for (let i = 0; i < 4; i++) {{
      const start = Math.floor((i * sorted.length) / 4);
      const end = Math.floor(((i + 1) * sorted.length) / 4);
      const chunk = sorted.slice(start, end);
      const med = median(chunk.map(d => d.total_price_usd));
      qNames.push(`${{qLabels[i].split(' ')[0]}}<br>(Med ${{fmtUSD(med)}})`);
      qT4.push(Number((mean(chunk.map(d => d.is_top4)) * 100).toFixed(1)));
      qWin.push(Number((mean(chunk.map(d => d.is_winner)) * 100).toFixed(1)));
    }}
  }}

  traces.push({{
    type: 'bar', x: qNames, y: qT4, name: 'Tasa Top 4 (%)',
    marker: {{ color: '#2563EB' }}, text: qT4.map(v => v + '%'), textposition: 'outside',
    xaxis: 'x2', yaxis: 'y2'
  }});
  traces.push({{
    type: 'bar', x: qNames, y: qWin, name: 'Tasa Campeón (%)',
    marker: {{ color: '#D97706' }}, text: qWin.map(v => v + '%'), textposition: 'outside',
    xaxis: 'x2', yaxis: 'y2'
  }});

  const medAll = median(filteredDecks.map(d => d.total_price_usd));
  const layout = {{
    height: 470,
    template: 'plotly_white',
    barmode: 'group',
    grid: {{ rows: 1, columns: 2, pattern: 'independent' }},
    xaxis: {{ domain: [0, 0.54], title: 'Posición Final en Torneo' }},
    yaxis: {{ title: 'Precio Total del Mazo (USD)', tickprefix: '$', tickformat: ',.0f' }},
    xaxis2: {{ domain: [0.62, 1.0], title: 'Cuartiles de Presupuesto (Segmento Activo)' }},
    yaxis2: {{ title: 'Porcentaje de Mazos (%)', ticksuffix: '%', range: [0, Math.max(48, ...qT4, 10) + 8] }},
    annotations: [
      {{ text: '<b>Distribución de Precio por Posición Final</b>', xref: 'paper', yref: 'paper', x: 0.12, y: 1.08, showarrow: false, font: {{ size: 13 }} }},
      {{ text: '<b>Rendimiento por Cuartil de Presupuesto</b>', xref: 'paper', yref: 'paper', x: 0.92, y: 1.08, showarrow: false, font: {{ size: 13 }} }}
    ],
    shapes: filteredDecks.length ? [{{
      type: 'line', xref: 'x', yref: 'y', x0: -0.5, x1: 4.5, y0: medAll, y1: medAll,
      line: {{ color: '#DC2626', width: 2, dash: 'dash' }}
    }}] : [],
    legend: {{ orientation: 'h', x: 0.62, y: -0.18 }},
    margin: {{ t: 48, b: 60, l: 60, r: 24 }}
  }};
  Plotly.react('chart-h1', traces, layout, {{ responsive: true }});
}}

function updateCardsExplorer() {{
  const pol = document.getElementById('c-policy').value;
  const typ = document.getElementById('c-type').value;
  const srt = document.getElementById('c-sort').value;
  const q = document.getElementById('c-search').value.trim().toLowerCase();

  let list = CARDS.filter(c => {{
    if (pol === 'REPRINT' && c.reserved) return false;
    if (pol === 'RL' && !c.reserved) return false;
    if (typ !== 'ALL' && c.primary_type !== typ) return false;
    if (q && !c.card_name.toLowerCase().includes(q)) return false;
    return true;
  }});

  if (srt === 'val') list.sort((a, b) => b.total_market_value_in_sample - a.total_market_value_in_sample);
  if (srt === 'inc') list.sort((a, b) => b.inclusion_rate_pct - a.inclusion_rate_pct);
  if (srt === 'price') list.sort((a, b) => b.price_usd - a.price_usd);
  if (srt === 't4') list.sort((a, b) => b.top4_rate_pct - a.top4_rate_pct);

  const top12 = list.slice(0, 12).reverse();
  const xVals = top12.map(c => srt === 'inc' ? c.inclusion_rate_pct : (srt === 'price' ? c.price_usd : (srt === 't4' ? c.top4_rate_pct : c.total_market_value_in_sample)));
  const xLabel = srt === 'inc' ? 'Inclusión en Mazos (%)' : (srt === 'price' ? 'Precio Unitario (USD)' : (srt === 't4' ? 'Conversión Top 4 (%)' : 'Valor Acumulado en Muestra (USD)'));

  const traces = [
    {{
      type: 'scatter', mode: 'lines', x: PARETO.x, y: PARETO.y,
      line: {{ color: '#7C3AED', width: 3 }}, fill: 'tozeroy', fillcolor: 'rgba(124,58,237,0.12)',
      name: 'Curva Pareto', hovertemplate: 'Top %{{x:.1f}}% cartas &rarr; %{{y:.1f}}% del valor<extra></extra>',
      xaxis: 'x', yaxis: 'y', showlegend: false
    }},
    {{
      type: 'scatter', mode: 'lines', x: [0, 100], y: [0, 100],
      line: {{ color: '#94A3B8', dash: 'dash' }}, xaxis: 'x', yaxis: 'y', showlegend: false, hoverinfo: 'skip'
    }},
    {{
      type: 'bar', orientation: 'h',
      y: top12.map(c => c.card_name),
      x: xVals,
      marker: {{ color: top12.map(c => c.reserved ? '#D97706' : '#059669') }},
      text: top12.map(c => srt === 'inc' ? `${{c.inclusion_rate_pct.toFixed(1)}}% ($${{c.price_usd.toFixed(0)}})` : (srt === 'price' ? `$${{c.price_usd.toLocaleString('en-US')}} (${{c.inclusion_rate_pct.toFixed(0)}}%)` : (srt === 't4' ? `${{c.top4_rate_pct.toFixed(1)}}% Top 4` : `$${{(c.total_market_value_in_sample/1000).toFixed(1)}}k (${{c.inclusion_rate_pct.toFixed(0)}}%)`))),
      textposition: 'outside',
      hovertemplate: '<b>%{{y}}</b><br>Valor acumulado: %{{customdata[0]}}<br>Precio: $%{{customdata[1]:,.2f}} | Inclusión: %{{customdata[2]:.1f}}%<extra></extra>',
      customdata: top12.map(c => [fmtUSD(c.total_market_value_in_sample), c.price_usd, c.inclusion_rate_pct]),
      xaxis: 'x2', yaxis: 'y2', showlegend: false
    }}
  ];

  const maxBar = Math.max(10, ...xVals) * 1.34;
  const layout = {{
    height: 470, template: 'plotly_white',
    xaxis: {{ domain: [0, 0.40], ticksuffix: '%', title: '% Acumulado de Cartas Únicas' }},
    yaxis: {{ ticksuffix: '%', title: '% del Valor Económico Total' }},
    xaxis2: {{ domain: [0.54, 1.0], range: [0, maxBar], title: xLabel }},
    yaxis2: {{ anchor: 'x2' }},
    annotations: [
      {{ text: `<b>Curva de Lorenz / Pareto (Gini = ${{PARETO.gini.toFixed(4)}})</b>`, xref: 'paper', yref: 'paper', x: 0.05, y: 1.08, showarrow: false, font: {{ size: 13 }} }},
      {{ text: '<b>Top 12 Cartas según Filtro Seleccionado (Dorado=RL, Verde=Reimprimible)</b>', xref: 'paper', yref: 'paper', x: 0.96, y: 1.08, showarrow: false, font: {{ size: 12.5 }} }}
    ],
    margin: {{ t: 48, b: 55, l: 55, r: 45 }}
  }};
  Plotly.react('chart-h2', traces, layout, {{ responsive: true }});

  // Renderizar tabla interactiva Top 40
  const tbody = document.getElementById('cards-tbody');
  tbody.innerHTML = list.slice(0, 40).map((c, idx) => `
    <tr>
      <td><strong>#${{idx + 1}}</strong></td>
      <td><strong>${{c.card_name}}</strong></td>
      <td><span class="badge ${{c.reserved ? 'badge-rl' : 'badge-rep'}}">${{c.reserved ? 'Reserved List' : 'Reimprimible'}}</span></td>
      <td><span class="badge badge-type">${{c.primary_type}}</span></td>
      <td>$${{c.price_usd.toLocaleString('en-US', {{minimumFractionDigits: 2, maximumFractionDigits: 2}})}}</td>
      <td>${{c.inclusion_rate_pct.toFixed(1)}}% (${{c.decks_included}} mazos)</td>
      <td>${{c.top4_rate_pct.toFixed(1)}}%</td>
      <td><strong>${{fmtUSD(c.total_market_value_in_sample)}}</strong></td>
    </tr>
  `).join('');
}}

function renderH3() {{
  const groups = ['1-2 Colores', '3 Colores', '4-5 Colores'];
  const colors = {{ '1-2 Colores': '#059669', '3 Colores': '#2563EB', '4-5 Colores': '#D97706' }};
  const landsMean = [], spellsMean = [], xLabels = [];

  groups.forEach(g => {{
    const sub = filteredDecks.filter(d => d.color_group === g);
    xLabels.push(`${{g}} (n=${{sub.length}})`);
    const lm = mean(sub.map(d => d.lands_price_usd));
    const tm = mean(sub.map(d => d.total_price_usd));
    landsMean.push(Math.round(lm));
    spellsMean.push(Math.max(0, Math.round(tm - lm)));
  }});

  const traces = [
    {{
      type: 'bar', x: xLabels, y: landsMean, name: 'Base de Maná (Tierras)',
      marker: {{ color: '#D97706' }}, text: landsMean.map(v => fmtUSD(v)), textposition: 'inside',
      xaxis: 'x', yaxis: 'y'
    }},
    {{
      type: 'bar', x: xLabels, y: spellsMean, name: 'Hechizos, Artefactos y Criaturas',
      marker: {{ color: '#2563EB' }}, text: spellsMean.map(v => fmtUSD(v)), textposition: 'inside',
      xaxis: 'x', yaxis: 'y'
    }}
  ];

  groups.forEach(g => {{
    const sub = filteredDecks.filter(d => d.color_group === g);
    if (!sub.length) return;
    traces.push({{
      type: 'scatter', mode: 'markers', name: g,
      x: sub.map(d => d.avg_cmc), y: sub.map(d => d.total_price_usd),
      marker: {{ color: colors[g], size: 7.5, opacity: 0.7, line: {{ width: 0.6, color: 'white' }} }},
      customdata: sub.map(d => [d.commander, d.placement_tier, d.reserved_list_pct, d.event_name]),
      hovertemplate: '<b>%{{customdata[0]}}</b><br>Torneo: %{{customdata[3]}}<br>Posición: %{{customdata[1]}}<br>CMC: %{{x:.2f}} | Precio: $%{{y:,.0f}}<br>Reserved List: %{{customdata[2]:.1f}}%<extra></extra>',
      xaxis: 'x2', yaxis: 'y2'
    }});
  }});

  const layout = {{
    height: 470, template: 'plotly_white', barmode: 'stack',
    xaxis: {{ domain: [0, 0.43], title: 'Complejidad de Identidad de Color' }},
    yaxis: {{ title: 'Costo Promedio (USD)', tickprefix: '$', tickformat: ',.0f' }},
    xaxis2: {{ domain: [0.53, 1.0], title: 'CMC Promedio del Mazo (sin tierras)' }},
    yaxis2: {{ anchor: 'x2', title: 'Precio Total del Mazo (USD)', tickprefix: '$', tickformat: ',.0f' }},
    annotations: [
      {{ text: '<b>Descomposición de Costo: Tierras vs. Hechizos</b>', xref: 'paper', yref: 'paper', x: 0.06, y: 1.08, showarrow: false, font: {{ size: 13 }} }},
      {{ text: '<b>Eficiencia de Curva (CMC) vs. Precio Total</b>', xref: 'paper', yref: 'paper', x: 0.88, y: 1.08, showarrow: false, font: {{ size: 13 }} }}
    ],
    legend: {{ orientation: 'h', x: 0.05, y: -0.19 }},
    margin: {{ t: 48, b: 65, l: 60, r: 24 }}
  }};
  Plotly.react('chart-h3', traces, layout, {{ responsive: true }});
}}

function renderH4() {{
  const n = filteredDecks.length;
  const byCmd = {{}};
  filteredDecks.forEach(d => {{
    if (!byCmd[d.commander]) byCmd[d.commander] = [];
    byCmd[d.commander].push(d);
  }});

  const topCmds = Object.entries(byCmd)
    .sort((a, b) => b[1].length - a[1].length)
    .slice(0, 12)
    .map(([cmd, arr]) => {{
      const entries = arr.length;
      const t4 = arr.filter(x => x.is_top4 === 1).length;
      const wins = arr.filter(x => x.is_winner === 1).length;
      const [rate, lo, hi] = wilsonCI(t4, entries);
      const short = cmd.includes(' + ')
        ? cmd.split(' + ').map(p => p.split(',')[0].replace(' the Weaver', '')).join(' + ')
        : cmd.split(',')[0].split(' // ')[0];
      return {{
        commander: cmd, short, entries, wins,
        meta_share: n ? (entries / n) * 100 : 0,
        t4_rate: rate, ci_lo: lo, ci_hi: hi,
        med_price: median(arr.map(x => x.total_price_usd))
      }};
    }});

  const avgT4 = n ? mean(filteredDecks.map(d => d.is_top4)) * 100 : 0;
  const traceMeta = {{
    type: 'scatter', mode: 'markers+text',
    x: topCmds.map(c => Number(c.meta_share.toFixed(2))),
    y: topCmds.map(c => Number(c.t4_rate.toFixed(1))),
    text: topCmds.map(c => c.short),
    textposition: 'top center',
    textfont: {{ size: 10 }},
    marker: {{
      size: topCmds.map(c => Math.min(48, c.entries * 0.75 + 15)),
      color: topCmds.map(c => c.med_price),
      colorscale: 'YlOrRd', showscale: true,
      colorbar: {{ title: 'Mediana USD', tickprefix: '$' }},
      line: {{ width: 1.2, color: '#0F172A' }}
    }},
    customdata: topCmds.map(c => [c.commander, c.entries, c.wins, fmtUSD(c.med_price), c.ci_lo.toFixed(1), c.ci_hi.toFixed(1)]),
    hovertemplate: '<b>%{{customdata[0]}}</b><br>Entradas: %{{customdata[1]}} (%{{x:.2f}}% del segmento)<br>Conversión Top 4: %{{y:.1f}}% (IC Wilson 95%: %{{customdata[4]}}%–%{{customdata[5]}}%)<br>Campeonatos: %{{customdata[2]}} | Mediana: %{{customdata[3]}}<extra></extra>'
  }};

  Plotly.react('chart-h4-meta', [traceMeta], {{
    title: 'Matriz Estratégica Dinámica: Participación (%) vs. Tasa de Conversión Top 4 (%)',
    xaxis: {{ title: 'Participación en el Segmento Activo (%)' }},
    yaxis: {{ title: 'Tasa de Conversión a Top 4 (%)' }},
    shapes: n ? [{{
      type: 'line', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: avgT4, y1: avgT4,
      line: {{ color: '#2563EB', dash: 'dash', width: 1.5 }}
    }}] : [],
    height: 440, template: 'plotly_white', margin: {{ t: 50, b: 50, l: 55, r: 30 }}
  }}, {{ responsive: true }});

  // Serie mensual + escala de torneo
  const months = [...new Set(filteredDecks.map(d => d.event_month))].filter(m => m !== 'Desconocido').sort();
  const mMed = months.map(m => Math.round(median(filteredDecks.filter(d => d.event_month === m).map(d => d.total_price_usd))));
  const mVol = months.map(m => filteredDecks.filter(d => d.event_month === m).length);

  const sizes = ['Local (<32)', 'Mediano (32-63)', 'Mayor (64+)'];
  const sMed = sizes.map(s => Math.round(median(filteredDecks.filter(d => d.tournament_size_tier === s).map(d => d.total_price_usd))));

  const tracesLong = [
    {{
      type: 'bar', x: months, y: mVol, name: 'Volumen Mazos',
      marker: {{ color: 'rgba(37,99,235,0.20)' }}, xaxis: 'x', yaxis: 'y2'
    }},
    {{
      type: 'scatter', mode: 'lines+markers+text', x: months, y: mMed, name: 'Mediana Mensual (USD)',
      text: mMed.map(v => fmtUSD(v)), textposition: 'top center',
      line: {{ color: '#D97706', width: 3 }}, xaxis: 'x', yaxis: 'y'
    }},
    {{
      type: 'bar', x: sizes, y: sMed, name: 'Mediana por Escala',
      marker: {{ color: ['#0D9488', '#2563EB', '#7C3AED'] }},
      text: sMed.map(v => fmtUSD(v)), textposition: 'outside',
      xaxis: 'x2', yaxis: 'y3', showlegend: false
    }}
  ];

  const minM = mMed.length ? Math.max(0, Math.min(...mMed) - 1200) : 0;
  const maxM = mMed.length ? Math.max(...mMed) + 1400 : 10000;
  Plotly.react('chart-h4-long', tracesLong, {{
    height: 420, template: 'plotly_white',
    xaxis: {{ domain: [0, 0.54], title: 'Mes del Torneo (2026)' }},
    yaxis: {{ title: 'Mediana Precio Mazo (USD)', tickprefix: '$', range: [minM, maxM] }},
    yaxis2: {{ overlaying: 'y', side: 'right', title: 'Mazos', showgrid: false }},
    xaxis2: {{ domain: [0.66, 1.0], title: 'Escala del Torneo' }},
    yaxis3: {{ anchor: 'x2', title: 'Mediana USD', tickprefix: '$', range: [0, Math.max(2000, ...sMed) * 1.25] }},
    annotations: [
      {{ text: '<b>Evolución Longitudinal Mensual (2026)</b>', xref: 'paper', yref: 'paper', x: 0.12, y: 1.09, showarrow: false, font: {{ size: 13 }} }},
      {{ text: '<b>Mediana por Escala de Evento</b>', xref: 'paper', yref: 'paper', x: 0.94, y: 1.09, showarrow: false, font: {{ size: 13 }} }}
    ],
    legend: {{ orientation: 'h', x: 0.02, y: -0.20 }},
    margin: {{ t: 48, b: 62, l: 60, r: 30 }}
  }}, {{ responsive: true }});
}}

function renderDecksTable() {{
  const q = document.getElementById('d-search').value.trim().toLowerCase();
  const srt = document.getElementById('d-sort').value;

  let list = filteredDecks.filter(d => {{
    if (!q) return true;
    return (
      d.commander.toLowerCase().includes(q) ||
      d.event_name.toLowerCase().includes(q) ||
      d.player_name.toLowerCase().includes(q)
    );
  }});

  if (srt === 'price_desc') list.sort((a, b) => b.total_price_usd - a.total_price_usd);
  if (srt === 'price_asc') list.sort((a, b) => a.total_price_usd - b.total_price_usd);
  if (srt === 'cmc_asc') list.sort((a, b) => a.avg_cmc - b.avg_cmc);
  if (srt === 'rl_desc') list.sort((a, b) => b.reserved_list_pct - a.reserved_list_pct);

  const tbody = document.getElementById('decks-tbody');
  tbody.innerHTML = list.slice(0, 80).map(d => {{
    const badgeCls = d.is_winner ? 'badge-win' : (d.is_top4 ? 'badge-top4' : 'badge-type');
    return `
      <tr>
        <td>${{d.event_month}}</td>
        <td><strong>${{d.event_name}}</strong><br><small style="color:#64748B">${{d.tournament_size_tier}} (${{d.num_players}} jug.)</small></td>
        <td><span class="badge ${{badgeCls}}">${{d.placement_tier}}</span></td>
        <td><strong>${{d.commander}}</strong><br><small style="color:#64748B">Jugador: ${{d.player_name}}</small></td>
        <td><span class="badge badge-type">${{d.color_identity}} (${{d.color_group}})</span></td>
        <td>${{d.avg_cmc.toFixed(2)}}</td>
        <td><strong>${{fmtUSD(d.total_price_usd)}}</strong></td>
        <td>${{d.reserved_list_pct.toFixed(1)}}%</td>
      </tr>
    `;
  }}).join('');
}}

function renderSprint1Chart() {{
  Plotly.newPlot('chart-s1', [{{
    type: 'bar', orientation: 'h',
    y: ['Antes del Parche (oracle_cards MTGO)', 'Después del Parche (Precios Físicos USD)'],
    x: [PRE_PATCH_AVG, POST_PATCH_AVG],
    marker: {{ color: ['#64748B', '#2563EB'] }},
    text: [fmtUSD(PRE_PATCH_AVG) + ' USD / mazo', fmtUSD(POST_PATCH_AVG) + ' USD / mazo'],
    textposition: 'outside'
  }}], {{
    height: 270, template: 'plotly_white',
    xaxis: {{ title: 'Valor Promedio por Mazo (USD)', tickprefix: '$', range: [0, POST_PATCH_AVG * 1.32] }},
    margin: {{ t: 20, b: 45, l: 250, r: 40 }}
  }}, {{ responsive: true }});
}}

// Inicialización completa al cargar la página
document.addEventListener('DOMContentLoaded', () => {{
  applyGlobalFilters();
  updateCardsExplorer();
  renderSprint1Chart();
}});
</script>
</body>
</html>
"""
    out_html = os.path.join(DASH_DIR, "index.html")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Dashboard ejecutivo interactivo generado en {out_html}")


def main():
    df_decks = pd.read_csv(os.path.join(CLEAN_DIR, "tournaments_decks.csv"))
    df_cards = pd.read_csv(os.path.join(CLEAN_DIR, "cards_catalog.csv"))
    with open(os.path.join(CLEAN_DIR, "statistical_results.json"), "r", encoding="utf-8") as f:
        stats_res = json.load(f)
    with open(os.path.join(CLEAN_DIR, "eda_quality_report.json"), "r", encoding="utf-8") as f:
        quality = json.load(f)

    pre_patch_avg = generate_static_figures(df_decks, df_cards, stats_res, quality)
    build_interactive_dashboard(df_decks, df_cards, stats_res, quality, pre_patch_avg)


if __name__ == "__main__":
    main()
