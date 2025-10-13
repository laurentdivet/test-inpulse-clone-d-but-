#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Script : verify_routes.py
------------------------------------------------------------
Liste toutes les routes FastAPI de l’application principale
et permet d’exporter le résultat au format JSON.

Usage :
    PYTHONPATH=. python3 backend/scripts/verify_routes.py
    PYTHONPATH=. python3 backend/scripts/verify_routes.py --json
============================================================
"""

import sys
import os
import json
import argparse
from datetime import datetime
from rich.console import Console
from rich.table import Table

# ============================================================
# 🧩 Configuration du contexte projet
# ============================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.append(BASE_DIR)

EXPORT_DIR = os.path.join(BASE_DIR, "backend", "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)
EXPORT_PATH = os.path.join(EXPORT_DIR, "routes_report.json")

from backend.main import app  # noqa

console = Console()


# ============================================================
# 🔍 Fonction principale
# ============================================================

def collect_routes():
    """
    Parcourt toutes les routes FastAPI et renvoie une liste de dicts.
    """
    routes_data = []
    for route in sorted(app.routes, key=lambda r: r.path):
        methods = sorted(list(route.methods)) if hasattr(route, "methods") else []
        routes_data.append({
            "methods": methods,
            "path": route.path,
            "name": getattr(route, "name", None),
            "module": getattr(route.endpoint, "__module__", None),
        })
    return routes_data


def display_routes(routes_data):
    """
    Affiche les routes dans une table colorée avec Rich.
    """
    table = Table(title="📡 Routes FastAPI - Inpulse-AI Clone (v1.1 Phase 9)", show_lines=True)
    table.add_column("Méthodes", style="cyan", no_wrap=True)
    table.add_column("Chemin", style="green")
    table.add_column("Nom", style="white")
    table.add_column("Module", style="magenta")

    for route in routes_data:
        methods = ",".join(route["methods"]) or "-"
        path = route["path"]
        name = route["name"] or "-"
        module = route["module"] or "-"
        table.add_row(methods, path, name, module)

    console.print(table)
    console.print(f"\n[bold yellow]Total routes :[/bold yellow] {len(routes_data)}")


def export_to_json(routes_data):
    """
    Exporte les routes collectées au format JSON dans backend/exports/routes_report.json.
    """
    report = {
        "generated_at": datetime.now().isoformat(),
        "total_routes": len(routes_data),
        "routes": routes_data,
    }

    with open(EXPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4, ensure_ascii=False)

    console.print(f"\n💾 Rapport exporté vers : [green]{EXPORT_PATH}[/green]")


# ============================================================
# 🚀 Exécution principale
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lister les routes FastAPI")
    parser.add_argument(
        "--json", action="store_true",
        help="Exporte le rapport des routes au format JSON"
    )
    args = parser.parse_args()

    console.print("[bold blue]\n🔍 Vérification des routes FastAPI…[/bold blue]")
    routes_data = collect_routes()
    display_routes(routes_data)

    if args.json:
        export_to_json(routes_data)

    console.print("[bold green]✅ Vérification terminée.[/bold green]\n")
