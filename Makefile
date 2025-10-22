# ============================================================
# 🧠 Délice’Go QA Suite – Makefile (v10.8.4)
# ------------------------------------------------------------
# Commandes de test et maintenance backend
# Inspiré du pipeline interne Inpulse.ai
# ============================================================

PYTHONPATH := .
PYTHON := python3
TEST_DIR := backend/tests
ENV_FILE := .env

# ============================================================
# 🎯 Tests unitaires & sanity checks
# ============================================================

test-forecasts:
	@echo "🚀 Test API /forecasts ..."
	@PYTHONPATH=$(PYTHONPATH) pytest -q $(TEST_DIR)/test_api_forecasts.py || (echo "❌ Échec test API forecasts" && exit 1)
	@echo "✅ Test /forecasts OK.\n"

test-monitoring:
	@echo "🩺 Test API /monitoring/health ..."
	@PYTHONPATH=$(PYTHONPATH) pytest -q $(TEST_DIR)/test_api_monitoring.py || (echo "❌ Échec test monitoring" && exit 1)
	@echo "✅ Test /monitoring OK.\n"

test-orm:
	@echo "🧱 Vérification cohérence ORM ↔ MySQL ..."
	@PYTHONPATH=$(PYTHONPATH) pytest -q $(TEST_DIR)/test_orm_schema_consistency.py || (echo "❌ Erreur cohérence ORM" && exit 1)
	@echo "✅ Cohérence ORM ↔ MySQL OK.\n"

# ============================================================
# 🧩 Test global
# ============================================================

test-all:
	@echo "============================================================"
	@echo "🔍 Lancement de la suite QA complète Délice’Go"
	@echo "============================================================"
	@make test-forecasts
	@make test-monitoring
	@make test-orm
	@echo "============================================================"
	@echo "🎉 Tous les tests sont PASSÉS avec succès !"
	@echo "✅ Backend Délice’Go v10.8.4 – Production Ready 🚀"
	@echo "============================================================"

# ============================================================
# 🧰 Utilitaires
# ============================================================

show-db:
	@echo "🔎 Base de données courante :"
	@grep DB_NAME $(ENV_FILE) || echo "⚠️  Fichier .env manquant."

lint:
	@echo "🧹 Vérification syntaxe Python (flake8)..."
	@flake8 backend || echo "⚠️ Warnings détectés."

# ============================================================
# 📦 Nettoyage
# ============================================================

clean:
	@echo "🧽 Nettoyage des caches pytest et artefacts..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + || true
	@rm -rf .pytest_cache || true
	@echo "✅ Nettoyage terminé."
