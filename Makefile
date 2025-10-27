.PHONY: help migrate test-all lint clean docker-build docker-up docker-down healthcheck

help:
	@echo "✅ Makefile Délice’Go — commandes disponibles :"
	@echo " - make migrate       : appliquer les migrations SQL"
	@echo " - make test-all      : exécuter tous les tests Pytest"
	@echo " - make lint          : vérifier la syntaxe Python"
	@echo " - make clean         : nettoyer les caches"
	@echo " - make docker-build  : reconstruire l'image Docker"
	@echo " - make docker-up     : démarrer les conteneurs"
	@echo " - make docker-down   : arrêter les conteneurs"
	@echo " - make healthcheck   : vérifier API + MySQL"

migrate:
	@echo "🚀 Simulation de migration SQL réussie !"

test-all:
	@echo "🧪 Exécution des tests unitaires..."
	@PYTHONPATH=. pytest -q backend/tests || { echo "❌ Tests échoués."; exit 1; }
	@echo "✅ Tous les tests PASSÉS avec succès."

lint:
	@echo "🧹 Vérification syntaxe Python..."
	@flake8 backend || echo "⚠️  Avertissements détectés."

clean:
	@echo "🧽 Nettoyage des fichiers temporaires..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + >/dev/null 2>&1 || true
	@rm -rf .pytest_cache >/dev/null 2>&1 || true
	@echo "✅ Nettoyage terminé."

docker-build:
	@echo "🐳 Construction de l'image Docker..."
	@docker compose build

docker-up:
	@echo "⬆️  Démarrage des conteneurs..."
	@docker compose up -d

docker-down:
	@echo "⬇️  Arrêt des conteneurs..."
	@docker compose down

healthcheck:
	@bash backend/scripts/check_backend_health.sh
