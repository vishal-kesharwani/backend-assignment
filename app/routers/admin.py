from fastapi import APIRouter, HTTPException
from app.models import LoginRequest, Token
from app.database import db
from app.utils import verify_password, create_access_token

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.post("/login", response_model=Token)
async def login(creds: LoginRequest):
    user = await db.master_db["organizations"].find_one({"admin_email": creds.email})
    if not user or not verify_password(creds.password, user["admin_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"sub": user["admin_email"], "org": user["organization_name"]})
    return {"access_token": token, "token_type": "bearer"}
