#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Package : backend.api.routers
------------------------------------------------------------
Ce package regroupe tous les sous-routers FastAPI utilisés
par l'application Inpulse-AI Clone :
 - forecasts.py          → API des prévisions
 - forecasts_stats.py    → Statistiques globales de prévisions
 - dashboard.py          → Vues SQL du dashboard
 - pipeline.py           → Historique et gestion des runs pipeline
 - pipeline_stats.py     → Statistiques agrégées du pipeline
============================================================
"""

from backend.api.routers import (
    forecasts,
    forecasts_stats,
    dashboard,
    pipeline,
    pipeline_stats,
)

# Permet les imports propres depuis main.py ou ailleurs
__all__ = [
    "forecasts",
    "forecasts_stats",
    "dashboard",
    "pipeline",
    "pipeline_stats",
]
