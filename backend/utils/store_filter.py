"""
Utilitaire de filtrage par magasin avec vérification d'accès
Applique automatiquement les restrictions multi-magasins
"""
from typing import Optional, List
from sqlalchemy.orm import Query
from fastapi import HTTPException, status


def apply_store_filter(
    query: Query,
    store_column,
    requested_store_id: Optional[int],
    accessible_store_ids: Optional[List[int]]
) -> Query:
    """
    Applique le filtrage par magasin avec vérification d'accès utilisateur
    
    Cette fonction garantit qu'un utilisateur ne peut accéder qu'aux magasins
    pour lesquels il a une autorisation.
    
    Args:
        query: Query SQLAlchemy à filtrer
        store_column: Colonne store_id du modèle (ex: InventoryItem.store_id)
        requested_store_id: ID du magasin demandé par l'utilisateur (peut être None)
        accessible_store_ids: Liste des IDs magasins accessibles par l'utilisateur
                             None = admin/superuser (accès à tous)
    
    Returns:
        Query: Query filtrée avec restrictions appliquées
    
    Raises:
        HTTPException 403: Si l'utilisateur demande un magasin auquel il n'a pas accès
    
    Exemples:
        >>> # Admin demande magasin 5
        >>> query = apply_store_filter(query, Store.id, 5, None)
        >>> # Retourne: query.filter(Store.id == 5)
        
        >>> # Manager avec accès [1,2,3] demande magasin 2
        >>> query = apply_store_filter(query, Store.id, 2, [1,2,3])
        >>> # Retourne: query.filter(Store.id == 2)
        
        >>> # Manager avec accès [1,2,3] demande magasin 999
        >>> query = apply_store_filter(query, Store.id, 999, [1,2,3])
        >>> # Lève: HTTPException 403
        
        >>> # Manager avec accès [1,2,3] sans magasin spécifique
        >>> query = apply_store_filter(query, Store.id, None, [1,2,3])
        >>> # Retourne: query.filter(Store.id.in_([1,2,3]))
    """
    # Cas 1 : Admin/Superuser (accessible_store_ids = None)
    # → Accès à tous les magasins
    if accessible_store_ids is None:
        if requested_store_id is not None:
            # Admin demande un magasin spécifique
            return query.filter(store_column == requested_store_id)
        # Admin sans filtre → tous les magasins
        return query
    
    # Cas 2 : Utilisateur avec accès limité
    if requested_store_id is not None:
        # Vérifier que le magasin demandé est accessible
        if requested_store_id not in accessible_store_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Accès refusé au magasin {requested_store_id}. "
                       f"Magasins accessibles : {accessible_store_ids}"
            )
        # Magasin demandé est accessible
        return query.filter(store_column == requested_store_id)
    
    # Cas 3 : Pas de magasin spécifique demandé
    # → Filtrer par tous les magasins accessibles
    if not accessible_store_ids:
        # Utilisateur sans aucun accès magasin
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Aucun magasin accessible. Contactez un administrateur."
        )
    
    return query.filter(store_column.in_(accessible_store_ids))


def validate_store_access(
    requested_store_id: int,
    accessible_store_ids: Optional[List[int]]
) -> None:
    """
    Valide l'accès à un magasin spécifique (sans Query)
    
    Utile pour valider l'accès avant une opération qui ne nécessite pas de query.
    
    Args:
        requested_store_id: ID du magasin à valider
        accessible_store_ids: Liste des IDs magasins accessibles (None = admin)
    
    Raises:
        HTTPException 403: Si accès refusé
    
    Exemple:
        >>> validate_store_access(5, [1,2,3])  # Lève 403
        >>> validate_store_access(2, [1,2,3])  # OK
        >>> validate_store_access(999, None)   # OK (admin)
    """
    # Admin a accès à tout
    if accessible_store_ids is None:
        return
    
    # Vérifier accès
    if requested_store_id not in accessible_store_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Accès refusé au magasin {requested_store_id}. "
                   f"Magasins accessibles : {accessible_store_ids}"
        )


def get_store_list_for_user(
    accessible_store_ids: Optional[List[int]],
    db
) -> List[int]:
    """
    Retourne la liste complète des IDs magasins accessibles
    
    Si accessible_store_ids est None (admin), retourne tous les magasins existants.
    
    Args:
        accessible_store_ids: Liste IDs accessibles (None = tous)
        db: Session database
    
    Returns:
        List[int]: Liste des IDs magasins
    
    Exemple:
        >>> # Admin
        >>> get_store_list_for_user(None, db)
        >>> # Retourne: [1, 2, 3, 4, 5, ...] (tous les magasins)
        
        >>> # Manager
        >>> get_store_list_for_user([1, 2], db)
        >>> # Retourne: [1, 2]
    """
    if accessible_store_ids is None:
        # Admin : récupérer tous les magasins
        from backend.models.store import Store
        stores = db.query(Store.id).all()
        return [store.id for store in stores]
    
    return accessible_store_ids
