from datetime import datetime, timedelta

def forecast_sales():
    """
    Fonction de prévision des ventes.
    Retourne une liste de dicts :
    [{ "date": "YYYY-MM-DD", "predicted_sales": float }, ...]
    """

    forecasts = []

    # --- Exemple de prévisions factices ---
    today = datetime.today().date()
    for i in range(7):  # Prévisions sur 7 jours
        forecast_date = today + timedelta(days=i)
        predicted_sales = 100 + i * 10  # juste un exemple

        forecasts.append({
            "date": forecast_date.isoformat(),   # ✅ toujours en string ISO
            "predicted_sales": float(predicted_sales)  # ✅ toujours en float
        })

    return forecasts
