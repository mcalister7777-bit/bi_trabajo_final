"""
Sprint 2: Análisis Estadístico Formal para Validación de Hipótesis (H1 - H4)
Ejecuta pruebas no paramétricas, correlación, Gini/Pareto, Chi-cuadrado, HHI e intervalos de Wilson.
Guarda todos los resultados en data/clean/statistical_results.json.
"""

import os
import json
import math
import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")


def gini_coefficient(values):
    arr = np.sort(np.asarray(values, dtype=float))
    arr = arr[arr >= 0]
    n = len(arr)
    if n == 0 or arr.sum() == 0:
        return 0.0
    index = np.arange(1, n + 1)
    return float((2 * np.sum(index * arr)) / (n * np.sum(arr)) - (n + 1) / n)


def wilson_ci(successes, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = successes / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = (z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n)) / denom
    return round(p * 100, 2), round(max(0.0, center - half) * 100, 2), round(min(1.0, center + half) * 100, 2)


def main():
    print("=== SPRINT 2: ANÁLISIS ESTADÍSTICO DE HIPÓTESIS H1-H4 ===")
    df_decks = pd.read_csv(os.path.join(CLEAN_DIR, "tournaments_decks.csv"))
    df_cards = pd.read_csv(os.path.join(CLEAN_DIR, "cards_catalog.csv"))

    results = {}

    # =========================================================================
    # H1: Precio del Mazo vs. Rendimiento Competitivo ("¿Pay-to-Win?")
    # =========================================================================
    top4_prices = df_decks.loc[df_decks["is_top4"] == 1, "total_price_usd"]
    other_prices = df_decks.loc[df_decks["is_top4"] == 0, "total_price_usd"]

    u_stat, u_p = stats.mannwhitneyu(top4_prices, other_prices, alternative="two-sided")
    rho_rank, p_rho_rank = stats.spearmanr(df_decks["total_price_usd"], df_decks["rank_num"], nan_policy="omit")
    rho_norm, p_rho_norm = stats.spearmanr(df_decks["total_price_usd"], df_decks["norm_rank"], nan_policy="omit")

    # Kruskal-Wallis por tier de posición
    tier_groups = [g["total_price_usd"].values for _, g in df_decks.groupby("placement_tier") if len(g) >= 5]
    kw_h1, kw_p1 = stats.kruskal(*tier_groups) if len(tier_groups) >= 2 else (np.nan, np.nan)

    # Cuartiles de precio vs Tasa de Top 4 y Campeón
    df_decks["price_quartile"] = pd.qcut(
        df_decks["total_price_usd"], q=4,
        labels=["Q1 (Económico)", "Q2 (Medio-Bajo)", "Q3 (Medio-Alto)", "Q4 (Premium)"]
    )
    q_summary = df_decks.groupby("price_quartile", observed=False).agg(
        n=("deck_id", "count"),
        min_usd=("total_price_usd", "min"),
        median_usd=("total_price_usd", "median"),
        max_usd=("total_price_usd", "max"),
        top4_rate_pct=("is_top4", lambda s: round(s.mean() * 100, 2)),
        win_rate_pct=("is_winner", lambda s: round(s.mean() * 100, 2)),
    ).reset_index()

    results["H1_price_vs_performance"] = {
        "top4_n": int(len(top4_prices)),
        "top4_median_usd": round(float(top4_prices.median()), 2),
        "top4_mean_usd": round(float(top4_prices.mean()), 2),
        "non_top4_n": int(len(other_prices)),
        "non_top4_median_usd": round(float(other_prices.median()), 2),
        "non_top4_mean_usd": round(float(other_prices.mean()), 2),
        "mann_whitney_u": round(float(u_stat), 2),
        "mann_whitney_p": round(float(u_p), 5),
        "significant_alpha_005": bool(u_p < 0.05),
        "kruskal_wallis_h": round(float(kw_h1), 3),
        "kruskal_wallis_p": round(float(kw_p1), 5),
        "spearman_rho_price_vs_rank": round(float(rho_rank), 4),
        "spearman_p_rank": round(float(p_rho_rank), 5),
        "spearman_rho_price_vs_norm_rank": round(float(rho_norm), 4),
        "spearman_p_norm_rank": round(float(p_rho_norm), 5),
        "quartile_breakdown": q_summary.to_dict(orient="records"),
    }

    # =========================================================================
    # H2: Concentración de Valor (Pareto / Gini) y Efecto Reserved List
    # =========================================================================
    df_c_sorted = df_cards.sort_values("total_market_value_in_sample", ascending=False).reset_index(drop=True)
    total_val = float(df_c_sorted["total_market_value_in_sample"].sum())
    n_unique_cards = len(df_c_sorted)

    df_c_sorted["cum_value_pct"] = df_c_sorted["total_market_value_in_sample"].cumsum() / total_val * 100.0
    top5_idx = max(1, int(round(n_unique_cards * 0.05)))
    top10_idx = max(1, int(round(n_unique_cards * 0.10)))
    top20_idx = max(1, int(round(n_unique_cards * 0.20)))

    top5_share = float(df_c_sorted.iloc[top5_idx - 1]["cum_value_pct"])
    top10_share = float(df_c_sorted.iloc[top10_idx - 1]["cum_value_pct"])
    top20_share = float(df_c_sorted.iloc[top20_idx - 1]["cum_value_pct"])
    gini_val = gini_coefficient(df_c_sorted["total_market_value_in_sample"].values)

    rl_cards = df_cards[df_cards["reserved"] == True]
    non_rl_cards = df_cards[df_cards["reserved"] == False]
    u_rl, p_rl = stats.mannwhitneyu(rl_cards["price_usd"], non_rl_cards["price_usd"], alternative="greater")

    rl_total_sample_val = float(rl_cards["total_market_value_in_sample"].sum())
    rl_sample_val_share = rl_total_sample_val / total_val * 100.0 if total_val > 0 else 0.0

    top15_economic = df_c_sorted.head(15)[[
        "card_name", "decks_included", "inclusion_rate_pct", "price_usd",
        "reserved", "primary_type", "total_market_value_in_sample"
    ]].to_dict(orient="records")

    top10_reprint_candidates = df_c_sorted[df_c_sorted["reserved"] == False].head(10)[[
        "card_name", "decks_included", "inclusion_rate_pct", "price_usd",
        "primary_type", "total_market_value_in_sample"
    ]].to_dict(orient="records")

    results["H2_value_concentration_pareto"] = {
        "unique_cards_played": int(n_unique_cards),
        "total_sample_market_value_usd": round(total_val, 2),
        "gini_coefficient": round(gini_val, 4),
        "top_5pct_cards_value_share_pct": round(top5_share, 2),
        "top_10pct_cards_value_share_pct": round(top10_share, 2),
        "top_20pct_cards_value_share_pct": round(top20_share, 2),
        "avg_deck_top10_cards_share_pct": round(float(df_decks["top10_cards_price_share"].mean()), 2),
        "reserved_list_unique_cards": int(len(rl_cards)),
        "reserved_list_pct_of_unique_cards": round(len(rl_cards) / n_unique_cards * 100, 2),
        "reserved_list_share_of_total_value_pct": round(rl_sample_val_share, 2),
        "rl_median_card_price_usd": round(float(rl_cards["price_usd"].median()), 2),
        "non_rl_median_card_price_usd": round(float(non_rl_cards["price_usd"].median()), 2),
        "mann_whitney_rl_vs_non_rl_u": round(float(u_rl), 2),
        "mann_whitney_rl_vs_non_rl_p": float(f"{p_rl:.3e}"),
        "top15_economic_impact_cards": top15_economic,
        "top10_reprint_candidates": top10_reprint_candidates,
    }

    # =========================================================================
    # H3: Identidad de Color, Base de Maná, Curva (CMC) y Costo
    # =========================================================================
    cg_order = ["1-2 Colores", "3 Colores", "4-5 Colores"]
    cg_groups_price = [df_decks.loc[df_decks["color_group"] == cg, "total_price_usd"].values for cg in cg_order if (df_decks["color_group"] == cg).sum() > 0]
    cg_groups_lands = [df_decks.loc[df_decks["color_group"] == cg, "lands_price_usd"].values for cg in cg_order if (df_decks["color_group"] == cg).sum() > 0]
    cg_groups_cmc = [df_decks.loc[df_decks["color_group"] == cg, "avg_cmc"].values for cg in cg_order if (df_decks["color_group"] == cg).sum() > 0]

    kw_cg_price, p_cg_price = stats.kruskal(*cg_groups_price)
    kw_cg_lands, p_cg_lands = stats.kruskal(*cg_groups_lands)
    kw_cg_cmc, p_cg_cmc = stats.kruskal(*cg_groups_cmc)

    ct_color_top4 = pd.crosstab(df_decks["color_group"], df_decks["is_top4"])
    chi2_c, p_chi2_c, _, _ = stats.chi2_contingency(ct_color_top4)

    color_summary = df_decks.groupby("color_group").agg(
        n=("deck_id", "count"),
        median_price_usd=("total_price_usd", "median"),
        mean_price_usd=("total_price_usd", "mean"),
        median_lands_usd=("lands_price_usd", "median"),
        mean_lands_usd=("lands_price_usd", "mean"),
        mean_rl_pct=("reserved_list_pct", "mean"),
        mean_cmc=("avg_cmc", "mean"),
        top4_rate_pct=("is_top4", lambda s: round(s.mean() * 100, 2)),
        win_rate_pct=("is_winner", lambda s: round(s.mean() * 100, 2)),
    ).reindex(cg_order).reset_index()

    for col in ["median_price_usd", "mean_price_usd", "median_lands_usd", "mean_lands_usd", "mean_rl_pct"]:
        color_summary[col] = color_summary[col].round(2)
    color_summary["mean_cmc"] = color_summary["mean_cmc"].round(3)

    results["H3_color_identity_and_cost"] = {
        "kruskal_price_h": round(float(kw_cg_price), 3),
        "kruskal_price_p": float(f"{p_cg_price:.3e}"),
        "kruskal_lands_h": round(float(kw_cg_lands), 3),
        "kruskal_lands_p": float(f"{p_cg_lands:.3e}"),
        "kruskal_cmc_h": round(float(kw_cg_cmc), 3),
        "kruskal_cmc_p": float(f"{p_cg_cmc:.3e}"),
        "chi2_color_vs_top4": round(float(chi2_c), 3),
        "chi2_p": round(float(p_chi2_c), 5),
        "by_color_group": color_summary.to_dict(orient="records"),
    }

    # =========================================================================
    # H4: Concentración del Metajuego (HHI), Tamaño de Torneo y Evolución Temporal
    # =========================================================================
    cmd_counts = df_decks["commander"].value_counts()
    shares_pct = (cmd_counts / len(df_decks)) * 100.0
    hhi = float(np.sum(shares_pct.values ** 2))
    top5_meta_share = float(shares_pct.head(5).sum())
    top10_meta_share = float(shares_pct.head(10).sum())

    top12_cmds = []
    for cmd, cnt in cmd_counts.head(12).items():
        sub = df_decks[df_decks["commander"] == cmd]
        t4_rate, ci_lo, ci_hi = wilson_ci(int(sub["is_top4"].sum()), int(cnt))
        top12_cmds.append({
            "commander": cmd,
            "entries": int(cnt),
            "meta_share_pct": round(cnt / len(df_decks) * 100, 2),
            "top4_count": int(sub["is_top4"].sum()),
            "wins": int(sub["is_winner"].sum()),
            "top4_rate_pct": t4_rate,
            "wilson_ci_low": ci_lo,
            "wilson_ci_high": ci_hi,
            "median_price_usd": round(float(sub["total_price_usd"].median()), 2),
            "avg_cmc": round(float(sub["avg_cmc"].mean()), 3),
            "color_identity": str(sub["color_identity"].mode().iloc[0]),
        })

    # Evolución longitudinal mensual
    monthly = df_decks.groupby("event_month").agg(
        tournaments=("event_id", "nunique"),
        decks=("deck_id", "count"),
        median_price_usd=("total_price_usd", "median"),
        mean_price_usd=("total_price_usd", "mean"),
        avg_rl_pct=("reserved_list_pct", "mean"),
        avg_players=("num_players", "mean"),
    ).reset_index().sort_values("event_month")
    for c in ["median_price_usd", "mean_price_usd", "avg_rl_pct", "avg_players"]:
        monthly[c] = monthly[c].round(2)

    # Por tamaño de torneo
    size_order = ["Local (<32)", "Mediano (32-63)", "Mayor (64+)"]
    sz_groups = [df_decks.loc[df_decks["tournament_size_tier"] == st, "total_price_usd"].values for st in size_order if (df_decks["tournament_size_tier"] == st).sum() >= 5]
    kw_sz, p_sz = stats.kruskal(*sz_groups) if len(sz_groups) >= 2 else (np.nan, np.nan)

    size_summary = df_decks.groupby("tournament_size_tier").agg(
        tournaments=("event_id", "nunique"),
        decks=("deck_id", "count"),
        median_price_usd=("total_price_usd", "median"),
        mean_price_usd=("total_price_usd", "mean"),
        avg_rl_pct=("reserved_list_pct", "mean"),
    ).reindex([s for s in size_order if s in df_decks["tournament_size_tier"].unique()]).reset_index()
    for c in ["median_price_usd", "mean_price_usd", "avg_rl_pct"]:
        size_summary[c] = size_summary[c].round(2)

    results["H4_meta_and_longitudinal"] = {
        "unique_commanders": int(len(cmd_counts)),
        "hhi_index": round(hhi, 1),
        "top5_commanders_meta_share_pct": round(top5_meta_share, 2),
        "top10_commanders_meta_share_pct": round(top10_meta_share, 2),
        "top12_commanders": top12_cmds,
        "monthly_longitudinal": monthly.to_dict(orient="records"),
        "kruskal_size_tier_price_h": round(float(kw_sz), 3) if not np.isnan(kw_sz) else None,
        "kruskal_size_tier_price_p": round(float(p_sz), 5) if not np.isnan(p_sz) else None,
        "by_tournament_size": size_summary.to_dict(orient="records"),
    }

    out_path = os.path.join(CLEAN_DIR, "statistical_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(json.dumps({
        "H1_p_mannwhitney": results["H1_price_vs_performance"]["mann_whitney_p"],
        "H1_top4_med": results["H1_price_vs_performance"]["top4_median_usd"],
        "H1_other_med": results["H1_price_vs_performance"]["non_top4_median_usd"],
        "H2_gini": results["H2_value_concentration_pareto"]["gini_coefficient"],
        "H2_top10pct_share": results["H2_value_concentration_pareto"]["top_10pct_cards_value_share_pct"],
        "H2_rl_share": results["H2_value_concentration_pareto"]["reserved_list_share_of_total_value_pct"],
        "H3_kw_price_p": results["H3_color_identity_and_cost"]["kruskal_price_p"],
        "H4_hhi": results["H4_meta_and_longitudinal"]["hhi_index"],
        "H4_top5_share": results["H4_meta_and_longitudinal"]["top5_commanders_meta_share_pct"],
    }, indent=2, ensure_ascii=False))
    print(f"\n[OK] Resultados estadísticos guardados en {out_path}")


if __name__ == "__main__":
    main()
