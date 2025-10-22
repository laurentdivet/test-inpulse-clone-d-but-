# 🔮 API Forecasts - Documentation Complète

## Vue d'ensemble

L'API `/api/forecasts` expose les prévisions ML de ventes avec des analytics avancés produit/client.

### Architecture des données

```
PipelineRun (ML execution)
    ↓ génère
SalesForecast (prévisions agrégées)
    ↓ liée à
MenuItem (produits)
    ↓ vendu via
CustomerOrderItem (ventes e-commerce) + OrderItem (ventes internes)
    ↓ dans
CustomerOrder + Order
    ↓ client
Customer
```

---

## 🔌 Endpoints disponibles

### 1️⃣ **GET** `/api/forecasts/`
Liste des prévisions avec filtres avancés.

#### Paramètres (query string)
| Paramètre | Type | Obligatoire | Description |
|-----------|------|-------------|-------------|
| `store_id` | int | Non | Filtrer par magasin |
| `menu_item_id` | int | Non | Filtrer par produit |
| `date_from` | date | Non | Date début (YYYY-MM-DD) |
| `date_to` | date | Non | Date fin (YYYY-MM-DD) |
| `pipeline_run_id` | int | Non | Filtrer par run du pipeline |
| `min_confidence` | float | Non | Confiance minimale (0.0-1.0) |
| `limit` | int | Non | Nombre max de résultats (défaut: 100, max: 1000) |

#### Exemple de requête
```bash
curl "http://localhost:8000/api/forecasts/?store_id=1&date_from=2025-01-01&min_confidence=0.7&limit=50"
```

#### Réponse
```json
[
  {
    "id": 1234,
    "store_id": 1,
    "store_name": "Magasin Paris",
    "menu_item_id": 42,
    "menu_item_name": "Pizza Margherita",
    "pipeline_run_id": 156,
    "date": "2025-01-15",
    "predicted_quantity": 45.8,
    "predicted_revenue": 687.50,
    "confidence": 0.87,
    "confidence_label": "Très élevée",
    "forecast_horizon": 7,
    "days_until_forecast": 5,
    "is_reliable": true,
    "created_at": "2025-01-10T10:30:00",
    "updated_at": "2025-01-10T10:30:00"
  }
]
```

---

### 2️⃣ **GET** `/api/forecasts/vs-actual`
Comparaison prévisions vs ventes réelles (e-commerce + internes).

#### Paramètres
| Paramètre | Type | Obligatoire | Description |
|-----------|------|-------------|-------------|
| `date_from` | date | **Oui** | Date début |
| `date_to` | date | Non | Date fin (défaut: date_from) |
| `menu_item_id` | int | Non | Filtrer par produit |
| `store_id` | int | Non | Filtrer par magasin |

#### Exemple de requête
```bash
curl "http://localhost:8000/api/forecasts/vs-actual?date_from=2025-01-01&date_to=2025-01-31&menu_item_id=42"
```

#### Réponse
```json
[
  {
    "date": "2025-01-15",
    "menu_item_id": 42,
    "menu_item_name": "Pizza Margherita",
    "store_id": 1,
    "store_name": "Magasin Paris",
    
    "predicted_quantity": 45.8,
    "predicted_revenue": 687.50,
    "confidence": 0.87,
    
    "actual_quantity_ecommerce": 38,
    "actual_revenue_ecommerce": 570.00,
    "actual_quantity_internal": 10,
    "actual_revenue_internal": 150.00,
    "actual_quantity_total": 48,
    "actual_revenue_total": 720.00,
    
    "quantity_variance": 2.2,
    "quantity_variance_pct": 4.8,
    "revenue_variance": 32.50,
    "revenue_variance_pct": 4.73,
    
    "pipeline_run_id": 156
  }
]
```

#### Interprétation
- `quantity_variance` > 0 → ventes supérieures aux prévisions ✅
- `quantity_variance` < 0 → ventes inférieures aux prévisions ⚠️
- `quantity_variance_pct` proche de 0 → prévision précise 🎯

---

### 3️⃣ **GET** `/api/forecasts/analytics/product/{menu_item_id}`
Analytics détaillés pour un produit.

#### Paramètres
| Paramètre | Type | Obligatoire | Description |
|-----------|------|-------------|-------------|
| `menu_item_id` | int | **Oui** (path) | ID du produit |
| `days_back` | int | Non | Jours d'historique (défaut: 30, max: 365) |

#### Exemple de requête
```bash
curl "http://localhost:8000/api/forecasts/analytics/product/42?days_back=90"
```

#### Réponse
```json
{
  "menu_item_id": 42,
  "menu_item_name": "Pizza Margherita",
  "category": "Italien",
  
  "total_sales_qty": 1245,
  "total_sales_revenue": 18675.00,
  
  "avg_predicted_qty": 43.2,
  "avg_predicted_revenue": 648.00,
  "avg_confidence": 0.84,
  
  "forecast_accuracy_qty": 94.5,
  "forecast_accuracy_revenue": 93.8,
  
  "top_customers": [
    {
      "customer_id": 789,
      "customer_name": "Jean Dupont",
      "quantity_purchased": 45,
      "total_spent": 675.00
    }
  ],
  
  "peak_days": ["2025-01-12", "2025-01-19", "2025-01-26"],
  "peak_quantity": 67
}
```

#### Cas d'usage
- **Planification des stocks** : utiliser `avg_predicted_qty` × 30 jours
- **Analyse performance ML** : `forecast_accuracy_qty` > 90% = excellent
- **Ciblage marketing** : contacter les `top_customers` pour promotions
- **Optimisation production** : préparer plus de stock les `peak_days`

---

### 4️⃣ **GET** `/api/forecasts/analytics/customer/{customer_id}`
Analytics détaillés pour un client.

#### Paramètres
| Paramètre | Type | Obligatoire | Description |
|-----------|------|-------------|-------------|
| `customer_id` | int | **Oui** (path) | ID du client |

#### Exemple de requête
```bash
curl "http://localhost:8000/api/forecasts/analytics/customer/789"
```

#### Réponse
```json
{
  "customer_id": 789,
  "customer_name": "Jean Dupont",
  "customer_email": "jean.dupont@example.com",
  
  "total_orders": 28,
  "total_items_purchased": 156,
  "total_spent": 2340.50,
  "avg_order_value": 83.59,
  
  "favorite_products": [
    {
      "menu_item_id": 42,
      "menu_item_name": "Pizza Margherita",
      "quantity_purchased": 45,
      "total_spent": 675.00
    }
  ],
  
  "first_order_date": "2024-06-15T10:30:00",
  "last_order_date": "2025-01-18T14:20:00",
  "avg_days_between_orders": 7.8,
  
  "predicted_next_order_date": "2025-01-26",
  "predicted_next_order_value": 83.59
}
```

#### Cas d'usage
- **Programme de fidélité** : récompenser clients avec `total_spent` élevé
- **Recommandations personnalisées** : proposer `favorite_products` similaires
- **Relance automatique** : email 1 jour avant `predicted_next_order_date`
- **Segmentation** : clients avec `avg_days_between_orders` < 10 = VIP

---

### 5️⃣ **GET** `/api/forecasts/pipeline-runs`
Liste des exécutions récentes du pipeline ML.

#### Paramètres
| Paramètre | Type | Obligatoire | Description |
|-----------|------|-------------|-------------|
| `limit` | int | Non | Nombre max de runs (défaut: 10, max: 100) |

#### Exemple de requête
```bash
curl "http://localhost:8000/api/forecasts/pipeline-runs?limit=20"
```

#### Réponse
```json
[
  {
    "id": 156,
    "run_type": "nightly",
    "status": "SUCCESS",
    "triggered_by": "cron",
    "log_path": "/var/log/pipeline/run_156.log",
    "message": "Pipeline completed successfully. Generated 1245 forecasts.",
    "duration_seconds": 342.5,
    "user_id": null,
    "start_time": "2025-01-10T02:00:00",
    "end_time": "2025-01-10T02:05:42",
    "created_at": "2025-01-10T02:00:00",
    "updated_at": "2025-01-10T02:05:42"
  }
]
```

#### Cas d'usage
- **Monitoring** : vérifier `status` = SUCCESS
- **Alerte** : `status` = FAILED → déclencher notification
- **Performance** : `duration_seconds` > 600 → optimiser pipeline
- **Audit** : tracer qui a lancé (`triggered_by`, `user_id`)

---

### 6️⃣ **GET** `/api/forecasts/pipeline-runs/{run_id}/forecasts`
Prévisions générées par un run spécifique.

#### Paramètres
| Paramètre | Type | Obligatoire | Description |
|-----------|------|-------------|-------------|
| `run_id` | int | **Oui** (path) | ID du pipeline run |

#### Exemple de requête
```bash
curl "http://localhost:8000/api/forecasts/pipeline-runs/156/forecasts"
```

#### Réponse
Identique à `/api/forecasts/` mais filtré sur `pipeline_run_id=156`.

#### Cas d'usage
- **Comparaison de modèles** : comparer runs successifs
- **Validation A/B** : tester nouveau modèle vs ancien
- **Rollback** : revenir à un run précédent si nécessaire

---

## 🔧 Intégration dans votre application

### FastAPI (main.py)
```python
from fastapi import FastAPI
from backend.models.routes.forecasts import router as forecasts_router

app = FastAPI()

# Inclure le router
app.include_router(forecasts_router)
```

### Frontend (React/Vue/Angular)
```javascript
// Récupérer prévisions
const forecasts = await fetch('/api/forecasts/?store_id=1&limit=100');
const data = await forecasts.json();

// Comparer prévisions vs réel
const comparison = await fetch('/api/forecasts/vs-actual?date_from=2025-01-01&date_to=2025-01-31');

// Analytics produit
const analytics = await fetch('/api/forecasts/analytics/product/42?days_back=90');
```

### Dashboard (Plotly Dash / Streamlit)
```python
import requests
import pandas as pd

# Récupérer données
response = requests.get('http://localhost:8000/api/forecasts/vs-actual', params={
    'date_from': '2025-01-01',
    'date_to': '2025-01-31'
})
df = pd.DataFrame(response.json())

# Afficher graphique
import plotly.express as px
fig = px.line(df, x='date', y=['predicted_quantity', 'actual_quantity_total'])
```

---

## 📊 Métriques de performance ML

### Indicateurs clés (KPI)

| Métrique | Formule | Valeur cible |
|----------|---------|--------------|
| **Accuracy** | `100 - abs((réel - prévu) / réel × 100)` | > 90% |
| **MAPE** | `mean(abs((réel - prévu) / réel))` | < 10% |
| **Variance** | `réel - prévu` | Proche de 0 |
| **Confidence** | Fournie par le modèle ML | > 0.7 |

### Interprétation

| Accuracy | Qualité | Action |
|----------|---------|--------|
| > 95% | Excellente ✅ | Maintenir le modèle |
| 85-95% | Bonne 👍 | Surveiller évolution |
| 70-85% | Moyenne ⚠️ | Ré-entraîner modèle |
| < 70% | Faible ❌ | Revoir features/données |

---

## 🔐 Sécurité & Permissions

### Authentification recommandée
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

security = HTTPBearer()

@router.get("/", dependencies=[Depends(security)])
async def get_forecasts(...):
    # Protected endpoint
    pass
```

### Rate limiting
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.get("/")
@limiter.limit("100/minute")
async def get_forecasts(...):
    pass
```

---

## 🐛 Résolution de problèmes

### Erreur 404 sur `/api/forecasts/`
```bash
# Vérifier que le router est bien inclus
python -c "from backend.models.routes.forecasts import router; print(router.routes)"
```

### Aucune prévision retournée
```sql
-- Vérifier en base de données
SELECT COUNT(*) FROM sales_forecasts;
SELECT * FROM pipeline_runs ORDER BY created_at DESC LIMIT 1;
```

### Performances lentes
```python
# Ajouter des index
# Voir backend/models/sql/add_missing_forecast_alert_indexes.sql

# Limiter le nombre de résultats
curl "/api/forecasts/?limit=50"

# Utiliser le cache Redis (optionnel)
```

---

## 📚 Ressources complémentaires

- **Modèle SalesForecast** : `backend/models/sales_forecast.py`
- **Modèle PipelineRun** : `backend/models/pipeline_run.py`
- **Modèle CustomerOrderItem** : `backend/models/customer_order_item.py`
- **Schéma SQL** : `backend/models/sql/schema_full_dump.sql`
- **Vues Dashboard** : `backend/models/sql/dashboard_views.sql`

---

## 🎯 Prochaines étapes

1. ✅ Connecter endpoints à frontend
2. ✅ Configurer alertes sur prévisions faibles
3. ✅ Implémenter cache Redis pour performances
4. ✅ Ajouter export CSV/Excel des analytics
5. ✅ Créer dashboards Plotly/Grafana

---

**Version** : v11.0  
**Dernière mise à jour** : 19 octobre 2025  
**Auteur** : Délice'Go Team
