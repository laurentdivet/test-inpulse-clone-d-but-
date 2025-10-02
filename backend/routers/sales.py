from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_sales():
    return {"sales": "Liste des ventes (mock)"}
