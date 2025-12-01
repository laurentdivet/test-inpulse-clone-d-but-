#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validation Phase 1 - Vérification des imports
"""

import sys
import os

# Ajouter le répertoire backend au path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

print("🔍 Validation Phase 1 - Tests d'import\n")

# Test 1 : Import stores_dashboard
try:
    from backend.api.internal.routers import stores_dashboard
    print("✅ stores_dashboard importé")
    print(f"   - {len([r for r in dir(stores_dashboard.router.routes)])} routes détectées")
except Exception as e:
    print(f"❌ stores_dashboard : {e}")
    sys.exit(1)

# Test 2 : Import inventory_management
try:
    from backend.api.internal.routers import inventory_management
    print("✅ inventory_management importé")
    print(f"   - {len([r for r in dir(inventory_management.router.routes)])} routes détectées")
except Exception as e:
    print(f"❌ inventory_management : {e}")
    sys.exit(1)

# Test 3 : Import model_quality
try:
    from backend.api.internal.routers import model_quality
    print("✅ model_quality importé")
    print(f"   - {len([r for r in dir(model_quality.router.routes)])} routes détectées")
except Exception as e:
    print(f"❌ model_quality : {e}")
    sys.exit(1)

# Test 4 : Vérifier modèle PipelineRun
try:
    from backend.models.pipeline_run import PipelineRun
    import sqlalchemy as sa
    
    # Vérifier que la colonne metrics existe
    has_metrics = hasattr(PipelineRun, 'metrics')
    if has_metrics:
        print("✅ PipelineRun.metrics existe")
    else:
        print("⚠️ PipelineRun.metrics non trouvé (migration à faire)")
except Exception as e:
    print(f"❌ PipelineRun : {e}")
    sys.exit(1)

# Test 5 : Vérifier fichiers créés
files_to_check = [
    "backend/api/internal/routers/stores_dashboard.py",
    "backend/api/internal/routers/inventory_management.py",
    "backend/api/internal/routers/model_quality.py",
    "alembic/versions/20251118_add_metrics.py",
    "backend/tests/test_phase1_endpoints.py",
    "PHASE1_COMPLETE.md",
    "ROADMAP_COMPLETE_INPULSE.md"
]

print("\n📁 Vérification des fichiers créés :")
all_files_ok = True
for filepath in files_to_check:
    full_path = os.path.join(PROJECT_ROOT, filepath)
    if os.path.exists(full_path):
        size = os.path.getsize(full_path)
        print(f"   ✅ {filepath} ({size:,} octets)")
    else:
        print(f"   ❌ {filepath} - MANQUANT")
        all_files_ok = False

if not all_files_ok:
    sys.exit(1)

print("\n🎉 Phase 1 : Validation réussie !")
print("\n📋 Prochaines étapes :")
print("   1. cd backend && alembic upgrade head")
print("   2. uvicorn backend.main:app --reload")
print("   3. pytest backend/tests/test_phase1_endpoints.py -v")
print("   4. Accès Swagger : http://localhost:8000/docs")
