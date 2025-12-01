# 🚀 QUICK START - Authentification JWT

## ⚡ Démarrage Rapide

### 1. Démarrer le Backend

```bash
cd backend
python main.py
```

**Serveur démarre sur:** http://localhost:8000

### 2. Vérifier le Serveur

```bash
curl http://localhost:8000/health
```

**Réponse attendue:**
```json
{"status": "ok", "service": "Délice'Go API", "version": "11.2.0"}
```

---

## 🔑 Test Authentification Complète

### Étape 1: Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@delicego.fr", "password": "SecurePass123!"}'
```

**✅ Copier le `access_token` de la réponse**

### Étape 2: Récupérer Profil

```bash
# Remplacer YOUR_TOKEN par le token obtenu
export TOKEN="YOUR_ACCESS_TOKEN_HERE"

curl -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

### Étape 3: Tester Endpoint Protégé

```bash
curl -X GET http://localhost:8000/api/internal/users \
  -H "Authorization: Bearer $TOKEN"
```

---

## 📊 Interface Interactive

**Swagger UI:** http://localhost:8000/docs

1. Ouvrir dans navigateur
2. Cliquer sur 🔒 "Authorize"
3. Entrer: `Bearer YOUR_ACCESS_TOKEN`
4. Cliquer "Authorize"
5. Tester tous les endpoints !

---

## 👤 Identifiants de Test

```
Email: admin@delicego.fr
Password: SecurePass123!
Rôle: admin
Superuser: ✅
```

---

## 📋 Endpoints Disponibles

| Endpoint | Méthode | Description | Auth |
|----------|---------|-------------|------|
| `/api/auth/login` | POST | Connexion | ❌ |
| `/api/auth/me` | GET | Profil utilisateur | ✅ |
| `/api/auth/verify-token` | POST | Vérifier token | ✅ |
| `/api/auth/refresh` | POST | Rafraîchir token | ❌ |
| `/api/auth/change-password` | POST | Changer mot de passe | ✅ |
| `/api/auth/logout` | POST | Déconnexion | ✅ |

---

## 🛠️ Dépannage Rapide

### Problème: "Token invalide"

**Cause:** Token expiré (> 60 min)  
**Solution:** Refaire un login

### Problème: "User not found"

**Cause:** Utilisateur pas créé  
**Solution:** Exécuter le script de création:

```bash
cd backend
python scripts/create_test_user.py
```

### Problème: Module 'jose' introuvable

**Solution:** Installer les dépendances:

```bash
pip install python-jose[cryptography]
```

---

## 📚 Documentation Complète

- **Guide Tests:** `AUTH_TESTING_GUIDE.md`
- **Documentation Technique:** `AUTH_JWT_IMPLEMENTATION.md`
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## ✅ Checklist de Test

- [ ] Backend démarré sur port 8000
- [ ] `/health` retourne OK
- [ ] Login réussit avec admin@delicego.fr
- [ ] Token JWT reçu (access + refresh)
- [ ] `/api/auth/me` retourne profil utilisateur
- [ ] Swagger UI accessible et fonctionnel
- [ ] Endpoint protégé accessible avec token
- [ ] Erreur 401 sans token (sécurité OK)

---

**🎯 Prêt à tester ! Suivre les étapes ci-dessus.**

**Support:** Voir `AUTH_TESTING_GUIDE.md` pour tests détaillés
