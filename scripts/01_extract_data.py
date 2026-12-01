"""
Sprint 1 - Paso 1: Extracción de datos reales de Magic: The Gathering (Formato Commander / cEDH)
Fuentes públicas:
  1. MTGTop8 (https://www.mtgtop8.com/format?f=cEDH): Torneos, partidas/posiciones, jugadores, comandantes y listas de 100 cartas.
  2. Scryfall API (https://api.scryfall.com/bulk-data - oracle_cards): Precios de mercado (USD/EUR), CMC, identidad de color,
     rareza, tipo de carta, fecha de lanzamiento, Reserved List y EDHREC rank.
"""

import os
import re
import time
import gzip
import json
import requests
import pandas as pd
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

HEADERS_MTGTOP8 = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}
HEADERS_SCRYFALL = {
    "User-Agent": "MTGCommanderBIAnalytics/1.0 (Academic Research)",
    "Accept": "application/json",
}


def download_scryfall_oracle_cards():
    """Descarga el catálogo bulk oracle_cards de Scryfall (con precios reales USD/EUR)."""
    out_path = os.path.join(RAW_DIR, "oracle_cards.jsonl.gz")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 10_000_000:
        print(f"[Scryfall] Archivo existente reutilizado: {out_path}")
        return out_path

    print("[Scryfall] Consultando catálogo bulk-data...")
    resp = requests.get("https://api.scryfall.com/bulk-data", headers=HEADERS_SCRYFALL, timeout=30)
    resp.raise_for_status()
    download_uri = None
    for item in resp.json().get("data", []):
        if item.get("type") == "oracle_cards":
            download_uri = item.get("jsonl_download_uri") or item.get("download_uri")
            break
    if not download_uri:
        raise RuntimeError("No se encontró oracle_cards en Scryfall bulk-data")

    print(f"[Scryfall] Descargando {download_uri} ...")
    with requests.get(download_uri, headers=HEADERS_SCRYFALL, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(out_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
    print(f"[Scryfall] Descarga completada: {os.path.getsize(out_path)/1e6:.2f} MB")
    return out_path


def fetch_event_ids(target_events=60):
    """Obtiene IDs de torneos de cEDH de todo el año 2026 (meta=344) muestreando páginas espaciadas
    para garantizar cobertura longitudinal (enero a noviembre 2026) además de corte transversal."""
    event_ids = []
    seen = set()

    # meta=344 corresponde a "All 2026 Decks" en MTGTop8 cEDH
    meta_id = "344"
    # Muestreamos páginas espaciadas para cubrir todos los meses del año 2026
    sample_pages = [1, 5, 10, 16, 22, 28, 35, 42, 50, 58]
    per_page_cap = 7

    for page in sample_pages:
        url = f"https://www.mtgtop8.com/format?f=cEDH&meta={meta_id}&cp={page}"
        try:
            r = requests.get(url, headers=HEADERS_MTGTOP8, timeout=20)
            r.raise_for_status()
        except Exception as e:
            print(f"[MTGTop8] Error en página {page}: {e}")
            continue

        matches = re.findall(r"event\?e=(\d+)&f=cEDH", r.text)
        added = 0
        for eid in matches:
            if eid not in seen:
                seen.add(eid)
                event_ids.append(eid)
                added += 1
                if added >= per_page_cap:
                    break
        print(f"[MTGTop8] meta={meta_id} Página {page}: +{added} torneos nuevos (total: {len(event_ids)})")
        if len(event_ids) >= target_events:
            break
        time.sleep(0.25)

    return event_ids[:target_events]


def parse_event(event_id):
    """Extrae metadatos de un torneo y todas sus entradas de mazos (posición, jugador, comandante, deck_id)."""
    url = f"https://www.mtgtop8.com/event?e={event_id}&f=cEDH"
    r = requests.get(url, headers=HEADERS_MTGTOP8, timeout=20)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    # Título y ubicación
    title_el = soup.find("div", class_="event_title")
    full_title = title_el.get_text(" ", strip=True) if title_el else f"Event {event_id}"
    if " @ " in full_title:
        event_name, event_location = full_title.split(" @ ", 1)
    else:
        event_name, event_location = full_title, "Unknown"

    # Número de jugadores y fecha (ej: "71 players - 21/11/26")
    meta_match = re.search(r"(\d+)\s*players\s*-\s*(\d{2}/\d{2}/\d{2})", r.text)
    if meta_match:
        num_players = int(meta_match.group(1))
        event_date = meta_match.group(2)
    else:
        num_players = None
        date_only = re.search(r"(\d{2}/\d{2}/\d{2})", r.text)
        event_date = date_only.group(1) if date_only else None

    # Nivel de estrellas del evento (si existe en HTML: bigstar / star)
    star_imgs = len(re.findall(r"graph/star\.png", r.text))
    bigstar_imgs = len(re.findall(r"graph/bigstar\.png", r.text))

    decks = []
    seen_dids = set()
    for row in soup.find_all("div", class_=["chosen_tr", "hover_tr"]):
        link = row.find("a", href=re.compile(r"\?e=" + re.escape(str(event_id)) + r"&d=(\d+)"))
        if not link:
            continue
        m_did = re.search(r"&d=(\d+)", link["href"])
        if not m_did:
            continue
        deck_id = m_did.group(1)
        if deck_id in seen_dids:
            continue
        seen_dids.add(deck_id)

        # Extraer textos de los bloques internos
        texts = [t.strip() for t in row.stripped_strings if t.strip()]
        # Usualmente: [rank, commander_name, player_name]
        rank = texts[0] if len(texts) >= 1 else ""
        commander = link.get_text(" ", strip=True)
        # El jugador suele ser el enlace class="player" o el último texto
        player_a = row.find("a", class_="player")
        player_name = player_a.get_text(" ", strip=True) if player_a else (texts[-1] if len(texts) >= 3 else "Unknown")

        decks.append({
            "event_id": int(event_id),
            "event_name": event_name.strip(),
            "event_location": event_location.strip(),
            "event_date_raw": event_date,
            "num_players": num_players,
            "event_stars": bigstar_imgs * 4 + star_imgs,
            "deck_id": int(deck_id),
            "rank_raw": rank,
            "commander_raw": commander,
            "player_name": player_name,
        })

    return decks


def fetch_deck_cards(deck_id):
    """Descarga la lista de cartas de un mazo desde el endpoint de exportación MTGO de MTGTop8."""
    url = f"https://www.mtgtop8.com/mtgo?d={deck_id}"
    r = requests.get(url, headers=HEADERS_MTGTOP8, timeout=20)
    r.raise_for_status()
    cards = []
    is_sideboard = False
    for line in r.text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.lower().startswith("sideboard"):
            is_sideboard = True
            continue
        m = re.match(r"^(\d+)\s+(.+)$", line)
        if m:
            qty = int(m.group(1))
            card_name = m.group(2).strip()
            cards.append({
                "deck_id": int(deck_id),
                "card_name_raw": card_name,
                "quantity": qty,
                "section": "commander_zone" if is_sideboard else "mainboard",
            })
    return cards


def main():
    t0 = time.time()
    print("=== SPRINT 1: EXTRACCIÓN DE DATOS REALES MTG COMMANDER (cEDH) ===")

    # 1. Scryfall bulk prices
    download_scryfall_oracle_cards()

    # 2. Listar torneos cEDH a lo largo de 2026 (cobertura longitudinal)
    event_ids = fetch_event_ids(target_events=60)
    print(f"[MTGTop8] Extrayendo metadatos y resultados de {len(event_ids)} torneos...")

    all_decks = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futures = {ex.submit(parse_event, eid): eid for eid in event_ids}
        for fut in as_completed(futures):
            eid = futures[fut]
            try:
                decks = fut.result()
                all_decks.extend(decks)
            except Exception as e:
                print(f"  [WARN] Error en torneo {eid}: {e}")

    df_decks = pd.DataFrame(all_decks).drop_duplicates(subset=["deck_id"]).reset_index(drop=True)
    print(f"[MTGTop8] Torneos procesados: {df_decks['event_id'].nunique()} | Mazos únicos: {len(df_decks)}")

    # 3. Descargar listas de 100 cartas para cada mazo
    print(f"[MTGTop8] Descargando listas de cartas para {len(df_decks)} mazos...")
    all_cards = []
    deck_ids = df_decks["deck_id"].tolist()
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = {ex.submit(fetch_deck_cards, did): did for did in deck_ids}
        done = 0
        for fut in as_completed(futures):
            did = futures[fut]
            done += 1
            try:
                cards = fut.result()
                all_cards.extend(cards)
            except Exception as e:
                print(f"  [WARN] Error en deck {did}: {e}")
            if done % 100 == 0 or done == len(deck_ids):
                print(f"  Progreso mazos: {done}/{len(deck_ids)} ({len(all_cards):,} registros de cartas)")

    df_cards = pd.DataFrame(all_cards)

    # Guardar archivos crudos
    raw_decks_path = os.path.join(RAW_DIR, "raw_tournaments_decks.csv")
    raw_cards_path = os.path.join(RAW_DIR, "raw_deck_cards.csv")
    df_decks.to_csv(raw_decks_path, index=False, encoding="utf-8-sig")
    df_cards.to_csv(raw_cards_path, index=False, encoding="utf-8-sig")

    print(f"\n[OK] Extracción finalizada en {time.time()-t0:.1f}s")
    print(f"  -> {raw_decks_path} ({len(df_decks):,} mazos)")
    print(f"  -> {raw_cards_path} ({len(df_cards):,} filas carta-mazo)")


if __name__ == "__main__":
    main()
