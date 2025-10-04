import os
import pandas as pd
from scripts import prepare_data


def test_prepare_data_creates_csv(tmp_path):
    """
    Vérifie que prepare_data génère un CSV avec les colonnes attendues.
    Utilise un dossier temporaire pour ne pas polluer exports/.
    """

    # Rediriger l'EXPORT_DIR vers un dossier temporaire pytest
    original_export_dir = prepare_data.EXPORT_DIR
    prepare_data.EXPORT_DIR = str(tmp_path)

    try:
        # Exécuter le script de préparation
        prepare_data.prepare_data()

        # Vérifier qu'un fichier CSV a bien été généré
        files = list(tmp_path.glob("*.csv"))
        assert files, "Aucun fichier CSV généré"
        csv_file = files[0]

        # Charger le CSV
        df = pd.read_csv(csv_file)

        # Vérifier que le CSV contient les colonnes attendues
        expected_cols = {
            "sales_date",
            "menu_item_id",
            "menu_item_name",
            "order_id",
            "customer_id",
            "order_total",
            "total_quantity",
            "total_revenue",
            "avg_price",
            "year",
            "month",
            "week",
            "day_of_week",
            "is_weekend",
        }
        missing = expected_cols - set(df.columns)
        assert not missing, f"Colonnes manquantes dans le CSV : {missing}"

    finally:
        # Restaurer EXPORT_DIR
        prepare_data.EXPORT_DIR = original_export_dir
