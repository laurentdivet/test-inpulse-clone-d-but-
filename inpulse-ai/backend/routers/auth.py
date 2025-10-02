from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from db import SessionLocal              # ✅ corrigé
from models import user as muser
from utils.auth import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/seed-admin")
def seed_admin(db: Session = Depends(get_db)):
    if db.query(muser.User).filter_by(email="admin@local").first():
        return {"ok": True, "msg": "admin exists"}
    admin = muser.User(email="admin@local", password_hash=hash_password("admin"), role="admin")
    db.add(admin)
    db.commit()
    return {"ok": True, "msg": "admin created", "email": "admin@local", "password": "admin"}

@router.post("/login")
def login(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(muser.User).filter_by(email=email).first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(user.email, user.role)
    return {"access_token": token, "token_type": "bearer", "role": user.role}
