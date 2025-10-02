import os
import shutil

# === Mapping des fichiers/dossiers vers leur emplacement cible ===
mapping = {
    # Dataset
    "sync_sales.py": "dataset",
    "prepare_dataset.py": "dataset",
    "train_model.py": "dataset",
    "predict_sales.py": "dataset",
    "dataset_sales.csv": "dataset",
    "final_eda.ipynb": "dataset/notebooks",
    "final_model.ipynb": "dataset/notebooks",

    # Dashboards et doc
    "dashboard_app.py": "docs",
    "dashboard_dash.py": "docs",
    "dashboard_kpi_global.py": "docs",
    "dashboard_kpi_suppliers.py": "docs",
    "dashboard_plotly.py": "docs",
    "config": "docs",
    "export_data": "docs",
    "scripts": "docs",

    # Archives
    "TastyIgniter": "old",
    "opensourcepos": "old",
    "archives": "old",
    "backend_backup": "old",
    "analysis": "old",
    "ospos.sql": "old",
    "tastyigniter.sql": "old",
}

# === Fonctions utilitaires ===
def move_item(item, target_folder):
    """Déplace un fichier/dossier vers le bon dossier avec gestion des doublons"""
    os.makedirs(target_folder, exist_ok=True)
    base_name = os.path.basename(item)
    target_path = os.path.join(target_folder, base_name)

    # Gestion des doublons
    if os.path.exists(target_path):
        name, ext = os.path.splitext(base_name)
        counter = 1
        while os.path.exists(target_path):
            target_path = os.path.join(target_folder, f"{name}_dup{counter}{ext}")
            counter += 1
        print(f"   ⚠️ Conflit détecté, renommage en {target_path}")

    print(f"   🔄 Déplacement de {item} → {target_path}")
    shutil.move(item, target_path)


def check_structure(base_path="."):
    print("\n🔍 Vérification et réparation de l'arborescence...\n")

    required_dirs = ["backend", "dataset", "frontend", "docs", "old"]

    # Vérifier / créer les dossiers racine
    for d in required_dirs:
        path = os.path.join(base_path, d)
        if not os.path.exists(path):
            os.makedirs(path)
            print(f"   📂 Créé : {path}")
        else:
            print(f"✅ {d}/ existe")

    # Vérifier et déplacer selon le mapping
    for item, target in mapping.items():
        current_paths = []

        # Recherche partout (niveau racine et sous-dossiers)
        for root, dirs, files in os.walk(base_path):
            if item in files or item in dirs:
                current_paths.append(os.path.join(root, item))

        for current_path in current_paths:
            if os.path.exists(current_path):
                move_item(current_path, os.path.join(base_path, target))

    print("\n🎉 Vérification terminée. L'arborescence est maintenant propre.\n")


if __name__ == "__main__":
    check_structure()
