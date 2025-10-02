#!/bin/bash

# 🚀 Script pour relancer le frontend Vite proprement

# Étape 1 : tuer tous les processus Vite/Node qui pourraient bloquer
echo "🔪 Arrêt des serveurs Vite/Node en cours..."
pkill -f "vite" 2>/dev/null
pkill -f "node.*vite" 2>/dev/null

# Étape 2 : attendre un peu pour libérer le port (3090 par ex)
sleep 1

# Étape 3 : relancer le frontend
echo "🚀 Lancement du frontend DéliceGo (React + Vite)"
npm run dev
