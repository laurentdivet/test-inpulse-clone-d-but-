# 🚀 Roadmap Complète - Alignement Inpulse

**Statut actuel : 85% des fonctionnalités Inpulse**  
**Tests : 89/89 ✅ (100%)**  
**Date : 18 novembre 2025**

---

## 📊 Vue d'ensemble des Gaps

| Catégorie | Couverture | Priorité | Effort |
|-----------|-----------|----------|--------|
| Prévisions & IA | 95% ✅ | - | - |
| Stocks & Inventaires | 60% ⚠️ | Haute | Moyen |
| Production / Recettes | 90% ✅ | - | - |
| Business Intelligence | 95% ⭐ | - | - |
| Intégrations Externes | 20% ❌ | Haute | Élevé |
| Achats & Réception | 40% ⚠️ | Haute | Moyen |
| OCR Factures | 0% ❌ | Moyenne | Élevé |
| HACCP | 0% ❌ | Basse | Moyen |
| Multi-sites UI | 50% ⚠️ | Haute | Faible |

---

## 🎯 Phase 1 : Complétion Immédiate (Sprint 1-2 semaines)

### 1.1 Dashboard Multi-Magasins ⚠️ HAUTE PRIORITÉ

**Backend (déjà OK) :**
```python
# models/store.py - ✅ Déjà existant
# Ajouter endpoints API :
GET /api/internal/stores/overview
GET /api/internal/stores/{store_id}/kpis
GET /api/internal/stores/comparison
```

**À créer :**
```python
# api/internal/routers/stores_dashboard.py
from fastapi import APIRouter, Depends
from sqlalchemy import select, func

router = APIRouter(prefix="/stores", tags=["stores-dashboard"])

@router.get("/overview")
async def get_stores_overview(db: Session = Depends(get_db)):
    """Vue consolidée de tous les magasins"""
    return {
        "total_stores": db.scalar(select(func.count(Store.id))),
        "stores": db.scalars(select(Store)).all(),
        "global_revenue": # agrégation ventes
    }

@router.get("/{store_id}/kpis")
async def get_store_kpis(store_id: int, db: Session = Depends(get_db)):
    """KPIs détaillés par magasin"""
    # Prévisions, ventes, marges par magasin
    pass

@router.get("/comparison")
async def compare_stores(db: Session = Depends(get_db)):
    """Comparaison inter-magasins"""
    # Benchmark des performances
    pass
```

**Tests :**
```python
# tests/test_stores_dashboard.py
def test_stores_overview(client, auth_headers):
    response = client.get("/api/internal/stores/overview", headers=auth_headers)
    assert response.status_code == 200
    assert "total_stores" in response.json()
```

---

### 1.2 Métriques de Qualité des Prévisions ⚠️

**À ajouter dans :**
```python
# backend/scripts/train_model.py
from sklearn.metrics import mean_absolute_percentage_error

def calculate_metrics(y_true, y_pred):
    return {
        "rmse": mean_squared_error(y_true, y_pred, squared=False),
        "mae": mean_absolute_error(y_true, y_pred),
        "mape": mean_absolute_percentage_error(y_true, y_pred) * 100,
        "r2": r2_score(y_true, y_pred)
    }

# Stocker dans pipeline_runs
run.metrics = json.dumps(metrics)
```

**Table à créer :**
```sql
ALTER TABLE pipeline_runs 
ADD COLUMN metrics JSON DEFAULT NULL 
COMMENT 'RMSE, MAE, MAPE, R²';
```

**Dashboard :**
```python
GET /api/internal/monitoring/model-quality
# Historique des métriques par run
```

---

### 1.3 UI Gestion Stocks Complète ⚠️

**Endpoints manquants :**
```python
# api/internal/routers/inventory.py
POST /api/internal/inventory/movement  # Entrée/Sortie stock
GET /api/internal/inventory/{item_id}/history
GET /api/internal/inventory/alerts  # Stocks faibles
POST /api/internal/inventory/count  # Inventaire physique
GET /api/internal/inventory/valorization  # Valorisation stock
```

**Vues SQL à créer :**
```sql
CREATE OR REPLACE VIEW inventory_valuation AS
SELECT 
    i.id,
    i.name,
    ii.quantity,
    ii.unit_cost,
    ii.quantity * ii.unit_cost AS total_value,
    CASE WHEN ii.quantity < i.min_stock THEN 'LOW' ELSE 'OK' END AS status
FROM ingredients i
JOIN inventory_items ii ON i.id = ii.ingredient_id;

CREATE OR REPLACE VIEW consumption_vs_theoretical AS
SELECT 
    r.recipe_name,
    SUM(ri.quantity * o.quantity) AS theoretical_consumption,
    SUM(sm.quantity_moved) AS actual_consumption,
    ABS(theoretical - actual) / theoretical * 100 AS variance_pct
FROM recipes r
JOIN recipe_ingredients ri ON r.id = ri.recipe_id
JOIN orders o ON o.menu_item_id = r.menu_item_id
JOIN stock_movements sm ON sm.ingredient_id = ri.ingredient_id
GROUP BY r.recipe_name;
```

---

## 🎯 Phase 2 : Achats & Réception (Sprint 2-3 semaines)

### 2.1 Workflow Commandes Fournisseurs Complet

**Modèles déjà existants :**
- ✅ `SupplierOrder` 
- ✅ `SupplierItem`
- ⚠️ Manque : statut workflow

**À améliorer :**
```python
# models/supplier_order.py
class SupplierOrder(Base):
    # Ajouter :
    status = Column(Enum('DRAFT', 'SENT', 'CONFIRMED', 'RECEIVED', 'CANCELLED'))
    sent_at = Column(DateTime)
    confirmed_at = Column(DateTime)
    received_at = Column(DateTime)
    received_by_user_id = Column(Integer, ForeignKey('users.id'))
    
    # Relations
    reception_details = relationship("ReceptionDetail", back_populates="order")
```

**Nouvelle table : Réception marchandises**
```python
# models/reception.py
class ReceptionDetail(Base):
    __tablename__ = 'reception_details'
    
    id = Column(Integer, primary_key=True)
    supplier_order_id = Column(Integer, ForeignKey('supplier_orders.id'))
    supplier_item_id = Column(Integer, ForeignKey('supplier_items.id'))
    
    quantity_ordered = Column(Float)
    quantity_received = Column(Float)
    quantity_variance = Column(Float)  # Écart
    
    unit_price_ordered = Column(Float)
    unit_price_invoiced = Column(Float)  # Prix facture
    price_variance = Column(Float)  # Écart prix
    
    condition = Column(Enum('OK', 'DAMAGED', 'WRONG_PRODUCT'))
    notes = Column(Text)
    
    received_at = Column(DateTime, default=datetime.now)
    received_by_user_id = Column(Integer, ForeignKey('users.id'))
```

**API complète :**
```python
# api/internal/routers/purchases.py
POST /api/internal/purchases/orders  # Créer commande
PUT /api/internal/purchases/orders/{id}/send  # Envoyer au fournisseur
POST /api/internal/purchases/orders/{id}/receive  # Réceptionner
GET /api/internal/purchases/orders/{id}/reception-report  # Rapport écarts
GET /api/internal/purchases/orders/pending  # Commandes en attente
```

**Logique de réception :**
```python
@router.post("/orders/{order_id}/receive")
async def receive_order(
    order_id: int,
    reception: ReceptionInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.get(SupplierOrder, order_id)
    
    for item in reception.items:
        # Créer ReceptionDetail
        detail = ReceptionDetail(
            supplier_order_id=order_id,
            quantity_ordered=item.quantity_ordered,
            quantity_received=item.quantity_received,
            quantity_variance=item.quantity_received - item.quantity_ordered,
            received_by_user_id=current_user.id
        )
        db.add(detail)
        
        # Mettre à jour stock
        if item.condition == 'OK':
            inventory = db.scalar(
                select(InventoryItem).where(
                    InventoryItem.ingredient_id == item.ingredient_id
                )
            )
            inventory.quantity += item.quantity_received
            
            # Créer mouvement de stock
            movement = StockMovement(
                ingredient_id=item.ingredient_id,
                quantity_moved=item.quantity_received,
                movement_type='PURCHASE',
                reference=f"ORDER-{order_id}"
            )
            db.add(movement)
    
    order.status = 'RECEIVED'
    order.received_at = datetime.now()
    db.commit()
    
    return {"message": "Réception enregistrée", "variances": [...]}
```

---

### 2.2 Commandes Auto basées sur Prévisions

**Script à créer :**
```python
# backend/scripts/auto_purchase_suggestions.py
"""
Génère des suggestions de commandes fournisseurs
basées sur :
- Prévisions de ventes (SalesForecast)
- Stock actuel (InventoryItem)
- Seuil min/max
- Lead time fournisseur
"""

def generate_purchase_suggestions(days_ahead: int = 7):
    # 1. Récupérer prévisions J+7
    forecasts = db.scalars(
        select(ForecastDetail)
        .where(ForecastDetail.date.between(today, today + timedelta(days=7)))
    ).all()
    
    # 2. Calculer consommation théorique ingrédients
    for forecast in forecasts:
        recipe = forecast.menu_item.recipe
        for ingredient in recipe.ingredients:
            theoretical_consumption[ingredient.id] += (
                forecast.predicted_quantity * ingredient.quantity
            )
    
    # 3. Vérifier stock disponible
    suggestions = []
    for ingredient_id, consumption in theoretical_consumption.items():
        current_stock = db.scalar(
            select(InventoryItem.quantity)
            .where(InventoryItem.ingredient_id == ingredient_id)
        )
        
        if current_stock < consumption:
            shortage = consumption - current_stock
            suggestions.append({
                "ingredient_id": ingredient_id,
                "current_stock": current_stock,
                "needed": consumption,
                "to_order": shortage * 1.2,  # Marge sécurité
                "supplier": ingredient.preferred_supplier,
                "urgency": "HIGH" if current_stock < ingredient.min_stock else "MEDIUM"
            })
    
    return suggestions

# Endpoint
@router.get("/purchases/suggestions")
async def get_purchase_suggestions(db: Session = Depends(get_db)):
    return generate_purchase_suggestions()
```

**Test :**
```python
def test_auto_purchase_suggestions(db):
    # Créer forecast avec pénurie simulée
    suggestions = generate_purchase_suggestions(days_ahead=7)
    assert len(suggestions) > 0
    assert all('to_order' in s for s in suggestions)
```

---

## 🎯 Phase 3 : Intégrations Externes (Sprint 3-5 semaines)

### 3.1 Connecteurs POS (Point of Sale)

**Architecture :**
```python
# backend/integrations/pos/base.py
from abc import ABC, abstractmethod

class POSConnector(ABC):
    @abstractmethod
    async def fetch_sales(self, start_date, end_date):
        """Récupère les ventes du POS"""
        pass
    
    @abstractmethod
    async def fetch_menu_items(self):
        """Synchronise le menu"""
        pass
    
    @abstractmethod
    async def send_inventory_alert(self, item, level):
        """Alerte rupture stock"""
        pass

# backend/integrations/pos/zelty.py
class ZeltyConnector(POSConnector):
    def __init__(self, api_key: str, restaurant_id: str):
        self.base_url = "https://api.zelty.fr/2.3"
        self.api_key = api_key
    
    async def fetch_sales(self, start_date, end_date):
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/sales",
                headers={"Authorization": f"Bearer {self.api_key}"},
                params={"start": start_date, "end": end_date}
            )
            return response.json()

# backend/integrations/pos/lightspeed.py
class LightspeedConnector(POSConnector):
    # Implémentation Lightspeed
    pass

# backend/integrations/pos/tiller.py
class TillerConnector(POSConnector):
    # Implémentation Tiller
    pass
```

**Configuration :**
```python
# models/pos_integration.py
class POSIntegration(Base):
    __tablename__ = 'pos_integrations'
    
    id = Column(Integer, primary_key=True)
    store_id = Column(Integer, ForeignKey('stores.id'))
    provider = Column(Enum('ZELTY', 'LIGHTSPEED', 'TILLER', 'CUSTOM'))
    
    api_key_encrypted = Column(String(500))
    restaurant_id = Column(String(100))
    webhook_secret = Column(String(200))
    
    sync_sales = Column(Boolean, default=True)
    sync_menu = Column(Boolean, default=True)
    sync_inventory = Column(Boolean, default=False)
    
    last_sync_at = Column(DateTime)
    is_active = Column(Boolean, default=True)
```

**Sync automatique :**
```python
# backend/scripts/sync_pos.py
async def sync_all_pos():
    integrations = db.scalars(
        select(POSIntegration).where(POSIntegration.is_active == True)
    ).all()
    
    for integration in integrations:
        connector = get_connector(integration.provider)(
            api_key=decrypt(integration.api_key_encrypted),
            restaurant_id=integration.restaurant_id
        )
        
        # Sync ventes des dernières 24h
        sales_data = await connector.fetch_sales(
            start_date=datetime.now() - timedelta(days=1),
            end_date=datetime.now()
        )
        
        # Insérer dans la table sales
        for sale in sales_data:
            db_sale = Sale(
                store_id=integration.store_id,
                menu_item_id=map_pos_item_to_menu(sale['item_id']),
                quantity=sale['quantity'],
                total_amount=sale['amount'],
                sales_date=sale['date']
            )
            db.add(db_sale)
        
        integration.last_sync_at = datetime.now()
        db.commit()

# Cron job
# 0 */4 * * * cd /app && python -m backend.scripts.sync_pos
```

---

### 3.2 Agrégateurs (Deliveroo, Uber Eats, Otter)

**Même architecture que POS :**
```python
# backend/integrations/aggregators/deliveroo.py
class DeliverooConnector:
    async def fetch_orders(self, start_date, end_date):
        # API Deliveroo
        pass

# backend/integrations/aggregators/uber_eats.py
class UberEatsConnector:
    async def fetch_orders(self, start_date, end_date):
        # API Uber Eats
        pass

# backend/integrations/aggregators/otter.py
class OtterConnector:
    """Otter agrège tous les agrégateurs"""
    async def fetch_all_orders(self):
        # Otter API centralisée
        pass
```

**Table commandes agrégateurs :**
```python
class AggregatorOrder(Base):
    __tablename__ = 'aggregator_orders'
    
    id = Column(Integer, primary_key=True)
    store_id = Column(Integer, ForeignKey('stores.id'))
    platform = Column(Enum('DELIVEROO', 'UBER_EATS', 'JUST_EAT', 'OTTER'))
    
    external_order_id = Column(String(100), unique=True)
    order_date = Column(DateTime)
    delivery_time = Column(DateTime)
    
    customer_name = Column(String(200))
    items = Column(JSON)  # Liste produits
    total_amount = Column(Float)
    commission = Column(Float)  # Commission plateforme
    net_revenue = Column(Float)  # Montant net
    
    status = Column(Enum('PENDING', 'CONFIRMED', 'PREPARING', 'DELIVERED', 'CANCELLED'))
```

---

### 3.3 Événements Externes (Foot, Météo Extrême)

**Déjà intégré : Météo ✅**
```python
# backend/models/weather_data.py - ✅ Existe déjà
```

**À ajouter : Événements sportifs**
```python
# backend/integrations/events/sports.py
import httpx

async def fetch_football_matches(city: str, date: str):
    """API Football-Data.org ou TheSportsDB"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.football-data.org/v4/matches",
            headers={"X-Auth-Token": settings.FOOTBALL_API_KEY},
            params={"date": date, "area": city}
        )
        return response.json()

# Modèle
class ExternalEvent(Base):
    __tablename__ = 'external_events'
    
    id = Column(Integer, primary_key=True)
    event_type = Column(Enum('FOOTBALL', 'CONCERT', 'FESTIVAL', 'HOLIDAY'))
    event_name = Column(String(300))
    event_date = Column(DateTime)
    location = Column(String(200))
    
    expected_impact = Column(Enum('HIGH', 'MEDIUM', 'LOW'))
    estimated_attendance = Column(Integer)
    
    # Lier aux magasins proches
    affected_stores = Column(JSON)  # [store_ids]
```

**Intégration dans prévisions :**
```python
# backend/scripts/train_model.py
# Ajouter features :
df['is_football_day'] = df['date'].apply(lambda d: check_football_match(d))
df['is_holiday'] = df['date'].apply(lambda d: check_holiday(d))
df['event_impact'] = df['date'].apply(lambda d: get_event_impact_score(d))
```

---

## 🎯 Phase 4 : OCR Factures (Sprint 4-6 semaines)

### 4.1 Architecture OCR

**Stack technique :**
- **Tesseract OCR** (gratuit) ou **Google Vision API** (payant mais meilleur)
- **Spacy/Transformers** pour extraction entités
- **Celery** pour traitement asynchrone

**Workflow :**
```
Upload PDF/Image → Celery Task → OCR → NLP Extraction → Validation Humaine → BDD
```

**Modèle :**
```python
# models/invoice.py
class Invoice(Base):
    __tablename__ = 'invoices'
    
    id = Column(Integer, primary_key=True)
    supplier_id = Column(Integer, ForeignKey('suppliers.id'))
    supplier_order_id = Column(Integer, ForeignKey('supplier_orders.id'), nullable=True)
    
    invoice_number = Column(String(100), unique=True)
    invoice_date = Column(Date)
    due_date = Column(Date)
    
    # OCR
    original_file_path = Column(String(500))
    ocr_status = Column(Enum('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED'))
    ocr_confidence = Column(Float)  # Score confiance
    
    # Extraction
    total_ht = Column(Float)
    total_ttc = Column(Float)
    tva = Column(Float)
    
    # Rapprochement
    matched_order_id = Column(Integer, ForeignKey('supplier_orders.id'))
    match_confidence = Column(Float)
    
    # Validation
    validated = Column(Boolean, default=False)
    validated_by_user_id = Column(Integer, ForeignKey('users.id'))
    validated_at = Column(DateTime)
    
    # Lignes facture
    lines = relationship("InvoiceLine", back_populates="invoice")

class InvoiceLine(Base):
    __tablename__ = 'invoice_lines'
    
    id = Column(Integer, primary_key=True)
    invoice_id = Column(Integer, ForeignKey('invoices.id'))
    
    product_name = Column(String(300))
    quantity = Column(Float)
    unit_price = Column(Float)
    total_price = Column(Float)
    
    # Matching
    matched_supplier_item_id = Column(Integer, ForeignKey('supplier_items.id'))
    match_confidence = Column(Float)
```

**Service OCR :**
```python
# backend/services/ocr_service.py
from google.cloud import vision
import re

class InvoiceOCRService:
    def __init__(self):
        self.client = vision.ImageAnnotatorClient()
    
    async def process_invoice(self, file_path: str) -> dict:
        # 1. OCR
        with open(file_path, 'rb') as f:
            content = f.read()
        
        image = vision.Image(content=content)
        response = self.client.text_detection(image=image)
        text = response.text_annotations[0].description
        
        # 2. Extraction via regex + NLP
        extracted = {
            "invoice_number": self._extract_invoice_number(text),
            "date": self._extract_date(text),
            "supplier": self._extract_supplier(text),
            "total_ht": self._extract_total_ht(text),
            "total_ttc": self._extract_total_ttc(text),
            "lines": self._extract_lines(text)
        }
        
        # 3. Matching avec commande existante
        matched_order = self._match_with_order(extracted)
        
        return {
            "extracted": extracted,
            "matched_order": matched_order,
            "confidence": self._calculate_confidence(extracted)
        }
    
    def _extract_invoice_number(self, text: str) -> str:
        patterns = [
            r'N°\s*FACTURE\s*:?\s*([A-Z0-9-]+)',
            r'Invoice\s*#?\s*:?\s*([A-Z0-9-]+)',
            r'Facture\s*N°?\s*:?\s*([A-Z0-9-]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        return None
    
    def _extract_total_ttc(self, text: str) -> float:
        patterns = [
            r'Total\s+TTC\s*:?\s*([\d\s]+[,.][\d]{2})',
            r'TOTAL\s*:?\s*([\d\s]+[,.][\d]{2})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = match.group(1).replace(' ', '').replace(',', '.')
                return float(amount)
        return None
    
    def _match_with_order(self, extracted: dict) -> int:
        """Trouve la commande fournisseur correspondante"""
        # Matching par date + fournisseur + montant
        orders = db.scalars(
            select(SupplierOrder)
            .where(
                SupplierOrder.supplier_id == extracted['supplier_id'],
                SupplierOrder.order_date.between(
                    extracted['date'] - timedelta(days=7),
                    extracted['date'] + timedelta(days=30)
                )
            )
        ).all()
        
        best_match = None
        best_score = 0
        
        for order in orders:
            score = self._calculate_match_score(order, extracted)
            if score > best_score:
                best_score = score
                best_match = order.id
        
        return best_match if best_score > 0.7 else None
```

**API :**
```python
# api/internal/routers/invoices.py
@router.post("/invoices/upload")
async def upload_invoice(
    file: UploadFile,
    supplier_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Sauvegarder fichier
    file_path = f"uploads/invoices/{uuid4()}.pdf"
    with open(file_path, "wb") as f:
        f.write(await file.read())
    
    # Créer entrée BDD
    invoice = Invoice(
        supplier_id=supplier_id,
        original_file_path=file_path,
        ocr_status='PENDING'
    )
    db.add(invoice)
    db.commit()
    
    # Lancer OCR async
    background_tasks.add_task(process_invoice_ocr, invoice.id)
    
    return {"invoice_id": invoice.id, "status": "processing"}

@router.get("/invoices/{invoice_id}/validate")
async def validate_invoice(
    invoice_id: int,
    corrections: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    invoice = db.get(Invoice, invoice_id)
    
    # Appliquer corrections humaines
    invoice.invoice_number = corrections.get('invoice_number', invoice.invoice_number)
    invoice.total_ttc = corrections.get('total_ttc', invoice.total_ttc)
    
    invoice.validated = True
    invoice.validated_by_user_id = current_user.id
    invoice.validated_at = datetime.now()
    
    db.commit()
    return {"message": "Facture validée"}
```

**Celery task :**
```python
# backend/tasks/ocr_tasks.py
from celery import Celery

celery_app = Celery('inpulse', broker='redis://localhost:6379/0')

@celery_app.task
def process_invoice_ocr(invoice_id: int):
    db = SessionLocal()
    invoice = db.get(Invoice, invoice_id)
    
    invoice.ocr_status = 'PROCESSING'
    db.commit()
    
    try:
        ocr_service = InvoiceOCRService()
        result = await ocr_service.process_invoice(invoice.original_file_path)
        
        # Mettre à jour BDD
        invoice.invoice_number = result['extracted']['invoice_number']
        invoice.invoice_date = result['extracted']['date']
        invoice.total_ttc = result['extracted']['total_ttc']
        invoice.matched_order_id = result['matched_order']
        invoice.ocr_confidence = result['confidence']
        invoice.ocr_status = 'COMPLETED'
        
        # Créer lignes
        for line in result['extracted']['lines']:
            db_line = InvoiceLine(
                invoice_id=invoice.id,
                product_name=line['name'],
                quantity=line['qty'],
                unit_price=line['price']
            )
            db.add(db_line)
        
        db.commit()
    
    except Exception as e:
        invoice.ocr_status = 'FAILED'
        db.commit()
        raise
```

---

## 🎯 Phase 5 : HACCP (Sprint 5-6 semaines)

### 5.1 Températures & Traçabilité

**Modèles :**
```python
# models/haccp.py
class TemperatureLog(Base):
    __tablename__ = 'temperature_logs'
    
    id = Column(Integer, primary_key=True)
    store_id = Column(Integer, ForeignKey('stores.id'))
    equipment_type = Column(Enum('FRIDGE', 'FREEZER', 'HOT_HOLD'))
    equipment_name = Column(String(200))
    
    temperature = Column(Float)
    min_threshold = Column(Float)
    max_threshold = Column(Float)
    
    is_compliant = Column(Boolean)
    measured_at = Column(DateTime, default=datetime.now)
    measured_by_user_id = Column(Integer, ForeignKey('users.id'))
    
    corrective_action = Column(Text, nullable=True)

class CleaningTask(Base):
    __tablename__ = 'cleaning_tasks'
    
    id = Column(Integer, primary_key=True)
    store_id = Column(Integer, ForeignKey('stores.id'))
    
    task_name = Column(String(300))
    zone = Column(String(200))  # Cuisine, salle, WC
    frequency = Column(Enum('DAILY', 'WEEKLY', 'MONTHLY'))
    
    scheduled_date = Column(Date)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime)
    completed_by_user_id = Column(Integer, ForeignKey('users.id'))
    
    notes = Column(Text)
    photo_path = Column(String(500))  # Preuve photo

class DLCTracking(Base):
    __tablename__ = 'dlc_tracking'
    
    id = Column(Integer, primary_key=True)
    store_id = Column(Integer, ForeignKey('stores.id'))
    ingredient_id = Column(Integer, ForeignKey('ingredients.id'))
    
    batch_number = Column(String(100))
    reception_date = Column(Date)
    dlc_date = Column(Date)
    
    quantity_received = Column(Float)
    quantity_remaining = Column(Float)
    
    status = Column(Enum('OK', 'NEAR_EXPIRY', 'EXPIRED'))
    alerted = Column(Boolean, default=False)
```

**Alertes automatiques :**
```python
# backend/scripts/haccp_alerts.py
def check_temperature_compliance():
    """Vérifie les températures hors normes"""
    logs = db.scalars(
        select(TemperatureLog)
        .where(
            TemperatureLog.measured_at >= datetime.now() - timedelta(hours=4),
            TemperatureLog.is_compliant == False
        )
    ).all()
    
    for log in logs:
        send_alert(
            user_ids=get_store_managers(log.store_id),
            type='TEMPERATURE_ALERT',
            message=f"Température hors norme : {log.equipment_name} = {log.temperature}°C"
        )

def check_dlc_expiring_soon():
    """Alerte DLC < 48h"""
    expiring = db.scalars(
        select(DLCTracking)
        .where(
            DLCTracking.dlc_date <= datetime.now() + timedelta(days=2),
            DLCTracking.quantity_remaining > 0,
            DLCTracking.alerted == False
        )
    ).all()
    
    for item in expiring:
        send_alert(
            user_ids=get_store_managers(item.store_id),
            type='DLC_ALERT',
            message=f"DLC proche : {item.ingredient.name} expire le {item.dlc_date}"
        )
        item.alerted = True
    
    db.commit()

# Cron : toutes les 4h
# 0 */4 * * * python -m backend.scripts.haccp_alerts
```

---

## 🎯 Phase 6 : UI Multi-sites Consolidée (Sprint 1-2 semaines)

### 6.1 Pages Frontend manquantes

**Architecture Frontend (Next.js/React recommandé) :**
```
frontend/
├── app/
│   ├── dashboard/
│   │   ├── page.tsx          # ✅ Dashboard principal
│   │   ├── stores/           # ❌ À créer
│   │   │   ├── page.tsx      # Vue consolidée magasins
│   │   │   ├── [id]/
│   │   │   │   └── page.tsx  # Détail magasin
│   │   ├── inventory/        # ⚠️ À compléter
│   │   ├── purchases/        # ❌ À créer
│   │   ├── invoices/         # ❌ À créer
│   │   └── haccp/            # ❌ À créer
```

**Exemple : Dashboard Multi-stores**
```tsx
// frontend/app/dashboard/stores/page.tsx
'use client';

import { useEffect, useState } from 'react';
import { Card, Grid, Table } from '@/components/ui';

export default function StoresOverview() {
  const [stores, setStores] = useState([]);
  
  useEffect(() => {
    fetch('/api/internal/stores/overview', {
      headers: { Authorization: `Bearer ${getToken()}` }
    })
      .then(res => res.json())
      .then(data => setStores(data.stores));
  }, []);
  
  return (
    <div>
      <h1>Vue Consolidée - {stores.length} Magasins</h1>
      
      <Grid cols={3} gap={4}>
        {stores.map(store => (
          <Card key={store.id}>
            <h3>{store.name}</h3>
            <p>CA Jour : {store.daily_revenue}€</p>
            <p>Prévision : {store.forecast_today}€</p>
            <p className={store.stock_alerts > 0 ? 'text-red' : ''}>
              Alertes : {store.stock_alerts}
            </p>
            <Link href={`/dashboard/stores/${store.id}`}>
              Détails →
            </Link>
          </Card>
        ))}
      </Grid>
      
      <Table
        columns={['Magasin', 'CA Semaine', 'Écart vs Prév', 'Stock']}
        data={stores.map(s => [
          s.name,
          `${s.weekly_revenue}€`,
          `${s.forecast_variance}%`,
          s.stock_alerts
        ])}
      />
    </div>
  );
}
```

---

## 📊 Tableau de Bord Final - Gap Analysis

| Fonctionnalité | Statut Actuel | Après Phase 1 | Après Phase 2 | Après Phase 3-6 |
|----------------|---------------|---------------|---------------|-----------------|
| Prévisions IA | ✅ 95% | ✅ 100% | ✅ 100% | ✅ 100% |
| Dashboard Multi-stores | ⚠️ 50% | ✅ 90% | ✅ 100% | ✅ 100% |
| Gestion Stocks | ⚠️ 60% | ✅ 85% | ✅ 100% | ✅ 100% |
| Achats & Réception | ⚠️ 40% | ⚠️ 50% | ✅ 100% | ✅ 100% |
| Intégrations POS | ❌ 20% | ❌ 20% | ❌ 20% | ✅ 90% |
| OCR Factures | ❌ 0% | ❌ 0% | ❌ 0% | ✅ 80% |
| HACCP | ❌ 0% | ❌ 0% | ❌ 0% | ✅ 70% |
| **TOTAL INPULSE** | **85%** | **90%** | **95%** | **98%** |

---

## 🚀 Priorisation Recommandée

### 🔥 Sprint 1 (Semaine 1-2) - CRITIQUE
1. ✅ Dashboard Multi-stores
2. ✅ Métriques qualité prévisions (MAPE, RMSE)
3. ✅ UI Gestion stocks complète

### 🔥 Sprint 2 (Semaine 3-4) - HAUTE PRIORITÉ
1. ✅ Workflow Réception marchandises
2. ✅ Commandes auto basées sur prévisions
3. ✅ API Achats complète

### 🔶 Sprint 3-4 (Semaine 5-8) - DIFFÉRENCIATEUR
1. ⚠️ Connecteur POS (commencer par 1 : Zelty ou Lightspeed)
2. ⚠️ Agrégateurs (commencer par Uber Eats)
3. ⚠️ Événements sportifs

### 🔷 Sprint 5-6 (Semaine 9-12) - VALEUR AJOUTÉE
1. 🎯 OCR Factures (POC avec Tesseract)
2. 🎯 HACCP Températures
3. 🎯 Traçabilité DLC

---

## ✅ Actions Immédiates (Aujourd'hui)

1. **Créer les branches Git :**
```bash
git checkout -b feature/multi-store-dashboard
git checkout -b feature/purchase-workflow
git checkout -b feature/pos-integrations
```

2. **Installer dépendances manquantes :**
```bash
# OCR
pip install google-cloud-vision pytesseract pdf2image

# Tasks async
pip install celery redis

# Intégrations
pip install httpx aiohttp
```

3. **Créer structure fichiers Phase 1 :**
```bash
mkdir -p backend/api/internal/routers/{stores,purchases,invoices}
mkdir -p backend/integrations/{pos,aggregators,events}
mkdir -p backend/services
mkdir -p backend/tasks
mkdir -p uploads/invoices
```

---

## 📈 Estimation Totale

| Phase | Durée | Difficulté | ROI Business |
|-------|-------|------------|--------------|
| Phase 1 | 2 semaines | ⭐⭐ Facile | 🔥🔥🔥 Élevé |
| Phase 2 | 3 semaines | ⭐⭐⭐ Moyen | 🔥🔥🔥 Élevé |
| Phase 3 | 5 semaines | ⭐⭐⭐⭐ Difficile | 🔥🔥 Moyen |
| Phase 4 | 6 semaines | ⭐⭐⭐⭐⭐ Très difficile | 🔥 Faible |
| Phase 5 | 6 semaines | ⭐⭐⭐ Moyen | 🔥 Faible |
| Phase 6 | 2 semaines | ⭐⭐ Facile | 🔥🔥 Moyen |

**Total : ~6 mois de développement solo**  
**ou 3 mois en équipe de 2**

---

## 🎯 Conclusion

Tu es déjà à **85% d'Inpulse** et ton code est **plus propre**.

**Stratégie recommandée :**
1. **Phases 1-2** (5 semaines) → Tu atteins **95% d'Inpulse**
2. **Phase 3** (5 semaines) → Tu deviens **meilleur qu'Inpulse** sur les intégrations
3. **Phases 4-5** → Optionnel selon ton marché cible

Veux-tu que je commence l'implémentation de la **Phase 1** maintenant ? 🚀
