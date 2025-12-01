#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour créer un utilisateur test pour l'authentification JWT
"""

import os
import sys
import hashlib
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

from backend.db import SessionLocal
from backend.models.user import User


def hash_password(password: str) -> str:
    """Hash un mot de passe avec SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()


def create_test_user():
    """Crée un utilisateur admin de test."""
    session = SessionLocal()
    
    try:
        # Paramètres utilisateur
        email = "admin@delicego.fr"
        password = "SecurePass123!"
        full_name = "Admin Test"
        role = "admin"
        
        # Vérifier si l'utilisateur existe déjà
        existing_user = session.query(User).filter(User.email == email).first()
        
        if existing_user:
            print(f"✓ L'utilisateur {email} existe déjà (id={existing_user.id})")
            print(f"   Rôle: {existing_user.role}")
            print(f"   Actif: {existing_user.is_active}")
            print(f"   Superuser: {existing_user.is_superuser}")
            
            # Mettre à jour le mot de passe si besoin
            response = input("\n⚠️  Voulez-vous mettre à jour le mot de passe ? (o/n): ")
            if response.lower() == 'o':
                existing_user.password_hash = hash_password(password)
                session.commit()
                print(f"✅ Mot de passe mis à jour pour {email}")
            
            return
        
        # Créer nouvel utilisateur
        print(f"👤 Création utilisateur : {email}")
        print(f"   Mot de passe: {password}")
        print(f"   Rôle: {role}")
        
        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role=role,
            is_active=True,
            is_superuser=True,
            created_at=datetime.utcnow()
        )
        
        session.add(user)
        session.commit()
        
        print(f"\n✅ Utilisateur créé avec succès!")
        print(f"   ID: {user.id}")
        print(f"   Email: {user.email}")
        print(f"   Nom: {user.full_name}")
        print(f"   Rôle: {user.role}")
        print(f"   Superuser: {user.is_superuser}")
        
        print(f"\n📋 Identifiants de test :")
        print(f"   Email: {email}")
        print(f"   Password: {password}")
        
        print(f"\n🔑 Test avec curl :")
        print(f"""
curl -X POST http://localhost:8000/api/auth/login \\
  -H "Content-Type: application/json" \\
  -d '{{"email": "{email}", "password": "{password}"}}'
        """)
        
    except Exception as e:
        session.rollback()
        print(f"❌ Erreur : {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        session.close()


if __name__ == "__main__":
    print("=" * 60)
    print("🔐 Création d'un utilisateur test pour l'authentification")
    print("=" * 60)
    create_test_user()
