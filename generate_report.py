import os
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

# === 1. Charger les données de prévisions ===
forecast_dir = "data/forecasts"
plots_dir = os.path.join(forecast_dir, "plots")

files = {
    "7": os.path.join(forecast_dir, "predictions_7d.csv"),
    "15": os.path.join(forecast_dir, "predictions_15d.csv"),
    "30": os.path.join(forecast_dir, "predictions_30d.csv"),
}

forecasts = {}
for horizon, path in files.items():
    if os.path.exists(path):
        forecasts[horizon] = pd.read_csv(path, parse_dates=["order_date"])
    else:
        print(f"⚠️ Fichier manquant : {path}")

if not forecasts:
    raise ValueError("❌ Aucun fichier de prévisions trouvé. Lance d'abord predict_sales.py")

# === 2. Créer un résumé des tendances ===
summary_texts = []
for horizon, df in forecasts.items():
    total_pred = df["predicted_total"].sum()
    avg_temp = df["temp"].mean() if "temp" in df.columns else None
    avg_humidity = df["humidity"].mean() if "humidity" in df.columns else None
    summary_texts.append(
        f"Prévisions sur {horizon} jours : CA total attendu = {total_pred:,.0f} € "
        f"(Température moyenne prévue : {avg_temp:.1f}°C, Humidité moyenne : {avg_humidity:.1f}%)."
    )

# === 3. Générer un graphique global comparatif ===
plt.figure(figsize=(10, 6))
for horizon, df in forecasts.items():
    df_grouped = df.groupby("order_date")["predicted_total"].sum().reset_index()
    plt.plot(df_grouped["order_date"], df_grouped["predicted_total"], marker="o", label=f"{horizon} jours")
plt.title("Prévisions globales du chiffre d'affaires")
plt.xlabel("Date")
plt.ylabel("CA prédit (€)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.6)
global_plot = os.path.join(plots_dir, "forecast_global.png")
os.makedirs(plots_dir, exist_ok=True)
plt.savefig(global_plot, dpi=150, bbox_inches="tight")
plt.close()

# === 4. Générer le PDF ===
output_pdf = os.path.join(forecast_dir, "rapport_previsions.pdf")
doc = SimpleDocTemplate(output_pdf, pagesize=A4)
styles = getSampleStyleSheet()
elements = []

elements.append(Paragraph("📊 Rapport de prévisions des ventes", styles["Title"]))
elements.append(Spacer(1, 20))

# Résumé texte
for txt in summary_texts:
    elements.append(Paragraph(txt, styles["Normal"]))
    elements.append(Spacer(1, 10))

elements.append(Spacer(1, 20))

# Ajouter les graphiques PNG
if os.path.exists(global_plot):
    elements.append(Paragraph("Prévisions globales (tous horizons)", styles["Heading2"]))
    elements.append(Image(global_plot, width=500, height=300))
    elements.append(Spacer(1, 20))

for horizon in ["7", "15", "30"]:
    plot_file = os.path.join(plots_dir, f"forecast_{horizon}d.png")
    if os.path.exists(plot_file):
        elements.append(Paragraph(f"Prévisions détaillées ({horizon} jours)", styles["Heading2"]))
        elements.append(Image(plot_file, width=500, height=300))
        elements.append(Spacer(1, 20))

# Sauvegarder
doc.build(elements)
print(f"✅ Rapport PDF généré : {output_pdf}")
