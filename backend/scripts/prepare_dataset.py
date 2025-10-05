# backend/scripts/prepare_dataset.py
import os
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def build_dataset():
    """Exemple fictif : construit un DataFrame de ventes simulées."""
    data = [
        {"date": "2025-10-01", "sku": "Pizza Margherita", "store_id": "A1", "qty": 42, "price": 11.5},
        {"date": "2025-10-02", "sku": "Pizza Margherita", "store_id": "A1", "qty": 39, "price": 11.5},
        {"date": "2025-10-03", "sku": "Tiramisu", "store_id": "A1", "qty": 22, "price": 5.9},
    ]
    return pd.DataFrame(data)

def main(output_dir="backend/exports"):
    """Prépare les données et écrit un CSV."""
    os.makedirs(output_dir, exist_ok=True)
    df = build_dataset()
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_path = os.path.join(output_dir, f"dataset_sales_{timestamp}.csv")
    df.to_csv(csv_path, index=False)
    print(f"✅ CSV généré : {csv_path}")
    return csv_path

if __name__ == "__main__":
    main()
