@echo off
SETLOCAL

echo 🔧 Configuration de l'environnement virtuel pour restaurant-sale-forecasting...

:: 1. Vérifier Python
where python >nul 2>nul
IF %ERRORLEVEL% NEQ 0 (
    echo ❌ Python n'est pas installé ou pas dans le PATH.
    exit /b 1
)

:: 2. Créer un environnement virtuel
IF NOT EXIST venv (
    echo 📦 Création de l'environnement virtuel (venv)...
    python -m venv venv
) ELSE (
    echo ✅ venv déjà présent
)

:: 3. Activer le venv
echo ⚡ Activation du venv...
call venv\Scripts\activate

:: 4. Mise à jour de pip
echo ⬆️  Mise à jour de pip...
python -m pip install --upgrade pip

:: 5. Installer les dépendances
IF EXIST requirements_freeze.txt (
    echo 📥 Installation depuis requirements_freeze.txt (versions figées)...
    pip install -r requirements_freeze.txt
) ELSE (
    echo 📥 Installation depuis requirements.txt (versions récentes)...
    pip install -r requirements.txt
)

echo 🎉 Environnement prêt !
echo 👉 Pour l'utiliser plus tard, tape : venv\Scripts\activate

ENDLOCAL
