from fastapi import APIRouter

router = APIRouter()

@router.post("/seed-admin")
def seed_admin():
    return {"msg": "Admin seed route à implémenter"}
