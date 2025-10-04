# =========================
# 🐍 STAGE 1 : Build backend
# =========================
FROM python:3.12-slim AS builder

# Définir le répertoire de travail
WORKDIR /app

# Variables d’environnement Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Installer les dépendances système minimales (MariaDB = remplaçant de MySQL)
RUN apt-get update && apt-get install -y \
    build-essential \
    libmariadb-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Copier uniquement le fichier des dépendances
COPY backend/requirements.txt .

# Installer les dépendances Python dans le conteneur
RUN pip install --no-cache-dir -r requirements.txt


# =========================
# ⚙️ STAGE 2 : Runtime FastAPI
# =========================
FROM python:3.12-slim

# Répertoire de travail de l'application
WORKDIR /app

# Copier les dépendances Python depuis le builder
COPY --from=builder /usr/local /usr/local

# Copier le code du backend
COPY backend /app

# Exposer le port FastAPI
EXPOSE 8000

# Commande de démarrage
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
