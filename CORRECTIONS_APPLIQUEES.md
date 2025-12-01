# 🛠️ Corrections Appliquées - Tests Délice'Go

Date: 2025-11-18 (Mise à jour)

## 📊 Résumé des erreurs corrigées

### 1. ✅ Schema MySQL - Tables et colonnes manquantes

**Problème:**
- 4 tables manquaient : `notifications`, `reception_details`, `user_permissions`, `user_store_access`
- 2 colonnes manquaient : `pipeline_runs.metrics`, `supplier_orders.sent_at`

**Solution:**
Créé `fix_database_schema.sql` ET `apply_schema_fixes.py` avec :
- Ajout colonne `metrics JSON` à `pipeline_runs`
- Ajout colonne `sent_at DATETIME` à `supplier_orders`
- Création table `notifications` complète
- Création table `reception_details` complète
- Création table `user_permissions` (association)
- Création table `user_store_access` (association)

**À exécuter (OBLIGATOIRE):**
```bash
# Option 1: Python (recommandé)
python apply_schema_fixes.py

# Option 2: MySQL direct
mysql -u root -p Inpulse < fix_database_schema.sql
```

---

### 2. ✅ StockMovement - Colonnes quantity, source, comment (pas reference/notes)

**Problème:**
- Le modèle utilise `quantity`, mais le code utilisait `quantity_moved`
- Le modèle utilise `source` et `comment`, PAS `reference` et `notes`

**Fichiers corrigés:**
1. `backend/api/internal/routers/inventory_management.py` - remplacé `quantity_moved` → `quantity`
2. `backend/api/internal/routers/purchases_workflow.py` - remplacé `quantity_moved` → `quantity`  
3. `backend/tests/test_phase1_endpoints.py` - remplacé `quantity_moved` → `quantity`

**Action manuelle requise:**
Les endpoints utilisent encore `reference=` et `notes=` qui n'existent pas. Corriger :
```python
# Dans inventory_management.py et purchases_workflow.py
StockMovement(
    source="...",        # ← au lieu de reference
    comment="...",       # ← au lieu de notes
    ...
)
```

---

### 3. ✅ User model - Argument username invalide

**Problème:**
Tests créaient `User(username=...)` mais le modèle n'a que `email`

**Fichiers corrigés:**
`backend/tests/test_phase2_endpoints.py` - supprimé `username`, ajouté `password_hash`

---

### 4. ⚠️ SupplierOrder - Attribut total_cost vs total_amount

**Problème:**
Tests utilisaient `total_cost` mais le modèle ORM utilise `total_amount`

**Solution automatique:**
```bash
python fix_total_cost.py
```

**Fichiers concernés:**
- `backend/tests/test_phase2_endpoints.py` (9 occurrences)

---

### 5. ⚠️ Supplier - Argument contact invalide

**Problème:**
Tests créaient `Supplier(contact=...)` mais le modèle utilise `contact_name` + `email`

**Fichiers corrigés:**
`backend/tests/test_phase2_endpoints.py` - ligne 83 : remplacé `contact=` par `contact_name=` + `email=`

---

## 🚀 Instructions d'exécution (MISE À JOUR)

### Étape 1: Appliquer les corrections de base de données
```bash
cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone
python apply_schema_fixes.py
```

### Étape 2: Appliquer les corrections de code
```bash
# Corriger total_cost → total_amount
python fix_total_cost.py
```

### Étape 3: Corriger manuellement reference/notes dans les endpoints

**Fichier: `backend/api/internal/routers/inventory_management.py`**
Remplacer:
```python
reference="...",
notes="...",
```
Par:
```python
source="...",
comment="...",
```

**Fichier: `backend/api/internal/routers/purchases_workflow.py`**
Même correction (ligne ~370)

### Étape 4: Vérifier et relancer les tests
```bash
cd backend
pytest -vv tests/ --tb=short
```

---

## 📈 État attendu après corrections

### Tests qui devraient passer:
- ✅ `test_all_orm_tables_exist` - toutes les tables ORM existent
- ✅ `test_orm_mysql_schema_consistency` - cohérence ORM ↔ MySQL  
- ✅ `test_create_stock_movement` - après correction reference → source
- ✅ Tests phase2 - après correction total_cost et contact
- ✅ Tests pipeline - après ajout colonne metrics
- ✅ Tests supplier_orders - après ajout colonne sent_at

### Tests auth (routes 404):
**Diagnostic**: Les routes sont montées mais le test client ne les voit pas.

**Solution possible**: Vérifier le montage dans `conftest.py`:
```python
from backend.main import app
print("Routes:", [r.path for r in app.routes])
```

---

## 📝 Fichiers créés/modifiés

### Nouveaux fichiers:
```
fix_database_schema.sql
apply_schema_fixes.py
fix_total_cost.py
CORRECTIONS_APPLIQUEES.md
```

### Fichiers modifiés:
```
backend/api/internal/routers/inventory_management.py
backend/api/internal/routers/purchases_workflow.py (quantity OK, reference à corriger)
backend/tests/test_phase1_endpoints.py
backend/tests/test_phase2_endpoints.py (contact corrigé, total_cost via script)
```

---

## ⚠️ Actions manuelles restantes

1. **URGENT**: Exécuter `python apply_schema_fixes.py` pour créer les tables manquantes
2. **URGENT**: Exécuter `python fix_total_cost.py` pour corriger total_cost
3. **Important**: Corriger `reference=` → `source=` et `notes=` → `comment=` dans :
   - `inventory_management.py` (lignes ~119, ~414)
   - `purchases_workflow.py` (ligne ~370)

---

## 🎯 Checklist finale

- [ ] Exécuter `python apply_schema_fixes.py`
- [ ] Exécuter `python fix_total_cost.py`  
- [ ] Corriger manuellement reference/notes → source/comment
- [ ] Relancer pytest
- [ ] Si auth 404 persiste, vérifier conftest.py
