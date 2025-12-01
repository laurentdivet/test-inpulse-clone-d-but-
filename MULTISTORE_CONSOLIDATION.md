# 🏪 CONSOLIDATION GESTION MULTI-MAGASINS

**Date** : 18 novembre 2025  
**Statut** : PARTIEL - Nécessite consolidation

## 📊 État Actuel

### ✅ Ce qui existe

1. **Modèles & Permissions** (COMPLET)
   - `UserStoreAccess` : Table accès utilisateur → magasin
   - `PermissionType.VIEW_ALL_STORES` : Permission tous magasins
   - Fonctions helper : `has_access_to_store()`, `get_accessible_store_ids()`

2. **Middleware Auth** (COMPLET)
   - `filter_stores_by_access()` : Dependency FastAPI retourne store_ids accessibles
   - `require_store_access()` : Vérifie accès à un magasin spécifique

3. **Endpoints avec store_id** (PARTIEL)
   - 17 endpoints acceptent `store_id` en Query parameter
   - Mais **ne vérifient PAS automatiquement l'accès** ⚠️

### ❌ Ce qui manque

**Problème** : Un manager avec accès uniquement aux magasins [1, 2] peut faire :
```bash
GET /api/internal/inventory/alerts?store_id=999
```
Et voir les données du magasin 999 sans vérification !

---

## 🔧 Solution : Consolidation Complète

### Option 1 : Middleware Global (RECOMMANDÉ)

Ajouter un middleware qui intercepte tous les paramètres `store_id` et vérifie automatiquement l'accès.

**backend/middleware/store_access.py** (à créer) :

```python
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from backend.models.user_multisite import has_access_to_store
from backend.middleware.auth import decode_token
from backend.db import SessionLocal

class StoreAccessMiddleware(BaseHTTPMiddleware):
    """
    Middleware global qui vérifie automatiquement l'accès aux magasins
    pour tous les endpoints avec paramètre store_id
    """
    async def dispatch(self, request: Request, call_next):
        # Ignorer routes publiques
        if not request.url.path.startswith("/api/internal/"):
            return await call_next(request)
        
        # Récupérer store_id depuis query params ou path params
        store_id = request.query_params.get("store_id") or request.path_params.get("store_id")
        
        if store_id:
            # Récupérer token Bearer
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                raise HTTPException(status_code=401, detail="Non authentifié")
            
            token = auth_header.split(" ")[1]
            token_data = decode_token(token)
            
            # Vérifier accès magasin
            db = SessionLocal()
            try:
                from backend.models.user import User
                user = db.query(User).filter(User.id == token_data.user_id).first()
                
                if not user or not has_access_to_store(user, int(store_id), db):
                    raise HTTPException(
                        status_code=403, 
                        detail=f"Accès refusé au magasin {store_id}"
                    )
            finally:
                db.close()
        
        return await call_next(request)
```

**Intégration dans main.py** :

```python
from backend.middleware.store_access import StoreAccessMiddleware

app.add_middleware(StoreAccessMiddleware)
```

### Option 2 : Dependency Injection (PRÉCIS)

Utiliser le middleware existant `filter_stores_by_access()` dans chaque endpoint.

**Exemple pour inventory_management.py** :

```python
from backend.middleware.auth import filter_stores_by_access

@router.get("/alerts")
def get_inventory_alerts(
    store_id: Optional[int] = Query(None),
    accessible_stores: Optional[List[int]] = Depends(filter_stores_by_access),
    db: Session = Depends(get_db)
):
    query = db.query(InventoryItem).filter(...)
    
    # Appliquer filtrage magasins
    if accessible_stores is not None:  # None = admin (tous magasins)
        if store_id and store_id not in accessible_stores:
            raise HTTPException(403, detail=f"Accès refusé au magasin {store_id}")
        query = query.filter(InventoryItem.store_id.in_(accessible_stores))
    elif store_id:
        query = query.filter(InventoryItem.store_id == store_id)
    
    return query.all()
```

### Option 3 : Helper Function (SIMPLE)

Créer une fonction réutilisable pour valider et filtrer.

**backend/utils/store_filter.py** (à créer) :

```python
from typing import Optional, List
from sqlalchemy.orm import Query
from fastapi import HTTPException

def apply_store_filter(
    query: Query,
    store_column,
    requested_store_id: Optional[int],
    accessible_store_ids: Optional[List[int]]
) -> Query:
    """
    Applique le filtrage par magasin avec vérification d'accès
    
    Args:
        query: Query SQLAlchemy
        store_column: Colonne store_id du modèle (ex: InventoryItem.store_id)
        requested_store_id: Magasin demandé par l'utilisateur
        accessible_store_ids: Liste magasins accessibles (None = admin)
    
    Returns:
        Query filtrée
    
    Raises:
        HTTPException 403: Si accès refusé
    """
    # Admin (accessible_store_ids = None) → tous magasins
    if accessible_store_ids is None:
        if requested_store_id:
            return query.filter(store_column == requested_store_id)
        return query
    
    # Utilisateur avec accès limité
    if requested_store_id:
        # Vérifier accès au magasin demandé
        if requested_store_id not in accessible_store_ids:
            raise HTTPException(
                status_code=403,
                detail=f"Accès refusé au magasin {requested_store_id}"
            )
        return query.filter(store_column == requested_store_id)
    
    # Pas de magasin spécifique → tous accessibles
    return query.filter(store_column.in_(accessible_store_ids))
```

**Utilisation** :

```python
from backend.utils.store_filter import apply_store_filter
from backend.middleware.auth import filter_stores_by_access

@router.get("/alerts")
def get_inventory_alerts(
    store_id: Optional[int] = Query(None),
    accessible_stores: Optional[List[int]] = Depends(filter_stores_by_access),
    db: Session = Depends(get_db)
):
    query = db.query(InventoryItem).filter(...)
    
    # Appliquer filtrage avec vérification
    query = apply_store_filter(
        query, 
        InventoryItem.store_id, 
        store_id, 
        accessible_stores
    )
    
    return query.all()
```

---

## 📋 Plan d'Action

### Étape 1 : Créer Helper Function ✅

```python
# backend/utils/store_filter.py
```

### Étape 2 : Modifier 17 Endpoints

Appliquer `apply_store_filter()` dans :

**Phase 1** :
- `inventory_management.py` : 3 endpoints
  - `get_inventory_movements()`
  - `get_inventory_alerts()`
  - `export_inventory()`

**Phase 2** :
- `purchases_workflow.py` : 1 endpoint
  - `get_purchase_suggestions()`

**Phase 3** :
- `notifications.py` : 5 endpoints
  - `list_notifications()`
  - `get_notification_stats()`
  - `generate_stock_alerts()`
  - `generate_purchase_alerts()`
  - (autres endpoints notifications)
  
- `reports.py` : 4 endpoints
  - `get_purchase_costs()`
  - `get_price_evolution()`
  - `get_forecast_roi()`
  - `get_order_optimization()`

**Autres** :
- `stores_dashboard.py` : Déjà OK (vérifie via `/stores/{store_id}`)
- `suppliers_dashboard.py` : Pas de store_id direct

### Étape 3 : Tests

Créer `backend/tests/test_store_access.py` :

```python
def test_manager_access_own_store():
    """Manager accède à son magasin"""
    token = login_as_manager()  # Accès magasins [1, 2]
    response = client.get(
        "/api/internal/inventory/alerts?store_id=1",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200

def test_manager_denied_other_store():
    """Manager refusé pour autre magasin"""
    token = login_as_manager()  # Accès magasins [1, 2]
    response = client.get(
        "/api/internal/inventory/alerts?store_id=999",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403
    assert "Accès refusé" in response.json()["detail"]

def test_admin_access_all_stores():
    """Admin accède à tous magasins"""
    token = login_as_admin()
    response = client.get(
        "/api/internal/inventory/alerts?store_id=999",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
```

---

## 🎯 Recommandation

**Utiliser Option 3 (Helper Function)** pour :

✅ **Avantages** :
- Réutilisable facilement
- Code lisible et maintenable
- Vérification explicite par endpoint
- Facile à tester

❌ **Option 1 (Middleware Global)** :
- Trop magique (vérification cachée)
- Difficile à débugger
- Peut créer des faux positifs

❌ **Option 2 (Dependency pure)** :
- Code répétitif dans chaque endpoint
- Logique de vérification dupliquée

---

## ✅ Checklist Consolidation

- [ ] Créer `backend/utils/store_filter.py` avec `apply_store_filter()`
- [ ] Modifier 3 endpoints `inventory_management.py`
- [ ] Modifier 1 endpoint `purchases_workflow.py`
- [ ] Modifier 5 endpoints `notifications.py`
- [ ] Modifier 4 endpoints `reports.py`
- [ ] Créer tests `test_store_access.py`
- [ ] Documenter dans README

---

## 📊 État après Consolidation

**Endpoints sécurisés** : 17/17 (100%)  
**Protection multi-magasins** : COMPLÈTE  
**Tests** : Couverture store access

**Le système sera alors TOTALEMENT consolidé !** ✅
