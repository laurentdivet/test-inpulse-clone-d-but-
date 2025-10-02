from fastapi import APIRouter

router = APIRouter(prefix="/suppliers", tags=["suppliers"])

@router.get("/")
def list_suppliers():
    return {"suppliers": []}
