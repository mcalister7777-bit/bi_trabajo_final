# ARCHITECTURE.md — Analítica de Mercado, Precios y Metajuego en Magic: The Gathering (Commander / cEDH)

## 1. Resumen ejecutivo

- **Propósito del sistema:** Pipeline de Business Intelligence (BI) y analítica de datos orientado a diagnosticar barreras económicas, concentración de valor (*Reserved List* vs. cartas reimprimibles) y dinámica competitiva del formato **Commander Competitivo (cEDH)** de *Magic: The Gathering*, apoyando decisiones comerciales, de *pricing* y gestión de inventario para Wizards of the Coast (Hasbro) y tiendas WPN.
- **Alcance:** Procesa 60 torneos públicos de 2026 (549 mazos válidos y 53,879 registros carta-mazo) para evaluar cuatro hipótesis estadísticas (H1–H4) y producir tablas analíticas limpias, figuras estáticas (300 DPI), un dashboard HTML interactivo, un informe ejecutivo en PDF y una presentación en PowerPoint.
- **Estilo arquitectónico:** **Pipeline batch secuencial por etapas (ETL + Analítica + Generación de entregables)** orquestado mediante CLI (`run_pipeline.py` / `run_pipeline.bat`), con persistencia desacoplada basada en archivos planos (`data/raw/` -> `data/clean/` -> `figures/`, `dashboard/`, `entregables/`).
- **Entorno técnico:** Python `>= 3.10` (según `README.md`) gestionado con entorno virtual estándar (`.venv`) y `pip` (`requirements.txt`). No utiliza contenedores Docker (`[POR CONFIRMAR]` si existe despliegue en contenedor fuera del repositorio).

---

## 2. Estructura de carpetas y módulos

```text
BI_Trabajo_final/
├── README.md                                     # Documentación funcional, métricas y guía de uso
├── requirements.txt                              # Dependencias Python del pipeline
├── run_pipeline.py                               # Orquestador CLI multiplataforma (pasos 1–6)
├── run_pipeline.bat                              # Wrapper Windows (.venv + invocación a run_pipeline.py)
├── scripts/                                      # Módulos ejecutables por etapa del pipeline
│   ├── 01_extract_data.py                        # Sprint 1: Scraping MTGTop8 + Scryfall Bulk API
│   ├── 02_clean_and_eda.py                       # Sprint 1: Normalización, parche precios paper y EDA
│   ├── 03_statistical_analysis.py                # Sprint 2: Pruebas de hipótesis H1–H4 (JSON)
│   ├── 04_build_dashboard.py                     # Sprint 3: Figuras 300 DPI + dashboard/index.html
│   ├── 05_generate_pdf_report.py                 # Sprint 4: Informe PDF ejecutivo con marcadores
│   └── 06_generate_pptx.py                       # Sprint 4: Presentación PPTX (11 diapositivas 16:9)
├── data/
│   ├── raw/                                      # Capa de aterrizaje (datos crudos y cachés API)
│   └── clean/                                    # Capa analítica limpia y resultados estadísticos
├── figures/                                      # Gráficos PNG (300 DPI) y diagrama pipeline_flowchart.svg
├── dashboard/
│   └── index.html                                # Dashboard ejecutivo interactivo autocontenido (Plotly)
└── entregables/
    ├── Informe_Visual_MTG_Commander.pdf          # Informe visual final en PDF
    └── Presentacion_MTG_Commander.pptx           # Presentación ejecutiva en PowerPoint
```

### Responsabilidad de los módulos Python

- **`run_pipeline.py`:** Orquestador central. Define el registro declarativo `PIPELINE_STEPS`, valida dependencias (`check_dependencies`) y archivos base (`check_raw_files`), resuelve selección de pasos (`resolve_selected_steps`) y ejecuta cada script en un subproceso con codificación UTF-8 (`run_step`).
- **`scripts/01_extract_data.py`:** Descarga el catálogo maestro `oracle_cards.jsonl.gz` desde Scryfall Bulk API (`download_scryfall_oracle_cards`) y extrae torneos/mazos/cartas de cEDH desde MTGTop8 (`fetch_event_ids`, `parse_event`, `fetch_deck_cards`).
- **`scripts/02_clean_and_eda.py`:** Normaliza nombres de cartas, incluidas cartas de doble cara `//` y *split cards* (`normalize_name`), carga el índice de Scryfall (`load_scryfall_index`, `lookup_card`), corrige precios digitales MTGO mediante consultas a impresiones físicas (`paper_price_patch.json`), clasifica torneos y colores (`classify_tournament_size`, `color_group`) y genera los CSV analíticos y `eda_quality_report.json`.
- **`scripts/03_statistical_analysis.py`:** Calcula métricas de desigualdad y proporción (`gini_coefficient`, `wilson_ci`) y ejecuta las pruebas inferenciales (Mann-Whitney U, Kruskal-Wallis, Spearman, $\chi^2$, Lorenz/Gini y HHI) para H1–H4, persistiendo `statistical_results.json`.
- **`scripts/04_build_dashboard.py`:** Genera las 7 figuras estáticas en `figures/` (`generate_static_figures`) y compila el dashboard interactivo `dashboard/index.html` (`build_interactive_dashboard`) incrustando datos y lógica de filtrado en el cliente.
- **`scripts/05_generate_pdf_report.py`:** Construye `entregables/Informe_Visual_MTG_Commander.pdf` con `reportlab` (`build_pdf`, `add_page_number`), integrando las figuras generadas, tablas resumen y marcadores de navegación.
- **`scripts/06_generate_pptx.py`:** Construye `entregables/Presentacion_MTG_Commander.pptx` con `python-pptx` (`build_pptx`, `add_header`, `add_footer`, `add_notes`, `add_kpi_box`), incluyendo notas del orador cronometradas.

---

## 3. Flujo de datos y ejecución

La ejecución inicia siempre por CLI (directamente con `python run_pipeline.py` o mediante `run_pipeline.bat` en Windows), sin servidor web ni cola de mensajes.

1. **Entrada y validación (`run_pipeline.py`):**
   - Parsea argumentos (`--check`, `--skip-extract`, `--steps`, `--from-step`, `--open-dashboard`).
   - Verifica la presencia de los 11 paquetes declarados en `REQUIRED_MODULES`. Si se omite el paso 1, verifica la existencia de `oracle_cards.jsonl.gz`, `raw_tournaments_decks.csv` y `raw_deck_cards.csv` en `data/raw/`.
2. **Paso 1 — Extracción (`01_extract_data.py`):**
   - Consulta Scryfall Bulk API y MTGTop8 (usando `ThreadPoolExecutor` en la extracción).
   - **Persiste en `data/raw/`:** `oracle_cards.jsonl.gz`, `raw_tournaments_decks.csv`, `raw_deck_cards.csv`.
3. **Paso 2 — Limpieza y EDA (`02_clean_and_eda.py`):**
   - Lee los archivos crudos de `data/raw/` y consulta `/cards/search` en Scryfall para resolver precios físicos (`game:paper`) cacheados en `data/raw/paper_price_patch.json`.
   - **Persiste en `data/clean/`:** `tournaments_decks.csv`, `deck_cards.csv`, `cards_catalog.csv`, `eda_quality_report.json`.
4. **Paso 3 — Análisis estadístico (`03_statistical_analysis.py`):**
   - Lee las tablas limpias de `data/clean/`.
   - **Persiste en `data/clean/`:** `statistical_results.json`.
5. **Paso 4 — Visualización y Dashboard (`04_build_dashboard.py`):**
   - Lee `data/clean/*.csv` y `statistical_results.json`.
   - **Persiste:** 7 archivos `fig*.png` en `figures/` y `dashboard/index.html`.
6. **Pasos 5 y 6 — Entregables (`05_generate_pdf_report.py`, `06_generate_pptx.py`):**
   - Consumen resultados de `data/clean/` y gráficos de `figures/`.
   - **Persisten en `entregables/`:** `Informe_Visual_MTG_Commander.pdf` y `Presentacion_MTG_Commander.pptx`.
7. **Salida opcional:** Si se indica `--open-dashboard`, `run_pipeline.py` abre `dashboard/index.html` en el navegador predeterminado mediante `webbrowser`.

---

## 4. Componentes y contratos clave

### Schemas de datos principales (`data/clean/`)

- **`tournaments_decks.csv` (44 columnas, granularidad mazo-torneo):**
  - Identificación y torneo: `event_id`, `event_name`, `event_location`, `event_date_raw`, `num_players`, `event_stars`, `deck_id`, `rank_raw`, `commander_raw`, `player_name`, `event_date`, `event_month`, `is_online`, `tournament_size_tier`.
  - Rendimiento y comandante: `rank_num`, `placement_tier`, `is_winner`, `is_top4`, `commander`, `total_cards`, `color_identity`, `num_colors`, `color_group`, `norm_rank`.
  - Métricas económicas y de composición: `total_price_usd`, `total_price_eur`, `reserved_list_count`, `reserved_list_price_usd`, `reserved_list_pct`, `non_rl_price_usd`, `lands_count`, `lands_price_usd`, `artifacts_count`, `artifacts_price_usd`, `creatures_count`, `instants_sorceries_count`, `spells_price_usd`, `avg_cmc`, `median_card_price_usd`, `max_card_price_usd`, `cards_over_50usd`, `cards_over_100usd`, `top10_cards_price_usd`, `top10_cards_price_share`.
- **`deck_cards.csv` (16 columnas, granularidad carta-mazo):**
  - `deck_id`, `card_name`, `quantity`, `section`, `price_usd`, `price_eur`, `line_total_usd`, `price_source`, `cmc`, `color_identity`, `primary_type`, `rarity`, `reserved`, `set_code`, `released_at`, `edhrec_rank`.
- **`cards_catalog.csv` (17 columnas, catálogo único de cartas jugadas):**
  - `card_name`, `decks_included`, `tournaments_seen`, `top4_decks`, `winner_decks`, `price_usd`, `price_eur`, `cmc`, `color_identity`, `primary_type`, `rarity`, `reserved`, `set_code`, `released_at`, `total_market_value_in_sample`, `inclusion_rate_pct`, `top4_rate_pct`.
- **Contratos JSON:**
  - `eda_quality_report.json`: métricas de auditoría de calidad y completitud del EDA.
  - `statistical_results.json`: resultados formales de las pruebas H1–H4.

### Interfaces, errores y configuración

- **Interfaz CLI (`run_pipeline.py`):** Soporta `--skip-extract`, `--steps [1..6]`, `--from-step [1..6]`, `--open-dashboard` y `--check`. En Windows, `run_pipeline.bat --setup` crea `.venv` e instala `requirements.txt`.
- **Manejo de errores:**
  - Validación previa en `run_pipeline.py`: retorna código `1` si faltan dependencias o archivos requeridos en `data/raw/`.
  - `run_step` valida `returncode != 0` de cada subproceso y lanza `RuntimeError` o `FileNotFoundError`, deteniendo la cadena.
  - Las llamadas HTTP en `01_extract_data.py` usan `resp.raise_for_status()` y captura de excepciones por página en `fetch_event_ids`.
- **Configuración y secretos:**
  - No requiere credenciales, tokens ni archivos `.env` (consume fuentes públicas).
  - Las rutas se resuelven de forma relativa a `BASE_DIR` (`Path(__file__).resolve().parent` / `os.path.dirname`).
  - Los encabezados HTTP (`HEADERS_MTGTOP8`, `HEADERS_SCRYFALL`) y paletas visuales (`PALETTE`, constantes de color) están definidos como constantes en cada script.

---

## 5. Integraciones y persistencia

- **Persistencia:** Basada exclusivamente en sistema de archivos local. No utiliza bases de datos relacionales, NoSQL, colas de tareas ni herramientas de migración de esquemas.
- **Integraciones externas:**
  - **MTGTop8 (`https://www.mtgtop8.com`):** Scraping HTML con `requests` + `BeautifulSoup` sobre `/format?f=cEDH&meta=344`, `/event?e=<id>&f=cEDH` y `/mtgo?d=<deck_id>` en `scripts/01_extract_data.py`.
  - **Scryfall Bulk API (`https://api.scryfall.com/bulk-data`):** Descarga del archivo `oracle_cards.jsonl.gz` en `scripts/01_extract_data.py` (reutilizado si ya existe y supera 10 MB).
  - **Scryfall Search API (`https://api.scryfall.com/cards/search`):** Consultada en `scripts/02_clean_and_eda.py` para obtener precios físicos (`game:paper`) y cachearlos en `data/raw/paper_price_patch.json`.
  - **Plotly CDN (`https://cdn.plot.ly/plotly-2.35.2.min.js`):** Referenciada en `dashboard/index.html` generado por `scripts/04_build_dashboard.py`; requiere conectividad a internet en el navegador del usuario para renderizar los gráficos interactivos.

---

## 6. Pruebas, calidad y despliegue

- **Verificación de entorno:**
  ```bash
  python run_pipeline.py --check
  ```
  Valida intérprete activo, presencia de los 11 paquetes en `requirements.txt`, disponibilidad de `data/raw/` y existencia de los 6 scripts.
- **Pruebas automatizadas y análisis estático:**
  - No existen suites de pruebas (`pytest`), linters (`ruff`) ni type-checkers (`mypy`) configurados en el repositorio (`[POR CONFIRMAR]` si se ejecutan externamente o en CI).
- **Puntos críticos de escalabilidad, operación y seguridad:**
  - **Dependencia de estructura HTML externa:** `01_extract_data.py` depende de selectores y patrones regex sobre MTGTop8; cambios en su markup romperán el scraping.
  - **Rate limits y resiliencia de red:** El scraping y las consultas a Scryfall dependen de conectividad externa; usar `--skip-extract` permite reproducir los pasos 2–6 sin re-descargar datos crudos.
  - **Procesamiento en memoria:** `pandas` carga en memoria la totalidad de `deck_cards.csv` (53,879 filas) y `oracle_cards.jsonl.gz` (~25.5 MB comprimido), adecuado para el volumen actual pero no diseñado para escalado horizontal.
  - **Seguridad:** No gestiona secretos ni expone servicios de red. El HTML generado (`dashboard/index.html`) carga JavaScript desde un CDN externo sin hash SRI visible (`[POR CONFIRMAR]` política de uso offline).

---

## 7. Diagrama de arquitectura

```mermaid
flowchart TD
    CLI["CLI: run_pipeline.bat / run_pipeline.py"] --> CHECK{"--check / Validación"}
    CLI --> S1["01_extract_data.py"]

    MTG["MTGTop8 (HTML)"] --> S1
    SF_BULK["Scryfall Bulk API"] --> S1

    S1 --> RAW["data/raw/<br/>oracle_cards.jsonl.gz<br/>raw_tournaments_decks.csv<br/>raw_deck_cards.csv"]
    RAW --> S2["02_clean_and_eda.py"]
    SF_SEARCH["Scryfall /cards/search"] --> S2
    S2 --> PATCH["data/raw/paper_price_patch.json"]

    S2 --> CLEAN["data/clean/<br/>tournaments_decks.csv<br/>deck_cards.csv<br/>cards_catalog.csv<br/>eda_quality_report.json"]

    CLEAN --> S3["03_statistical_analysis.py"]
    S3 --> STATS["data/clean/statistical_results.json"]

    CLEAN --> S4["04_build_dashboard.py"]
    STATS --> S4
    S4 --> FIGS["figures/fig1..fig7.png"]
    S4 --> DASH["dashboard/index.html<br/>(Plotly CDN 2.35.2)"]

    CLEAN --> S5["05_generate_pdf_report.py"]
    STATS --> S5
    FIGS --> S5
    S5 --> PDF["entregables/Informe_Visual_MTG_Commander.pdf"]

    CLEAN --> S6["06_generate_pptx.py"]
    STATS --> S6
    FIGS --> S6
    S6 --> PPTX["entregables/Presentacion_MTG_Commander.pptx"]
```
