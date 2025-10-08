#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Utilitaires base de données - Safe Create / Replace
------------------------------------------------------------
Permet de créer ou recréer proprement une instance SQLAlchemy
en évitant les erreurs de doublons sur champs uniques.
============================================================
"""

from sqlalchemy.orm import Session


def safe_create_or_replace(db: Session, model, unique_field: str, unique_value, **data):
    """
    Crée ou remplace proprement une entrée unique dans la base.

    Args:
        db (Session): Session SQLAlchemy active.
        model (Base): Classe du modèle SQLAlchemy (ex: Store, MenuItem...).
        unique_field (str): Nom du champ unique (ex: "name", "code"...).
        unique_value: Valeur unique servant de critère d’unicité.
        **data: Autres champs à insérer (ex: city="Paris", selling_price=12.5...).

    Returns:
        instance: L'objet SQLAlchemy inséré ou mis à jour.
    """
    try:
        column = getattr(model, unique_field)
        existing = db.query(model).filter(column == unique_value).first()
        if existing:
            print(f"⚠️  {model.__name__} déjà existant ({unique_field}={unique_value}), suppression...")
            db.delete(existing)
            db.commit()
            print(f"✅  Ancien {model.__name__} supprimé.")

        new_instance = model(**{unique_field: unique_value}, **data)
        db.add(new_instance)
        db.commit()
        db.refresh(new_instance)
        print(f"🆕  {model.__name__} créé : {unique_field}={unique_value}")
        return new_instance

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de la création de {model.__name__} : {e}")
        raise
