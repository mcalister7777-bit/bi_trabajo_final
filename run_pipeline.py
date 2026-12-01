#!/usr/bin/env python3
"""
Orquestador de Ejecución del Proyecto BI — Magic: The Gathering (Commander / cEDH)
Ejecuta de principio a fin (o por etapas) el pipeline de extracción, limpieza,
análisis estadístico, visualización interactiva y generación de entregables (PDF y PPTX).

Ejemplos de uso:
  python run_pipeline.py                        # Ejecuta todo el pipeline (pasos 1 al 6)
  python run_pipeline.py --skip-extract         # Usa los datos en data/raw/ y ejecuta pasos 2 al 6
  python run_pipeline.py --steps 3 4 5 6        # Ejecuta únicamente los pasos indicados
  python run_pipeline.py --from-step 4          # Ejecuta desde el paso 4 hasta el 6
  python run_pipeline.py --skip-extract --open-dashboard
  python run_pipeline.py --check                # Verifica dependencias y archivos sin ejecutar
"""

import argparse
import importlib.util
import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / "scripts"

PIPELINE_STEPS = [
    {
        "id": 1,
        "script": "01_extract_data.py",
        "sprint": "Sprint 1",
        "title": "Extracción de datos reales (MTGTop8 + Scryfall Bulk API)",
        "outputs": [
            "data/raw/oracle_cards.jsonl.gz",
            "data/raw/raw_tournaments_decks.csv",
            "data/raw/raw_deck_cards.csv",
        ],
    },
    {
        "id": 2,
        "script": "02_clean_and_eda.py",
        "sprint": "Sprint 1",
        "title": "Limpieza, enriquecimiento con precios físicos y EDA",
        "outputs": [
            "data/clean/tournaments_decks.csv",
            "data/clean/deck_cards.csv",
            "data/clean/cards_catalog.csv",
            "data/clean/eda_quality_report.json",
        ],
    },
    {
        "id": 3,
        "script": "03_statistical_analysis.py",
        "sprint": "Sprint 2",
        "title": "Análisis estadístico formal de hipótesis (H1–H4)",
        "outputs": [
            "data/clean/statistical_results.json",
        ],
    },
    {
        "id": 4,
        "script": "04_build_dashboard.py",
        "sprint": "Sprint 3",
        "title": "Generación de figuras HD (300 DPI) y Dashboard HTML interactivo",
        "outputs": [
            "dashboard/index.html",
            "figures/fig1_h1_price_vs_performance.png",
            "figures/fig2_h2_pareto_reserved_list.png",
            "figures/fig3_h2_reprint_candidates.png",
            "figures/fig4_h3_color_mana_cost.png",
            "figures/fig5_h4_meta_matrix.png",
            "figures/fig6_h4_longitudinal_scale.png",
            "figures/fig7_sprint1_data_quality.png",
        ],
    },
    {
        "id": 5,
        "script": "05_generate_pdf_report.py",
        "sprint": "Sprint 4",
        "title": "Generación del Informe Visual Ejecutivo en PDF",
        "outputs": [
            "entregables/Informe_Visual_MTG_Commander.pdf",
        ],
    },
    {
        "id": 6,
        "script": "06_generate_pptx.py",
        "sprint": "Sprint 4",
        "title": "Generación de la Presentación Ejecutiva PowerPoint (PPTX)",
        "outputs": [
            "entregables/Presentacion_MTG_Commander.pptx",
        ],
    },
    {
        "id": 7,
        "script": "07_build_interactive_presentation.py",
        "sprint": "Sprint 4",
        "title": "Generación de la Presentación Interactiva Web (tipo PPT + Plotly)",
        "outputs": [
            "dashboard/presentacion_interactiva.html",
        ],
    },
    {
        "id": 8,
        "script": "08_build_colors_presentation.py",
        "sprint": "Sprint 4",
        "title": "Generación de la Presentación Interactiva de Colores WUBRG",
        "outputs": [
            "dashboard/presentacion_colores.html",
        ],
    },
]

REQUIRED_MODULES = [
    ("requests", "requests"),
    ("bs4", "beautifulsoup4"),
    ("pandas", "pandas"),
    ("numpy", "numpy"),
    ("scipy", "scipy"),
    ("matplotlib", "matplotlib"),
    ("seaborn", "seaborn"),
    ("plotly", "plotly"),
    ("reportlab", "reportlab"),
    ("PIL", "Pillow"),
    ("pptx", "python-pptx"),
]


def configure_console_utf8() -> None:
    """Asegura salida UTF-8 en terminales de Windows."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass


def check_dependencies() -> list[str]:
    """Devuelve la lista de paquetes requeridos que no están instalados en el intérprete actual."""
    missing = []
    for mod_name, pkg_name in REQUIRED_MODULES:
        if importlib.util.find_spec(mod_name) is None:
            missing.append(pkg_name)
    return missing


def check_raw_files() -> list[str]:
    """Verifica si existen los archivos base en data/raw/ para usar --skip-extract."""
    required_raw = [
        "data/raw/oracle_cards.jsonl.gz",
        "data/raw/raw_tournaments_decks.csv",
        "data/raw/raw_deck_cards.csv",
    ]
    return [rel for rel in required_raw if not (BASE_DIR / rel).exists()]


def run_environment_check() -> int:
    print("=" * 74)
    print(" VERIFICACIÓN DE ENTORNO — PROYECTO BI MTG COMMANDER (cEDH)")
    print("=" * 74)
    print(f"Python activo : {sys.executable} ({sys.version.split()[0]})")
    print(f"Directorio    : {BASE_DIR}")

    missing_pkgs = check_dependencies()
    if missing_pkgs:
        print(f"\n[FALTA] Paquetes pendientes de instalar ({len(missing_pkgs)}): {', '.join(missing_pkgs)}")
        print("        Instálalos en un entorno virtual con:")
        if os.name == "nt":
            print("          python -m venv .venv")
            print("          .venv\\Scripts\\pip install -r requirements.txt")
        else:
            print("          python3 -m venv .venv")
            print("          .venv/bin/pip install -r requirements.txt")
    else:
        print("\n[OK] Todas las dependencias de Python están instaladas.")

    missing_raw = check_raw_files()
    if missing_raw:
        print(f"[INFO] Archivos crudos faltantes ({len(missing_raw)}): {', '.join(missing_raw)}")
        print("       Se descargarán automáticamente al ejecutar el Paso 1.")
    else:
        print("[OK] Datos crudos en data/raw/ disponibles (puedes usar --skip-extract).")

    print("\nEstado de scripts del pipeline:")
    for step in PIPELINE_STEPS:
        spath = SCRIPTS_DIR / step["script"]
        status = "OK" if spath.exists() else "NO ENCONTRADO"
        print(f"  [{status}] Paso {step['id']}: scripts/{step['script']} — {step['title']}")

    print("=" * 74)
    return 1 if missing_pkgs else 0


def resolve_selected_steps(args: argparse.Namespace) -> list[dict]:
    selected_ids = [s["id"] for s in PIPELINE_STEPS]

    if args.steps:
        selected_ids = sorted(set(args.steps))
    elif args.from_step:
        selected_ids = [sid for sid in selected_ids if sid >= args.from_step]

    if args.skip_extract and 1 in selected_ids:
        selected_ids.remove(1)

    return [s for s in PIPELINE_STEPS if s["id"] in selected_ids]


def run_step(step: dict, index: int, total: int) -> float:
    script_path = SCRIPTS_DIR / step["script"]
    if not script_path.exists():
        raise FileNotFoundError(f"No se encontró el script: {script_path}")

    print("\n" + "-" * 74)
    print(f"[{index}/{total}] Paso {step['id']} ({step['sprint']}): {step['title']}")
    print(f"      Script: scripts/{step['script']}")
    print("-" * 74)

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    t0 = time.perf_counter()
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(BASE_DIR),
        env=env,
    )
    elapsed = time.perf_counter() - t0

    if result.returncode != 0:
        raise RuntimeError(
            f"El Paso {step['id']} ({step['script']}) falló con código de salida {result.returncode}."
        )

    print(f"[OK] Paso {step['id']} completado en {elapsed:.2f}s")
    return elapsed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Ejecuta el pipeline completo de analítica y visualización MTG Commander (cEDH)."
    )
    parser.add_argument(
        "--skip-extract",
        action="store_true",
        help="Omite el Paso 1 (extracción web/API) y reutiliza los datos existentes en data/raw/.",
    )
    parser.add_argument(
        "--steps",
        type=int,
        nargs="+",
        choices=[1, 2, 3, 4, 5, 6, 7, 8],
        help="Ejecuta únicamente los números de paso indicados (ej. --steps 2 3 4).",
    )
    parser.add_argument(
        "--from-step",
        type=int,
        choices=[1, 2, 3, 4, 5, 6, 7, 8],
        help="Ejecuta el pipeline comenzando desde el paso indicado hasta el paso 8.",
    )
    parser.add_argument(
        "--open-dashboard",
        action="store_true",
        help="Abre dashboard/index.html en el navegador predeterminado al finalizar.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verifica dependencias, scripts y archivos de datos sin ejecutar el pipeline.",
    )
    return parser.parse_args()


def main() -> int:
    configure_console_utf8()
    args = parse_args()

    if args.check:
        return run_environment_check()

    steps_to_run = resolve_selected_steps(args)
    if not steps_to_run:
        print("[WARN] No hay pasos seleccionados para ejecutar.")
        return 0

    missing_pkgs = check_dependencies()
    if missing_pkgs:
        print("[ERROR] Faltan dependencias de Python requeridas para ejecutar el pipeline:")
        print(f"        {', '.join(missing_pkgs)}")
        print("\nConfigura e instala el entorno virtual ejecutando:")
        if os.name == "nt":
            print("  run_pipeline.bat --setup")
            print("  (o manualmente: python -m venv .venv && .venv\\Scripts\\pip install -r requirements.txt)")
        else:
            print("  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt")
        return 1

    if args.skip_extract or (steps_to_run[0]["id"] == 2 and 1 not in [s["id"] for s in steps_to_run]):
        missing_raw = check_raw_files()
        if missing_raw:
            print("[ERROR] No se encontraron todos los archivos crudos en data/raw/:")
            for m in missing_raw:
                print(f"  - {m}")
            print("Ejecuta primero sin --skip-extract para descargar los datos desde las fuentes públicas.")
            return 1

    print("=" * 74)
    print(" PIPELINE BI — MAGIC: THE GATHERING (FORMATO COMMANDER / cEDH)")
    print("=" * 74)
    steps_label = ", ".join(f"{s['id']}:{s['script']}" for s in steps_to_run)
    print(f"Intérprete : {sys.executable}")
    print(f"Pasos      : {steps_label}")

    total_t0 = time.perf_counter()
    timings = []

    try:
        for idx, step in enumerate(steps_to_run, start=1):
            elapsed = run_step(step, idx, len(steps_to_run))
            timings.append((step, elapsed))
    except Exception as exc:
        print(f"\n[ERROR] Ejecución interrumpida: {exc}", file=sys.stderr)
        return 1

    total_elapsed = time.perf_counter() - total_t0

    print("\n" + "=" * 74)
    print(f" EJECUCIÓN FINALIZADA CON ÉXITO EN {total_elapsed:.2f}s")
    print("=" * 74)
    for step, elapsed in timings:
        print(f"  - Paso {step['id']} ({step['script']}): {elapsed:.2f}s")

    print("\nArtefactos principales disponibles:")
    key_outputs = [
        "dashboard/index.html",
        "entregables/Informe_Visual_MTG_Commander.pdf",
        "entregables/Presentacion_MTG_Commander.pptx",
        "data/clean/eda_quality_report.json",
        "data/clean/statistical_results.json",
    ]
    for rel in key_outputs:
        p = BASE_DIR / rel
        if p.exists():
            size_kb = p.stat().st_size / 1024
            print(f"  [OK] {rel:<46} ({size_kb:,.1f} KB)")

    if args.open_dashboard:
        dash_path = BASE_DIR / "dashboard" / "index.html"
        if dash_path.exists():
            print(f"\n[INFO] Abriendo dashboard interactivo: {dash_path}")
            webbrowser.open(dash_path.as_uri())

    return 0


if __name__ == "__main__":
    sys.exit(main())
