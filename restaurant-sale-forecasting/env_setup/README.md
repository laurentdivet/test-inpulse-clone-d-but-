# ⚙️ Setup de l'environnement - Restaurant Sale Forecasting

Ce dossier contient tout le nécessaire pour configurer rapidement un environnement de développement ou de production pour le projet **restaurant-sale-forecasting**.

---

## 📦 Fichiers inclus

- `requirements.txt`  
  ➝ Dépendances avec **versions libres** (toujours les dernières stables).  
  ➝ À utiliser en **développement**.

- `requirements_freeze.txt`  
  ➝ Dépendances avec **versions figées** (issues de ton venv).  
  ➝ À utiliser en **production** pour garantir une reproductibilité à 100%.  
  ➝ Se régénère avec :  
  ```bash
  pip freeze > env_setup/requirements_freeze.txt
