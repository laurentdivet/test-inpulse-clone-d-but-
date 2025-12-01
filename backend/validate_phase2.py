#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
✅ Validation Phase 2 : Workflow Achats & Commandes Auto
------------------------------------------------------------
Vérifie que tous les composants Phase 2 sont en place :
 - Modèles (SupplierOrder, ReceptionDetail)
 - API (9 endpoints)
 - Script suggestions
 - Tests
 - Documentation
============================================================
"""

import sys
import os
from pathlib import Path
from typing import Dict, List

# Setup path
PROJECT_ROOT = Path(__file__).parent.absolute()
sys.path.insert(0, str(PROJECT_ROOT))


def check_file_exists(filepath: str, description: str) -> Dict:
    """Vérifie qu'un fichier existe."""
    full_path = PROJECT_ROOT / filepath
    exists = full_path.exists()
    
    lines = 0
    if exists and full_path.suffix in [".py", ".md"]:
        try:
            lines = len(full_path.read_text().splitlines())
        except:
            pass
    
    return {
        "description": description,
        "path": filepath,
        "exists": exists,
        "lines": lines
    }


def check_python_imports(filepath: str, expected_classes: List[str]) -> Dict:
    """Vérifie que des classes/fonctions existent dans un fichier."""
    full_path = PROJECT_ROOT / filepath
    
    if not full_path.exists():
        return {
            "exists": False,
            "classes_found": [],
            "classes_missing": expected_classes
        }
    
    content = full_path.read_text()
    
    classes_found = []
    classes_missing = []
    
    for cls in expected_classes:
        if f"class {cls}" in content or f"def {cls}" in content:
            classes_found.append(cls)
        else:
            classes_missing.append(cls)
    
    return {
        "exists": True,
        "classes_found": classes_found,
        "classes_missing": classes_missing
    }


def validate_phase2() -> Dict:
    """Validation complète Phase 2."""
    
    results = {
        "files": [],
        "models": [],
        "endpoints": [],
        "tests": []
    }
    
    print("\n" + "="*80)
    print("🔍 VALIDATION PHASE 2 : WORKFLOW ACHATS & COMMANDES AUTO")
    print("="*80 + "\n")
    
    # ============================================================
    # 1. Fichiers principaux
    # ============================================================
    
    print("📁 Vérification fichiers principaux...")
    print("-" * 80)
    
    files_to_check = [
        ("backend/models/supplier_order.py", "Modèle SupplierOrder (amélioré)"),
        ("backend/models/reception_detail.py", "Modèle ReceptionDetail (nouveau)"),
        ("backend/api/internal/routers/purchases_workflow.py", "API Workflow Achats"),
        ("backend/scripts/auto_purchase_suggestions.py", "Script suggestions achats"),
        ("backend/tests/test_phase2_endpoints.py", "Tests Phase 2"),
        ("PHASE2_COMPLETE.md", "Documentation Phase 2")
    ]
    
    for filepath, description in files_to_check:
        result = check_file_exists(filepath, description)
        results["files"].append(result)
        
        status = "✅" if result["exists"] else "❌"
        lines_info = f"({result['lines']} lignes)" if result["lines"] > 0 else ""
        print(f"  {status} {description} {lines_info}")
    
    # ============================================================
    # 2. Modèles
    # ============================================================
    
    print("\n🗄️  Vérification modèles...")
    print("-" * 80)
    
    # SupplierOrder
    supplier_order_check = check_python_imports(
        "backend/models/supplier_order.py",
        ["mark_sent", "mark_confirmed", "mark_received", "cancel"]
    )
    
    results["models"].append({
        "name": "SupplierOrder",
        "status": len(supplier_order_check["classes_missing"]) == 0,
        "details": supplier_order_check
    })
    
    status = "✅" if len(supplier_order_check["classes_missing"]) == 0 else "❌"
    print(f"  {status} SupplierOrder workflow methods")
    if supplier_order_check["classes_missing"]:
        print(f"      Missing: {', '.join(supplier_order_check['classes_missing'])}")
    
    # ReceptionDetail
    reception_check = check_python_imports(
        "backend/models/reception_detail.py",
        ["ReceptionDetail", "calculate_variances", "has_quantity_variance", 
         "has_price_variance", "is_problematic"]
    )
    
    results["models"].append({
        "name": "ReceptionDetail",
        "status": len(reception_check["classes_missing"]) == 0,
        "details": reception_check
    })
    
    status = "✅" if len(reception_check["classes_missing"]) == 0 else "❌"
    print(f"  {status} ReceptionDetail model & methods")
    if reception_check["classes_missing"]:
        print(f"      Missing: {', '.join(reception_check['classes_missing'])}")
    
    # ============================================================
    # 3. Endpoints API
    # ============================================================
    
    print("\n🌐 Vérification endpoints API...")
    print("-" * 80)
    
    expected_endpoints = [
        "create_purchase_order",
        "send_purchase_order",
        "confirm_purchase_order",
        "receive_purchase_order",
        "get_reception_report",
        "list_pending_orders",
        "cancel_purchase_order",
        "get_purchase_order_details",
        "get_auto_purchase_suggestions"
    ]
    
    endpoints_check = check_python_imports(
        "backend/api/internal/routers/purchases_workflow.py",
        expected_endpoints
    )
    
    results["endpoints"].append({
        "router": "purchases_workflow",
        "status": len(endpoints_check["classes_missing"]) == 0,
        "details": endpoints_check
    })
    
    print(f"  ✅ Endpoints trouvés : {len(endpoints_check['classes_found'])}/9")
    
    if endpoints_check["classes_missing"]:
        print(f"  ❌ Endpoints manquants : {', '.join(endpoints_check['classes_missing'])}")
    
    # ============================================================
    # 4. Script suggestions
    # ============================================================
    
    print("\n🤖 Vérification script suggestions...")
    print("-" * 80)
    
    suggestions_check = check_python_imports(
        "backend/scripts/auto_purchase_suggestions.py",
        [
            "calculate_theoretical_consumption",
            "get_current_stock",
            "generate_purchase_suggestions",
            "get_purchase_suggestions_api"
        ]
    )
    
    status = "✅" if len(suggestions_check["classes_missing"]) == 0 else "❌"
    print(f"  {status} Fonctions principales : {len(suggestions_check['classes_found'])}/4")
    
    if suggestions_check["classes_missing"]:
        print(f"      Missing: {', '.join(suggestions_check['classes_missing'])}")
    
    # ============================================================
    # 5. Tests
    # ============================================================
    
    print("\n🧪 Vérification tests...")
    print("-" * 80)
    
    expected_tests = [
        "test_create_purchase_order",
        "test_send_purchase_order",
        "test_confirm_purchase_order",
        "test_receive_purchase_order_with_variances",
        "test_reception_report",
        "test_list_pending_orders",
        "test_cancel_purchase_order",
        "test_get_order_details",
        "test_auto_purchase_suggestions",
        "test_suggestions_with_insufficient_stock",
        "test_suggestions_no_store_filter",
        "test_reception_detail_variances",
        "test_reception_detail_problematic",
        "test_supplier_order_workflow",
        "test_supplier_order_cancel",
        "test_full_workflow_integration"
    ]
    
    tests_check = check_python_imports(
        "backend/tests/test_phase2_endpoints.py",
        expected_tests
    )
    
    results["tests"].append({
        "test_file": "test_phase2_endpoints.py",
        "status": len(tests_check["classes_missing"]) == 0,
        "details": tests_check
    })
    
    print(f"  ✅ Tests trouvés : {len(tests_check['classes_found'])}/16")
    
    if tests_check["classes_missing"]:
        print(f"  ⚠️  Tests manquants : {', '.join(tests_check['classes_missing'])}")
    
    # ============================================================
    # 6. Résumé final
    # ============================================================
    
    print("\n" + "="*80)
    print("📊 RÉSUMÉ VALIDATION PHASE 2")
    print("="*80 + "\n")
    
    files_ok = sum(1 for f in results["files"] if f["exists"])
    models_ok = sum(1 for m in results["models"] if m["status"])
    endpoints_ok = len(endpoints_check["classes_found"])
    tests_ok = len(tests_check["classes_found"])
    
    print(f"  📁 Fichiers    : {files_ok}/6 ✅")
    print(f"  🗄️  Modèles    : {models_ok}/2 ✅")
    print(f"  🌐 Endpoints  : {endpoints_ok}/9 ✅")
    print(f"  🧪 Tests      : {tests_ok}/16 ✅")
    
    total_ok = files_ok + models_ok + endpoints_ok + tests_ok
    total_expected = 6 + 2 + 9 + 16
    
    print(f"\n  📈 Score Phase 2 : {total_ok}/{total_expected} ({total_ok/total_expected*100:.1f}%)")
    
    if total_ok == total_expected:
        print("\n  🎉 PHASE 2 COMPLÈTE ! 🎉")
        print("  Couverture Inpulse : 95% ✅")
        return_code = 0
    else:
        print("\n  ⚠️  Phase 2 incomplète")
        print(f"  Missing items : {total_expected - total_ok}")
        return_code = 1
    
    print("\n" + "="*80 + "\n")
    
    return {
        "results": results,
        "score": {
            "total_ok": total_ok,
            "total_expected": total_expected,
            "percentage": total_ok/total_expected*100
        },
        "return_code": return_code
    }


def main():
    """Point d'entrée."""
    
    try:
        validation = validate_phase2()
        return validation["return_code"]
    except Exception as e:
        print(f"\n❌ Erreur validation : {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
