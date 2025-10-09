import os
import pandas as pd
from backend.scripts import prepare_dataset


def test_prepare_data_creates_csv(tmp_path):
    """
    Vérifie que prepare_dataset.py génère un CSV valide avec les colonnes attendues.
    Utilise un dossier temporaire pour ne pas polluer backend/exports/.
    """

    # Rediriger l'EXPORT_DIR vers un dossier temporaire pytest
    original_export_dir = prepare_dataset.EXPORT_DIR
    prepare_dataset.EXPORT_DIR = str(tmp_path)

    try:
        # Exécuter le script principal
        csv_path = prepare_dataset.main(output_dir=str(tmp_path))

        # Vérifier qu'un fichier CSV a bien été généré
        assert os.path.exists(csv_path), "❌ Aucun fichier CSV généré"

        # Charger le CSV
        df = pd.read_csv(csv_path)
        assert not df.empty, "❌ Le CSV est vide"

        # Colonnes attendues dans le dataset final (cohérentes avec prepare_dataset)
        expected_cols = {
            "date",          # correspond à Sale.sale_date
            "store_id",
            "sku",           # correspond à MenuItem.name
            "qty",
            "price",
            "revenue",
            "weekday",
            "is_weekend",
            "month",
            "day",
        }

        # Vérifie la présence de toutes les colonnes
        missing = expected_cols - set(df.columns)
        assert not missing, f"❌ Colonnes manquantes dans le CSV : {missing}"

        # Vérifie quelques types de données
        assert pd.api.types.is_datetime64_any_dtype(pd.to_datetime(df["date"], errors="coerce")), "❌ Colonne date invalide"
        assert df["qty"].dtype in ("int64", "float64"), "❌ Colonne qty invalide"
        assert df["price"].dtype in ("int64", "float64"), "❌ Colonne price invalide"

        print(f"✅ Test réussi : {len(df)} lignes et colonnes valides générées.")

    finally:
        # Restaurer EXPORT_DIR d’origine
        prepare_dataset.EXPORT_DIR = original_export_dir
