#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Tests unitaires Auth — Délice’Go (FastAPI + JWT + SQLAlchemy)
------------------------------------------------------------
Vérifie :
 ✓ /api/auth/register — inscription client
 ✓ /api/auth/login    — authentification (JWT)
 ✓ /api/auth/me       — récupération du profil via token
 + Cas négatifs (mauvais mot de passe, token invalide, etc.)
============================================================
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.config import settings
import jwt
from datetime import datetime, timedelta

# Client HTTP pour nos tests
client = TestClient(app)

# ============================================================
# 🔧 Fixtures globales
# ============================================================

@pytest.fixture(scope="module")
def test_user_data():
    """Utilisateur de test standard."""
    return {
        "email": "test_user@delicego.fr",
        "password": "SuperPass123!",
    }


@pytest.fixture(scope="module")
def token(test_user_data):
    """Inscrit et connecte un utilisateur de test, puis récupère un JWT valide."""
    # 🔹 Inscription (ignore l'erreur si déjà existant)
    client.post("/api/auth/register", json=test_user_data)

    # 🔹 Connexion pour récupérer un token JWT
    res = client.post("/api/auth/login", json=test_user_data)
    assert res.status_code == 200, f"Erreur login: {res.text}"
    return res.json()["access_token"]


# ============================================================
# ✅ TESTS POSITIFS
# ============================================================

def test_register_user(test_user_data):
    """✅ Test inscription nouvel utilisateur."""
    res = client.post("/api/auth/register", json=test_user_data)
    assert res.status_code in (200, 201, 400)
    if res.status_code == 201:
        print("✅ Utilisateur créé :", test_user_data["email"])
    else:
        print("ℹ️ Utilisateur déjà existant (OK)")


def test_login_user(test_user_data):
    """✅ Test de la connexion et récupération du token JWT."""
    res = client.post("/api/auth/login", json=test_user_data)
    assert res.status_code == 200, f"Erreur: {res.text}"
    data = res.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    print("🔑 Token reçu :", data["access_token"][:25], "...")


def test_me_authenticated(token, test_user_data):
    """✅ Test de récupération du profil avec JWT valide."""
    headers = {"Authorization": f"Bearer {token}"}
    res = client.get("/api/auth/me", headers=headers)
    assert res.status_code == 200, f"Erreur: {res.text}"
    data = res.json()
    assert data["email"] == test_user_data["email"]
    print("👤 Profil utilisateur :", data)


# ============================================================
# 🚫 TESTS NÉGATIFS — Sécurité & cohérence
# ============================================================

def test_login_wrong_password(test_user_data):
    """❌ Connexion échoue avec mauvais mot de passe."""
    bad = {"email": test_user_data["email"], "password": "BadPass999"}
    res = client.post("/api/auth/login", json=bad)
    assert res.status_code == 401
    print("🚫 Connexion refusée (mot de passe invalide).")


def test_login_unknown_user():
    """❌ Connexion échoue avec un utilisateur inexistant."""
    res = client.post("/api/auth/login", json={"email": "nobody@ghost.fr", "password": "Fake123"})
    assert res.status_code == 401
    print("🚫 Connexion refusée (email inconnu).")


def test_me_without_token():
    """❌ Accès refusé à /me sans token."""
    res = client.get("/api/auth/me")
    assert res.status_code == 401
    print("🚫 Accès interdit sans token (OK).")


def test_me_with_fake_token():
    """❌ Accès refusé à /me avec un faux token."""
    headers = {"Authorization": "Bearer faketoken.abc.def"}
    res = client.get("/api/auth/me", headers=headers)
    assert res.status_code == 401
    print("🚫 Accès interdit avec token falsifié (OK).")


def test_me_with_expired_token(test_user_data):
    """❌ Token expiré → accès refusé."""
    payload = {"sub": test_user_data["email"], "exp": datetime.utcnow() - timedelta(days=1)}
    expired = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    headers = {"Authorization": f"Bearer {expired}"}
    res = client.get("/api/auth/me", headers=headers)
    assert res.status_code == 401
    print("🚫 Accès interdit avec token expiré (OK).")


def test_login_disabled_user(test_user_data):
    """❌ Connexion refusée si compte désactivé."""
    # On désactive le compte manuellement dans la base
    from backend.db import SessionLocal
    from backend.models.user import User

    db = SessionLocal()
    user = db.query(User).filter(User.email == test_user_data["email"]).first()
    if user:
        user.is_active = False
        db.commit()

    res = client.post("/api/auth/login", json=test_user_data)
    assert res.status_code == 403
    assert "désactivé" in res.text or "désactive" in res.text
    print("🚫 Connexion refusée (compte désactivé).")

    # On réactive le compte pour ne pas casser les tests suivants
    user.is_active = True
    db.commit()
    db.close()
