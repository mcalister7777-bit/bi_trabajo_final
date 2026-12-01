# Analítica de Mercado, Precios y Metajuego en Magic: The Gathering (Commander / cEDH)

> **Trabajo Final — Analítica y Visualización de Datos (Maestría en Data Science)**  
> Diagnóstico cuantitativo de barreras económicas, concentración de valor (*Reserved List* vs. cartas reimprimibles) y dinámica competitiva del formato **Commander Competitivo (cEDH)** orientado a la toma de decisiones en **Wizards of the Coast (Hasbro)** y tiendas especializadas **WPN**.

---

## Tabla de Contenidos

1. [Resumen Ejecutivo y Cumplimiento de la Actividad](#1-resumen-ejecutivo-y-cumplimiento-de-la-actividad)
2. [Arquitectura y Estructura del Proyecto](#2-arquitectura-y-estructura-del-proyecto)
3. [Flujo del Pipeline Analítico (Sprints 1–4)](#3-flujo-del-pipeline-analítico-sprints-14)
4. [Requisitos e Instalación](#4-requisitos-e-instalación)
5. [Ejecución del Proyecto](#5-ejecución-del-proyecto)
6. [Formato de Entrega y Dashboard Interactivo](#6-formato-de-entrega-y-dashboard-interactivo)

---

## 1. Resumen Ejecutivo y Cumplimiento de la Actividad

El proyecto aborda una problemática real del área **Comercial, Pricing y Gestión de Inventario** de **Wizards of the Coast (Hasbro)** y su red de tiendas **WPN**, integrando torneos públicos de **MTGTop8** (junio a noviembre de 2026) con el catálogo maestro y cotizaciones físicas (`game:paper`) de **Scryfall API**.

### Indicadores Globales de la Base de Datos

| Métrica | Valor Actual | Cumplimiento de Rúbrica |
| :--- | :---: | :--- |
| **Cobertura de Torneos** | **60 torneos** | Junio 2026 – Noviembre 2026 (Local, Mediano y Mayor 64+) |
| **Mazos Competitivos Válidos** | **549 mazos** | Supera 5.5× el mínimo exigido ($\ge 100$ registros) |
| **Registros Carta-Mazo / Variables** | **53,879 filas / 24+ vars** | Supera casi 5× el mínimo exigido ($\ge 5$ variables principales) |
| **Diversidad de Cartas y Líderes** | **3,607 cartas únicas** | **156 comandantes únicos** (100% emparejados con Scryfall) |
| **Costo Mediano por Mazo** | **\$7,172.69 USD** | Media: \$7,128.37 USD \| Valor total en muestra: **\$3.91M USD** |
| **Concentración Económica** | **Gini = 0.9840** | El Top 10% de cartas concentra el **98.92%** del valor económico |
| **Peso de la *Reserved List*** | **73.94% del valor** | Solo 66 cartas únicas (1.83% del catálogo jugado) |
| **Salud del Metajuego** | **HHI = 308.9** | Ecosistema desconcentrado (Top 5 comandantes = 32.24% *meta share*) |

### Síntesis de las 4 Hipótesis Evaluadas

- **H1 — Presupuesto vs. Rendimiento Competitivo (*¿Pay-to-Win?*):** No existe diferencia estadísticamente significativa en el precio de los mazos que alcanzan Top 4 (\$6,962 USD mediana) frente al resto (\$7,219 USD mediana), con **Mann-Whitney $p = 0.3284$** y **Kruskal-Wallis $p = 0.8851$**. Superar el umbral competitivo base no incrementa la probabilidad de clasificar al Top 4.
- **H2 — Concentración de Pareto y Efecto *Reserved List*:** Desigualdad extrema (**Gini = 0.9840**). En promedio, las 10 cartas más caras de un mazo explican el **77.33%** de su presupuesto. Aislar el **26.06%** de valor reimprimible identifica el Top 10 de *staples* accionables para Wizards of the Coast (*Chrome Mox*, *Mox Opal*, *Ancient Tomb*, *Mana Vault*, *Imperial Seal*, *Gemstone Caverns*, *Mox Amber*, *Rhystic Study*).
- **H3 — Identidad de Color, Base de Maná y Curva (CMC):** Escalar de 1–2 colores (\$5,098 USD mediana) a 4–5 colores (\$9,333 USD mediana) encarece el mazo en **+83.1%** (**Kruskal-Wallis $p = 1.14 \times 10^{-28}$**), explicado porque el gasto en tierras duales/fetch casi se triplica (\$1,802 vs. \$5,353 USD; $p = 1.05 \times 10^{-51}$) a cambio de una curva promedio más baja (CMC 2.36 vs. 1.99), manteniendo tasas de Top 4 equivalentes (**$\chi^2, p = 0.8254$**).
- **H4 — Concentración del Metajuego y Evolución 2026:** Metajuego diverso (**HHI = 308.9**), liderado por *Kraum + Tymna* (10.38% share, 43.86% Top 4) y *Kinnan, Bonder Prodigy* (8.01% share, \$5,056 USD mediana), junto con opciones accesibles de alto ROI como *Magda, Brazen Outlaw* (\$1,956 USD mediana).

---

## 2. Arquitectura y Estructura del Proyecto

```text
BI_Trabajo_final/
├── README.md                                     # Documentación general del proyecto
├── requirements.txt                              # Dependencias de Python del proyecto
├── run_pipeline.py                               # Script orquestador multiplataforma (CLI)
├── run_pipeline.bat                              # Lanzador rápido para Windows (.venv + CLI)
├── scripts/
│   ├── 01_extract_data.py                        # Sprint 1: Scraping MTGTop8 + descarga Scryfall Bulk
│   ├── 02_clean_and_eda.py                       # Sprint 1: Limpieza, parche precios paper y EDA
│   ├── 03_statistical_analysis.py                # Sprint 2: Pruebas estadísticas H1–H4 (JSON)
│   ├── 04_build_dashboard.py                     # Sprint 3: Figuras 300 DPI + Dashboard Interactivo HTML
│   ├── 05_generate_pdf_report.py                 # Sprint 4: Informe Visual Ejecutivo PDF (con marcadores)
│   └── 06_generate_pptx.py                       # Sprint 4: Presentación Ejecutiva PPTX (10 minutos)
├── data/
│   ├── raw/                                      # Datos crudos extraídos y caché de precios físicos
│   │   ├── oracle_cards.jsonl.gz                 # Catálogo bulk oracle_cards de Scryfall
│   │   ├── paper_price_patch.json                # Caché de precios físicos (game:paper) para cartas RL
│   │   ├── raw_tournaments_decks.csv             # Metadatos crudos de torneos y mazos (MTGTop8)
│   │   └── raw_deck_cards.csv                    # Listas crudas de 100 cartas por mazo
│   └── clean/                                    # Tablas analíticas limpias y resultados estadísticos
│       ├── tournaments_decks.csv                 # Tabla principal a nivel mazo-torneo (549 filas, 44 cols)
│       ├── deck_cards.csv                        # Tabla relacional carta-mazo enriquecida (53,879 filas)
│       ├── cards_catalog.csv                     # Catálogo analítico de 3,607 cartas únicas jugadas
│       ├── eda_quality_report.json               # Métricas de auditoría de calidad y EDA
│       └── statistical_results.json              # Resultados formales de las hipótesis H1–H4
├── figures/                                      # Visualizaciones estáticas (300 DPI) y diagramas SVG
│   ├── pipeline_flowchart.svg                    # Diagrama vectorial del flujo analítico (Sprints 1–4)
│   ├── fig1_h1_price_vs_performance.png
│   ├── fig2_h2_pareto_reserved_list.png
│   ├── fig3_h2_reprint_candidates.png
│   ├── fig4_h3_color_mana_cost.png
│   ├── fig5_h4_meta_matrix.png
│   ├── fig6_h4_longitudinal_scale.png
│   └── fig7_sprint1_data_quality.png
├── dashboard/
│   └── index.html                                # Dashboard ejecutivo interactivo (filtros en vivo + Plotly)
└── entregables/
    ├── Informe_Visual_MTG_Commander.pdf          # Informe visual en PDF para entrega en Blackboard
    └── Presentacion_MTG_Commander.pptx           # Presentación de 10 min con guion en Notas del Orador
```

---

## 3. Flujo del Pipeline Analítico (Sprints 1–4)

![Flujo del Pipeline Analítico End-to-End (Sprints 1–4)](figures/pipeline_flowchart.svg)

1. **`01_extract_data.py` (Sprint 1 — Extracción):** Descarga `oracle_cards.jsonl.gz` desde Scryfall Bulk API y extrae 60 torneos competitivos de cEDH de 2026 junto con sus listas completas de 100 cartas desde MTGTop8.
2. **`02_clean_and_eda.py` (Sprint 1 — Exploración y Limpieza):** Normaliza el 100% de los nombres de cartas (exactas, doble cara `//` y *split cards*), corrige precios digitales MTGO consultando impresiones físicas (`game:paper usd>0`, recuperando 4,678 filas críticas de la *Reserved List*), valida la completitud de mazos y genera `data/clean/`.
3. **`03_statistical_analysis.py` (Sprint 2 — Diseño Analítico e Inferencia):** Ejecuta Mann-Whitney U, Kruskal-Wallis, correlación de Spearman, $\chi^2$ de contingencia, coeficiente de Gini/Lorenz, índice HHI e intervalos de confianza de Wilson al 95%.
4. **`04_build_dashboard.py` (Sprint 3 — Visualizaciones e Interactividad):** Exporta 7 figuras a 300 DPI con anotaciones ejecutivas y construye `dashboard/index.html` con segmentadores interactivos globales en tiempo real.
5. **`05_generate_pdf_report.py` (Sprint 4 — Informe Visual PDF):** Genera `entregables/Informe_Visual_MTG_Commander.pdf` con marcadores navegables (PDF Outline), Storyboard en 4 actos, validación con comité objetivo ficticio y recomendaciones.
6. **`06_generate_pptx.py` (Sprint 4 — Presentación Oral 10 min):** Genera `entregables/Presentacion_MTG_Commander.pptx` (11 diapositivas 16:9 con tiempos minuto a minuto en las Notas del Orador).

---

## 4. Requisitos e Instalación

- **Python:** `3.10` o superior.

```bat
REM Configurar automáticamente .venv e instalar requirements.txt en Windows
run_pipeline.bat --setup
```

O manualmente en cualquier sistema operativo:
```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt   # Windows
# .venv/bin/pip install -r requirements.txt     # Linux / macOS
```

---

## 5. Ejecución del Proyecto

```bat
REM 1. Verificar estado del entorno, dependencias y datos
run_pipeline.bat --check

REM 2. Regenerar limpieza, estadística, figuras, dashboard interactivo, PDF y PPTX (sin re-descargar web)
run_pipeline.bat --skip-extract --open-dashboard

REM 3. Regenerar únicamente visualizaciones y entregables finales (pasos 4, 5 y 6)
run_pipeline.bat --from-step 4

REM 4. Ejecutar el pipeline completo desde cero (incluye scraping MTGTop8)
run_pipeline.bat
```

---

## 6. Formato de Entrega y Dashboard Interactivo

- **Entregable Blackboard — Informe Visual en PDF:** `entregables/Informe_Visual_MTG_Commander.pdf`  
  Incluye marcadores interactivos laterales por sección/hipótesis, 7 visualizaciones de alta resolución, Storyboard narrativo y matriz de validación con público objetivo ficticio.
- **Dashboard Ejecutivo Interactivo:** `dashboard/index.html`  
  Incorpora barra fija de **segmentadores dinámicos** (Escala de Torneo, Complejidad de Color, Mes 2026, Desempeño Competitivo y Slider en vivo de Presupuesto Máximo USD) que recalculan instantáneamente las 6 tarjetas KPI, los gráficos Plotly (H1, H3, H4), el buscador/filtro de cartas reimprimibles (H2) y el explorador de mazos.
- **Apoyo Visual para Defensa Oral (10 minutos):** `entregables/Presentacion_MTG_Commander.pptx`  
  11 diapositivas ejecutivas estructuradas para defensa ante comité ficticio en sesión síncrona, con guion cronometrado (`[0:00 - 10:00]`) integrado en las Notas del Orador.
