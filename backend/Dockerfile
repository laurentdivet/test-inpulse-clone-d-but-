# ============================================================
# 🐳 Dockerfile — Backend Délice’Go (v14.0 Stable ✅)
# ------------------------------------------------------------
# Environnement complet :
#  • FastAPI + SQLAlchemy + XGBoost + MySQL
#  • Compatible Alembic, Pipelines, et Tests Pytest
# Inspiré d’Inpulse.ai — Optimisé pour Délice’Go
# Auteur : Laurent DIVET
# ============================================================

FROM python:3.11-slim

# ------------------------------------------------------------
# 🧰 Configuration système de base
# ------------------------------------------------------------
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    TZ=Europe/Paris

WORKDIR /app

# ------------------------------------------------------------
# 🧩 Installation des dépendances système
# ------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    libpq-dev \
    default-libmysqlclient-dev \
    curl \
    git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------
# 📦 Installation des dépendances Python
# ------------------------------------------------------------
COPY backend/requirements.txt /app/requirements.txt

RUN pip install --upgrade pip setuptools wheel \
    && pip install -r /app/requirements.txt \
    && pip cache purge

# ------------------------------------------------------------
# 📁 Copie du code source backend
# ------------------------------------------------------------
COPY backend /app/backend

# ------------------------------------------------------------
# ⚙️ Variables d’environnement
# ------------------------------------------------------------
ENV PYTHONPATH=/app \
    APP_ENV=production \
    DATABASE_URL=mysql+pymysql://inpulse:SuperMotDePasseAI2025!@inpulse_db:3306/inpulse \
    REDIS_URL=redis://inpulse_redis:6379/0 \
    UVICORN_PORT=8000

EXPOSE 8000

# ------------------------------------------------------------
# 🧪 Vérification de l’installation
# ------------------------------------------------------------
RUN python -m pip show fastapi >/dev/null || (echo "❌ FastAPI manquant !" && exit 1)
RUN python -m pip show sqlalchemy >/dev/null || (echo "❌ SQLAlchemy manquant !" && exit 1)
RUN python -m pip show xgboost >/dev/null || (echo "⚠️ XGBoost non détecté — facultatif pour le build" && true)

# ------------------------------------------------------------
# 🚀 Commande de démarrage
# ------------------------------------------------------------
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
