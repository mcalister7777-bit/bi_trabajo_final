"""
Sprint 1 - Paso 2: Limpieza, enriquecimiento con precios de Scryfall, control de calidad y EDA.
Genera:
  - data/clean/tournaments_decks.csv  (tabla principal de hechos a nivel mazo-torneo)
  - data/clean/deck_cards.csv         (tabla relacional carta-mazo enriquecida)
  - data/clean/cards_catalog.csv      (catálogo analítico de cartas únicas jugadas)
  - data/clean/eda_quality_report.json (reporte estructurado de calidad de datos y EDA)
"""

import os
import re
import gzip
import json
import time
import requests
import unicodedata
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
os.makedirs(CLEAN_DIR, exist_ok=True)

WUBRG_ORDER = ["W", "U", "B", "R", "G"]


def normalize_name(name: str) -> str:
    if not isinstance(name, str):
        return ""
    s = name.strip()
    s = s.replace("’", "'").replace("`", "'").replace("“", '"').replace("”", '"')
    # Normalizar acentos (e.g. Lim-Dûl's Vault -> lim-dul's vault)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def primary_card_type(type_line: str) -> str:
    if not isinstance(type_line, str):
        return "Other"
    t = type_line.split("//")[0]
    for ctype in ["Land", "Creature", "Artifact", "Instant", "Sorcery", "Enchantment", "Planeswalker", "Battle"]:
        if ctype in t:
            return ctype
    return "Other"


def load_scryfall_index(path: str):
    """Carga Scryfall oracle_cards.jsonl.gz y construye un índice rápido por nombre normalizado."""
    print(f"[Scryfall] Indexando {path} ...")
    exact_idx = {}
    front_idx = {}
    slash_idx = {}

    total_oracle = 0
    price_sources = {"usd": 0, "usd_foil": 0, "usd_etched": 0, "eur_conv": 0, "missing": 0}

    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            c = json.loads(line)
            total_oracle += 1
            prices = c.get("prices") or {}

            usd = None
            src = "missing"
            if prices.get("usd") is not None:
                usd = float(prices["usd"])
                src = "usd"
            elif prices.get("usd_foil") is not None:
                usd = float(prices["usd_foil"])
                src = "usd_foil"
            elif prices.get("usd_etched") is not None:
                usd = float(prices["usd_etched"])
                src = "usd_etched"
            elif prices.get("eur") is not None:
                usd = round(float(prices["eur"]) * 1.08, 2)
                src = "eur_conv"

            eur = float(prices["eur"]) if prices.get("eur") is not None else (round(usd / 1.08, 2) if usd is not None else None)
            price_sources[src] += 1

            rec = {
                "scryfall_name": c.get("name"),
                "price_usd": usd,
                "price_eur": eur,
                "price_source": src,
                "cmc": float(c.get("cmc", 0.0)),
                "color_identity": "".join([col for col in WUBRG_ORDER if col in (c.get("color_identity") or [])]),
                "type_line": c.get("type_line", ""),
                "primary_type": primary_card_type(c.get("type_line", "")),
                "rarity": c.get("rarity", "unknown"),
                "reserved": bool(c.get("reserved", False)),
                "set_code": c.get("set", ""),
                "set_name": c.get("set_name", ""),
                "released_at": c.get("released_at", ""),
                "edhrec_rank": c.get("edhrec_rank"),
            }

            full_norm = normalize_name(c.get("name", ""))
            exact_idx[full_norm] = rec

            if " // " in c.get("name", ""):
                front = normalize_name(c["name"].split(" // ")[0])
                if front not in front_idx:
                    front_idx[front] = rec
                slash = normalize_name(c["name"].replace(" // ", "/"))
                slash_idx[slash] = rec
                slash2 = normalize_name(c["name"].replace(" // ", " / "))
                slash_idx[slash2] = rec

    print(f"[Scryfall] {total_oracle:,} cartas indexadas.")
    return exact_idx, front_idx, slash_idx, total_oracle


def lookup_card(raw_name, exact_idx, front_idx, slash_idx):
    n = normalize_name(raw_name)
    if n in exact_idx:
        return exact_idx[n], "exact"
    if n in slash_idx:
        return slash_idx[n], "split_slash"
    if n in front_idx:
        return front_idx[n], "front_face"
    # Intento adicional: quitar espacios alrededor de '/' o tomar parte antes de '/'
    if "/" in n:
        p0 = n.split("/")[0].strip()
        if p0 in front_idx:
            return front_idx[p0], "front_face_split"
        if p0 in exact_idx:
            return exact_idx[p0], "front_exact"
    return None, "unmatched"


def parse_rank(rank_raw):
    s = str(rank_raw).strip()
    if s == "1":
        return 1.0, "1st (Campeón)", 1, 1
    if s == "2":
        return 2.0, "2nd (Finalista)", 0, 1
    if s in ("3-4", "3", "4"):
        return 3.5, "Top 3-4", 0, 1
    if s in ("5-8", "5", "6", "7", "8"):
        return 6.5, "Top 5-8", 0, 0
    if s in ("9-16", "9", "10", "11", "12", "13", "14", "15", "16"):
        return 12.5, "Top 9-16", 0, 0
    # Fallback numérico
    m = re.match(r"^(\d+)", s)
    if m:
        v = float(m.group(1))
        if v == 1:
            return 1.0, "1st (Campeón)", 1, 1
        elif v <= 4:
            return v, "Top 3-4", 0, 1
        elif v <= 8:
            return v, "Top 5-8", 0, 0
        else:
            return v, "Top 9-16", 0, 0
    return np.nan, "Otro", 0, 0


def parse_date(d):
    if pd.isna(d):
        return pd.NaT
    try:
        return pd.to_datetime(str(d).strip(), format="%d/%m/%y")
    except Exception:
        return pd.NaT


def classify_tournament_size(n):
    if pd.isna(n):
        return "Desconocido"
    if n >= 64:
        return "Mayor (64+)"
    if n >= 32:
        return "Mediano (32-63)"
    return "Local (<32)"


def color_group(num_colors):
    if num_colors <= 2:
        return "1-2 Colores"
    elif num_colors == 3:
        return "3 Colores"
    return "4-5 Colores"


def main():
    print("=== SPRINT 1: LIMPIEZA, ENRIQUECIMIENTO Y EDA ===")
    raw_decks = pd.read_csv(os.path.join(RAW_DIR, "raw_tournaments_decks.csv"))
    raw_cards = pd.read_csv(os.path.join(RAW_DIR, "raw_deck_cards.csv"))
    oracle_path = os.path.join(RAW_DIR, "oracle_cards.jsonl.gz")

    quality = {
        "raw_tournaments": int(raw_decks["event_id"].nunique()),
        "raw_decks": int(len(raw_decks)),
        "raw_deck_card_rows": int(len(raw_cards)),
        "raw_unique_card_names": int(raw_cards["card_name_raw"].nunique()),
    }

    # 1. Deduplicación inicial
    decks_before_dedup = len(raw_decks)
    raw_decks = raw_decks.drop_duplicates(subset=["deck_id"]).copy()
    quality["duplicate_decks_removed"] = int(decks_before_dedup - len(raw_decks))

    # 2. Enriquecer cartas con Scryfall
    exact_idx, front_idx, slash_idx, total_oracle = load_scryfall_index(oracle_path)
    quality["scryfall_oracle_catalog_size"] = total_oracle

    unique_raw_names = raw_cards["card_name_raw"].dropna().unique()
    name_map = {}
    match_stats = {"exact": 0, "split_slash": 0, "front_face": 0, "front_face_split": 0, "front_exact": 0, "unmatched": 0}
    unmatched_examples = []

    for rname in unique_raw_names:
        rec, mtype = lookup_card(rname, exact_idx, front_idx, slash_idx)
        match_stats[mtype] += 1
        if rec is not None:
            name_map[rname] = rec
        else:
            unmatched_examples.append(rname)

    quality["card_name_matching"] = match_stats
    quality["unmatched_card_examples"] = unmatched_examples[:15]

    # 2b. Auditoría y corrección de precios faltantes por reimpresiones digitales (MTGO / Vintage Masters)
    # En oracle_cards, varias cartas de la Reserved List (Dual Lands, Mox Diamond, Lion's Eye Diamond, etc.)
    # apuntan a una impresión digital sin precio físico en USD. Consultamos la impresión física más económica
    # vigente en Scryfall (game:paper usd>0) y la guardamos en caché local.
    patch_cache_path = os.path.join(RAW_DIR, "paper_price_patch.json")
    if os.path.exists(patch_cache_path):
        with open(patch_cache_path, "r", encoding="utf-8") as f:
            paper_patch = json.load(f)
    else:
        paper_patch = {}

    missing_oracle_names = sorted({
        rec["scryfall_name"]
        for rec in name_map.values()
        if rec["price_usd"] is None
    })
    quality["digital_only_cards_detected_in_oracle"] = len(missing_oracle_names)

    headers_sf = {"User-Agent": "MTGCommanderBIAnalytics/1.0 (Academic Research)", "Accept": "application/json"}
    fetched_now = 0
    for cname in missing_oracle_names:
        if cname in paper_patch:
            continue
        q = f'!"{cname}" game:paper usd>0'
        try:
            r = requests.get(
                "https://api.scryfall.com/cards/search",
                params={"q": q, "unique": "prints", "order": "usd", "dir": "asc"},
                headers=headers_sf,
                timeout=15,
            )
            if r.status_code == 200:
                data = r.json().get("data", [])
                if data:
                    pr = data[0].get("prices") or {}
                    p_usd = float(pr["usd"]) if pr.get("usd") else None
                    p_eur = float(pr["eur"]) if pr.get("eur") else (round(p_usd / 1.08, 2) if p_usd else None)
                    paper_patch[cname] = {"usd": p_usd, "eur": p_eur, "set": data[0].get("set")}
                else:
                    paper_patch[cname] = {"usd": None, "eur": None, "set": None}
            else:
                paper_patch[cname] = {"usd": None, "eur": None, "set": None}
            fetched_now += 1
            time.sleep(0.11)  # Respetar límite de 10 req/s de Scryfall
        except Exception:
            paper_patch[cname] = {"usd": None, "eur": None, "set": None}

    if fetched_now > 0:
        with open(patch_cache_path, "w", encoding="utf-8") as f:
            json.dump(paper_patch, f, indent=2, ensure_ascii=False)
        print(f"[Scryfall Patch] Precios físicos recuperados para {fetched_now} cartas (caché actualizada).")

    # Aplicar parche de precios físicos a name_map
    patched_unique = 0
    for rname, rec in name_map.items():
        if rec["price_usd"] is None:
            p = paper_patch.get(rec["scryfall_name"])
            if p and p.get("usd") is not None:
                rec["price_usd"] = p["usd"]
                rec["price_eur"] = p["eur"] if p.get("eur") is not None else round(p["usd"] / 1.08, 2)
                rec["price_source"] = "paper_print_patch"
                patched_unique += 1
    quality["digital_only_cards_patched_with_paper_usd"] = patched_unique

    # Mapear atributos a raw_cards
    enriched_rows = []
    missing_price_count = 0
    fallback_price_count = 0
    paper_patch_rows = 0

    for row in raw_cards.itertuples(index=False):
        rec = name_map.get(row.card_name_raw)
        if rec is None:
            continue
        p_usd = rec["price_usd"]
        p_eur = rec["price_eur"]
        if rec["price_source"] == "paper_print_patch":
            paper_patch_rows += 1
        elif rec["price_source"] in ("usd_foil", "usd_etched", "eur_conv"):
            fallback_price_count += 1
        if p_usd is None:
            missing_price_count += 1
            p_usd = 0.0
            p_eur = 0.0

        enriched_rows.append({
            "deck_id": row.deck_id,
            "card_name": rec["scryfall_name"],
            "quantity": int(row.quantity),
            "section": row.section,
            "price_usd": round(float(p_usd), 2),
            "price_eur": round(float(p_eur), 2),
            "line_total_usd": round(float(p_usd) * int(row.quantity), 2),
            "price_source": rec["price_source"],
            "cmc": rec["cmc"],
            "color_identity": rec["color_identity"],
            "primary_type": rec["primary_type"],
            "rarity": rec["rarity"],
            "reserved": rec["reserved"],
            "set_code": rec["set_code"],
            "released_at": rec["released_at"],
            "edhrec_rank": rec["edhrec_rank"],
        })

    df_dc = pd.DataFrame(enriched_rows)
    quality["paper_patch_rows_recovered"] = int(paper_patch_rows)
    quality["fallback_price_rows_imputed"] = int(fallback_price_count)
    quality["missing_price_rows_zeroed"] = int(missing_price_count)

    # 3. Validar completitud de mazos (Commander = 100 cartas; tolerancia 94..102 por parseo)
    deck_card_counts = df_dc.groupby("deck_id")["quantity"].sum()
    valid_deck_ids = deck_card_counts[(deck_card_counts >= 94) & (deck_card_counts <= 102)].index
    incomplete_decks = int(len(raw_decks) - raw_decks["deck_id"].isin(valid_deck_ids).sum())
    quality["incomplete_or_invalid_decks_removed"] = incomplete_decks

    df_decks = raw_decks[raw_decks["deck_id"].isin(valid_deck_ids)].copy()
    df_dc = df_dc[df_dc["deck_id"].isin(valid_deck_ids)].copy()

    # 4. Limpieza y estandarización de metadatos de torneos y posiciones
    df_decks["event_date"] = df_decks["event_date_raw"].apply(parse_date)
    df_decks["event_month"] = df_decks["event_date"].dt.strftime("%Y-%m")
    df_decks["is_online"] = df_decks["event_location"].str.contains("Online|Discord|Webcam|MTGO", case=False, na=False).astype(int)

    # Imputar num_players faltante con la mediana de torneos si hubiera
    missing_players = int(df_decks["num_players"].isna().sum())
    quality["missing_num_players_imputed"] = missing_players
    if missing_players > 0:
        med_p = int(df_decks["num_players"].median())
        df_decks["num_players"] = df_decks["num_players"].fillna(med_p)
    df_decks["num_players"] = df_decks["num_players"].astype(int)
    df_decks["tournament_size_tier"] = df_decks["num_players"].apply(classify_tournament_size)

    rank_parsed = df_decks["rank_raw"].apply(parse_rank)
    df_decks["rank_num"] = [x[0] for x in rank_parsed]
    df_decks["placement_tier"] = [x[1] for x in rank_parsed]
    df_decks["is_winner"] = [x[2] for x in rank_parsed]
    df_decks["is_top4"] = [x[3] for x in rank_parsed]
    # Derivar el nombre canónico del Comandante desde la zona de comandante (section == 'commander_zone')
    cmd_map = (
        df_dc[df_dc["section"] == "commander_zone"]
        .groupby("deck_id")["card_name"]
        .apply(lambda s: " + ".join(sorted(s.unique())))
    )
    df_decks["commander"] = df_decks["deck_id"].map(cmd_map).fillna("Unknown Commander")

    # 5. Ingeniería de variables a nivel mazo desde df_dc
    def agg_deck(g):
        total_cards = int(g["quantity"].sum())
        total_usd = float(g["line_total_usd"].sum())
        total_eur = float((g["price_eur"] * g["quantity"]).sum())

        rl = g[g["reserved"]]
        rl_count = int(rl["quantity"].sum())
        rl_usd = float(rl["line_total_usd"].sum())
        rl_pct = (rl_usd / total_usd * 100.0) if total_usd > 0 else 0.0

        lands = g[g["primary_type"] == "Land"]
        nonlands = g[g["primary_type"] != "Land"]
        artifacts = g[g["primary_type"] == "Artifact"]
        creatures = g[g["primary_type"] == "Creature"]
        inst_sorc = g[g["primary_type"].isin(["Instant", "Sorcery"])]

        avg_cmc = float(np.average(nonlands["cmc"], weights=nonlands["quantity"])) if len(nonlands) > 0 else 0.0

        # Identidad de color real del mazo = unión de identidades de color de todas sus cartas
        colors_present = set("".join(g["color_identity"].dropna().tolist()))
        ci = "".join([c for c in WUBRG_ORDER if c in colors_present])
        if ci == "":
            ci = "C"
            n_col = 0
        else:
            n_col = len(ci)

        # Concentración en las 10 cartas más caras del mazo
        top10_usd = float(g.nlargest(10, "price_usd")["line_total_usd"].sum())
        top10_pct = (top10_usd / total_usd * 100.0) if total_usd > 0 else 0.0

        return pd.Series({
            "total_cards": total_cards,
            "color_identity": ci,
            "num_colors": n_col,
            "color_group": color_group(n_col),
            "total_price_usd": round(total_usd, 2),
            "total_price_eur": round(total_eur, 2),
            "reserved_list_count": rl_count,
            "reserved_list_price_usd": round(rl_usd, 2),
            "reserved_list_pct": round(rl_pct, 2),
            "non_rl_price_usd": round(total_usd - rl_usd, 2),
            "lands_count": int(lands["quantity"].sum()),
            "lands_price_usd": round(float(lands["line_total_usd"].sum()), 2),
            "artifacts_count": int(artifacts["quantity"].sum()),
            "artifacts_price_usd": round(float(artifacts["line_total_usd"].sum()), 2),
            "creatures_count": int(creatures["quantity"].sum()),
            "instants_sorceries_count": int(inst_sorc["quantity"].sum()),
            "spells_price_usd": round(float(nonlands["line_total_usd"].sum()), 2),
            "avg_cmc": round(avg_cmc, 3),
            "median_card_price_usd": round(float(g["price_usd"].median()), 2),
            "max_card_price_usd": round(float(g["price_usd"].max()), 2),
            "cards_over_50usd": int((g["price_usd"] >= 50).sum()),
            "cards_over_100usd": int((g["price_usd"] >= 100).sum()),
            "top10_cards_price_usd": round(top10_usd, 2),
            "top10_cards_price_share": round(top10_pct, 2),
        })

    deck_metrics = df_dc.groupby("deck_id").apply(agg_deck, include_groups=False).reset_index()
    df_decks = df_decks.merge(deck_metrics, on="deck_id", how="inner")

    # Posición normalizada (percentil dentro de los mazos reportados del torneo: 0 = 1st, 1 = último reportado)
    df_decks["norm_rank"] = df_decks["rank_num"] / df_decks["num_players"].clip(lower=4)

    # Ordenar por fecha descendente y rank
    df_decks = df_decks.sort_values(["event_date", "event_id", "rank_num"], ascending=[False, False, True]).reset_index(drop=True)

    # 6. Catálogo analítico de cartas únicas jugadas (cards_catalog.csv)
    deck_outcomes = df_decks[["deck_id", "is_winner", "is_top4", "event_id"]]
    dc_with_out = df_dc.merge(deck_outcomes, on="deck_id", how="inner")
    total_clean_decks = len(df_decks)

    cards_cat = dc_with_out.groupby("card_name").agg(
        decks_included=("deck_id", "nunique"),
        tournaments_seen=("event_id", "nunique"),
        top4_decks=("is_top4", "sum"),
        winner_decks=("is_winner", "sum"),
        price_usd=("price_usd", "first"),
        price_eur=("price_eur", "first"),
        cmc=("cmc", "first"),
        color_identity=("color_identity", "first"),
        primary_type=("primary_type", "first"),
        rarity=("rarity", "first"),
        reserved=("reserved", "first"),
        set_code=("set_code", "first"),
        released_at=("released_at", "first"),
        total_market_value_in_sample=("line_total_usd", "sum"),
    ).reset_index()

    cards_cat["inclusion_rate_pct"] = (cards_cat["decks_included"] / total_clean_decks * 100.0).round(2)
    cards_cat["top4_rate_pct"] = (cards_cat["top4_decks"] / cards_cat["decks_included"] * 100.0).round(2)
    cards_cat["total_market_value_in_sample"] = cards_cat["total_market_value_in_sample"].round(2)
    cards_cat = cards_cat.sort_values("total_market_value_in_sample", ascending=False).reset_index(drop=True)

    # 7. Guardar datasets limpios
    decks_out = os.path.join(CLEAN_DIR, "tournaments_decks.csv")
    dc_out = os.path.join(CLEAN_DIR, "deck_cards.csv")
    cat_out = os.path.join(CLEAN_DIR, "cards_catalog.csv")

    df_decks.to_csv(decks_out, index=False, encoding="utf-8-sig")
    df_dc.to_csv(dc_out, index=False, encoding="utf-8-sig")
    cards_cat.to_csv(cat_out, index=False, encoding="utf-8-sig")

    # 8. Resumen EDA y Calidad
    quality.update({
        "clean_tournaments": int(df_decks["event_id"].nunique()),
        "clean_decks": int(len(df_decks)),
        "clean_deck_card_rows": int(len(df_dc)),
        "clean_unique_cards": int(len(cards_cat)),
        "unique_commanders": int(df_decks["commander"].nunique()),
        "date_min": str(df_decks["event_date"].min().date()),
        "date_max": str(df_decks["event_date"].max().date()),
        "months_covered": sorted(df_decks["event_month"].dropna().unique().tolist()),
        "avg_deck_price_usd": round(float(df_decks["total_price_usd"].mean()), 2),
        "median_deck_price_usd": round(float(df_decks["total_price_usd"].median()), 2),
        "min_deck_price_usd": round(float(df_decks["total_price_usd"].min()), 2),
        "max_deck_price_usd": round(float(df_decks["total_price_usd"].max()), 2),
        "avg_reserved_list_pct": round(float(df_decks["reserved_list_pct"].mean()), 2),
        "avg_top10_cards_share_pct": round(float(df_decks["top10_cards_price_share"].mean()), 2),
        "avg_cmc": round(float(df_decks["avg_cmc"].mean()), 3),
        "total_sample_value_usd": round(float(df_decks["total_price_usd"].sum()), 2),
    })

    report_path = os.path.join(CLEAN_DIR, "eda_quality_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(quality, f, indent=2, ensure_ascii=False)

    print("\n=== RESUMEN SPRINT 1 (CALIDAD Y EDA) ===")
    print(json.dumps(quality, indent=2, ensure_ascii=False))
    print(f"\n[OK] Datasets limpios guardados en {CLEAN_DIR}")


if __name__ == "__main__":
    main()
