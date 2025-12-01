# 🚀 Guide de Correction Rapide - Délice'Go Tests

## ⚡ Solution Ultra-Rapide (1 commande)

```bash
python apply_all_corrections.py
```

Ce script applique automatiquement :
- ✅ Création des 4 tables manquantes (notifications, reception_details, user_permissions, user_store_access)
- ✅ Ajout des 2 colonnes manquantes (pipeline_runs.metrics, supplier_orders.sent_at)
- ✅ Correction de total_cost → total_amount dans les tests
- ✅ Correction de reference/notes → source/comment dans les endpoints

---

## 📋 Solution Manuelle (étape par étape)

### 1. Base de données (OBLIGATOIRE)
```bash
python apply_schema_fixes.py
# OU
mysql -u root -p Inpulse < fix_database_schema.sql
```

### 2. Corrections de code
```bash
python fix_total_cost.py
python fix_stock_movement_fields.py
```

### 3. Vérification
```bash
cd backend
pytest -vv tests/ --tb=short
```

---

## 📊 Erreurs Corrigées

### Erreurs de base de données :
- ❌ Tables manquantes → ✅ Créées
- ❌ Colonnes manquantes → ✅ Ajoutées

### Erreurs de code :
- ❌ `User(username=...)` → ✅ `User(email=..., password_hash=...)`
- ❌ `Supplier(contact=...)` → ✅ `Supplier(contact_name=..., email=...)`
- ❌ `quantity_moved` → ✅ `quantity`
- ❌ `total_cost` → ✅ `total_amount`
- ❌ `reference=`, `notes=` → ✅ `source=`, `comment=`

---

## 📁 Fichiers Créés

| Fichier | Description |
|---------|-------------|
| `apply_all_corrections.py` | 🎯 Script master (lance tout) |
| `apply_schema_fixes.py` | 🗄️ Corrections MySQL via Python |
| `fix_database_schema.sql` | 🗄️ Corrections MySQL via SQL |
| `fix_total_cost.py` | 🐍 Correction total_cost |
| `fix_stock_movement_fields.py` | 🐍 Correction reference/notes |
| `CORRECTIONS_APPLIQUEES.md` | 📖 Documentation complète |
| `README_CORRECTIONS.md` | 📘 Ce guide |

---

## ⚠️ Notes Importantes

1. **Sauvegarde recommandée** : Faites un backup de votre base MySQL avant d'exécuter les scripts
2. **Idempotence** : Les scripts peuvent être exécutés plusieurs fois sans danger
3. **Tests auth 404** : Si les routes auth retournent toujours 404, vérifier `conftest.py`

---

## 🆘 Support

Pour plus de détails, consultez `CORRECTIONS_APPLIQUEES.md`
