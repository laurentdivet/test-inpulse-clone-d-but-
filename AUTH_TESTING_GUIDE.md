# 🔐 Guide de Test - Système d'Authentification JWT

## 📋 Résumé de l'Implémentation

### ✅ Composants Créés

1. **Middleware Auth** (`backend/middleware/auth.py`) - 450 lignes
   - Génération/validation tokens JWT (access + refresh)
   - Vérification permissions et rôles
   - Rate limiting in-memory
   - Filtrage multi-magasins

2. **Router Auth** (`backend/api/routers/auth.py`) - 7 endpoints
   - POST `/api/auth/login` - Connexion
   - POST `/api/auth/refresh` - Rafraîchir token
   - POST `/api/auth/logout` - Déconnexion
   - GET `/api/auth/me` - Profil utilisateur
   - POST `/api/auth/change-password` - Changer mot de passe
   - POST `/api/auth/verify-token` - Vérifier validité token
   - POST `/api/auth/forgot-password` - Reset password (TODO)

3. **Configuration** (`backend/.env`)
   - SECRET_KEY: `6HYs1dsjZ4oWcGOa7M1IRMQlmOdwWFJ-UhHTAXvruA0`
   - ACCESS_TOKEN_EXPIRE_MINUTES: 60
   - REFRESH_TOKEN_EXPIRE_DAYS: 7

### 👤 Utilisateur de Test

```
Email: admin@delicego.fr
Password: SecurePass123!
Rôle: admin
Superuser: true
ID: 3
```

---

## 🚀 Démarrage du Backend

```bash
cd backend
python main.py
# Ou avec uvicorn directement:
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Le serveur démarre sur **http://localhost:8000**

---

## 🧪 Tests des Endpoints

### 1. Login - Obtenir les Tokens

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@delicego.fr",
    "password": "SecurePass123!"
  }'
```

**Réponse Attendue:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**⚠️ Sauvegarder le `access_token` pour les tests suivants !**

---

### 2. Profil Utilisateur - Récupérer Infos

```bash
# Remplacer YOUR_ACCESS_TOKEN par le token obtenu au login
curl -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Réponse Attendue:**
```json
{
  "id": 3,
  "email": "admin@delicego.fr",
  "full_name": "Admin Test",
  "role": "admin",
  "is_active": true,
  "is_superuser": true,
  "last_login": "2025-11-18T10:30:00"
}
```

---

### 3. Vérifier Token - Valider JWT

```bash
curl -X POST http://localhost:8000/api/auth/verify-token \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Réponse Attendue:**
```json
{
  "valid": true,
  "user_id": 3,
  "email": "admin@delicego.fr",
  "role": "admin"
}
```

---

### 4. Changer Mot de Passe

```bash
curl -X POST http://localhost:8000/api/auth/change-password \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "old_password": "SecurePass123!",
    "new_password": "NewSecurePass456!"
  }'
```

**Réponse Attendue:** HTTP 204 No Content

---

### 5. Refresh Token - Obtenir Nouveau Access Token

```bash
# Remplacer YOUR_REFRESH_TOKEN par le refresh_token du login
curl -X POST http://localhost:8000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "YOUR_REFRESH_TOKEN"
  }'
```

**Réponse Attendue:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

### 6. Logout - Déconnexion

```bash
curl -X POST http://localhost:8000/api/auth/logout \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Réponse Attendue:** HTTP 204 No Content

---

## 🔒 Tests des Endpoints Protégés

### Exemple: Gestion Utilisateurs (avec Middleware Auth)

```bash
# GET /api/internal/users - Liste utilisateurs (requiert auth)
curl -X GET http://localhost:8000/api/internal/users \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Attendu:** Liste des utilisateurs si permissions OK

---

## 🧪 Tests d'Erreurs

### Test 1: Login avec Mauvais Mot de Passe

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@delicego.fr",
    "password": "WrongPassword"
  }'
```

**Attendu:** HTTP 401 - "Email ou mot de passe incorrect"

---

### Test 2: Accès sans Token

```bash
curl -X GET http://localhost:8000/api/auth/me
```

**Attendu:** HTTP 403 - "Not authenticated"

---

### Test 3: Token Invalide

```bash
curl -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer invalid_token_here"
```

**Attendu:** HTTP 401 - "Token invalide ou expiré"

---

### Test 4: Token Expiré

Attendre > 60 minutes après login, puis réutiliser l'access_token

```bash
curl -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer EXPIRED_TOKEN"
```

**Attendu:** HTTP 401 - "Token invalide ou expiré"

---

## 🔄 Tests de Permissions

### Test: Accès Endpoint Admin

```bash
# Créer un utilisateur non-admin en base (role='user')
# Tester accès à endpoint réservé admin

curl -X POST http://localhost:8000/api/internal/users \
  -H "Authorization: Bearer USER_TOKEN_NOT_ADMIN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@delicego.fr",
    "password": "Test123!",
    "role": "user"
  }'
```

**Attendu:** HTTP 403 - "Rôle requis: admin"

---

## 📊 Documentation Interactive

Une fois le backend démarré, accéder à:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Vous pouvez y tester tous les endpoints via l'interface graphique:

1. Aller sur `/docs`
2. Cliquer sur "Authorize" (🔒)
3. Entrer: `Bearer YOUR_ACCESS_TOKEN`
4. Tester les endpoints protégés

---

## 🛠️ Dépannage

### Problème: "Token invalide"

**Solution:** Vérifier que le SECRET_KEY est bien chargé depuis `.env`

```python
# Dans backend/middleware/auth.py
print(f"SECRET_KEY loaded: {SECRET_KEY[:10]}...")
```

### Problème: "User not found"

**Solution:** Vérifier que l'utilisateur existe en base

```python
from backend.db import SessionLocal
from backend.models.user import User

session = SessionLocal()
user = session.query(User).filter(User.email == "admin@delicego.fr").first()
print(f"User exists: {user is not None}")
session.close()
```

### Problème: Module 'jose' not found

**Solution:** Installer les dépendances

```bash
pip install python-jose[cryptography]
```

---

## 📦 Dépendances Requises

```txt
fastapi>=0.100.0
uvicorn[standard]>=0.22.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-dotenv>=1.0.0
sqlalchemy>=2.0.0
pydantic>=2.0.0
```

---

## 🔐 Sécurité Production

### ⚠️ À Faire Avant Déploiement:

1. **SECRET_KEY**: Générer nouvelle clé sécurisée
   ```python
   import secrets
   print(secrets.token_urlsafe(32))
   ```

2. **HTTPS**: Activer `secure=True` pour les cookies
   ```python
   response.set_cookie(key="refresh_token", secure=True, ...)
   ```

3. **CORS**: Restreindre les origines autorisées
   ```python
   CORS_ALLOW_ORIGINS=https://app.delicego.fr,https://admin.delicego.fr
   ```

4. **Rate Limiting**: Utiliser Redis au lieu de mémoire
   ```python
   from redis import Redis
   redis_client = Redis(host='localhost', port=6379)
   ```

5. **Password Hashing**: Utiliser bcrypt au lieu de SHA256
   ```python
   from passlib.context import CryptContext
   pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
   ```

6. **Token Blacklist**: Implémenter révocation tokens
   - Stocker tokens invalidés dans Redis
   - Vérifier blacklist à chaque requête

7. **Audit Logs**: Logger toutes les connexions/déconnexions

---

## 📈 Prochaines Étapes

- [ ] Implémenter reset password par email
- [ ] Ajouter authentification OAuth2 (Google, GitHub)
- [ ] Implémenter 2FA (Two-Factor Authentication)
- [ ] Créer système de sessions (Redis)
- [ ] Ajouter rate limiting par utilisateur
- [ ] Implémenter refresh token rotation
- [ ] Créer dashboard admin pour gestion utilisateurs

---

## 📚 Ressources

- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [JWT.io](https://jwt.io/) - Décoder/vérifier tokens
- [Python-JOSE](https://python-jose.readthedocs.io/)
- [OAuth2 Password Flow](https://datatracker.ietf.org/doc/html/rfc6749#section-4.3)

---

**✅ Système d'Authentification JWT Prêt à Tester !**
