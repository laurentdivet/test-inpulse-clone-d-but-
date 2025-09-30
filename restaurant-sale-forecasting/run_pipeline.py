# run_pipeline.py
import subprocess
import sys

SCRIPTS = [
    ("🔄 Synchronisation des ventes", "sync_sales.py"),
    ("🧹 Préparation du dataset", "prepare_dataset.py"),
    ("🤖 Entraînement du modèle", "train_model.py"),
    ("📊 Génération des prévisions", "predict_sales.py"),
]

def run_script(description, script_name):
    print(f"\n=== {description} ===")
    try:
        result = subprocess.run([sys.executable, script_name], check=True)
        if result.returncode == 0:
            print(f"✅ {description} terminé avec succès.")
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'exécution de {script_name} ({description}).")
        sys.exit(1)

if __name__ == "__main__":
    print("🚀 Lancement du pipeline restaurant-sale-forecasting")
    for desc, script in SCRIPTS:
        run_script(desc, script)
    print("\n🎉 Pipeline complet exécuté avec succès !")
