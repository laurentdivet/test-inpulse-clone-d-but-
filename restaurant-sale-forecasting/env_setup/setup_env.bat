@echo off
SETLOCAL

echo 🔧 Configuration de l'environnement virtuel...

where python >nul 2>nul
IF %ERRORLEVEL% NEQ 0 (
    echo ❌ Python n'est pas installé ou pas dans le PATH.
    exit /b 1
)

IF NOT EXIST venv (
    echo 📦 Création de l'environnement virtuel...
    python -m venv venv
) ELSE (
    echo ✅ venv déjà présent
)

echo ⚡ Activation du venv...
call venv\Scripts\activate

echo ⬆️  Mise à jour de pip...
python -m pip install --upgrade pip

IF EXIST env_setup\requirements_freeze.txt (
    echo 📥 Installation depuis requirements_freeze.txt
    pip install -r env_setup\requirements_freeze.txt
) ELSE (
    echo 📥 Installation depuis requirements.txt
    pip install -r env_setup\requirements.txt
)

echo 🎉 Environnement prêt !
echo 👉 Active plus tard avec : venv\Scripts\activate

ENDLOCAL
