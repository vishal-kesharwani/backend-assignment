from fastapi import APIRouter, Depends
from app.models import OrgCreate, OrgUpdate, OrgResponse
from app.services.org_service import OrgService
from app.utils import get_current_user

router = APIRouter(prefix="/org", tags=["Organization"])
service = OrgService()

@router.post("/create", response_model=OrgResponse)
async def create(data: OrgCreate):
    return await service.create_org(data)

@router.get("/get", response_model=OrgResponse)
async def get(organization_name: str):
    return await service.get_org(organization_name)

@router.put("/update", response_model=OrgResponse)
async def update(data: OrgUpdate, current_user: dict = Depends(get_current_user)):
    return await service.update_org(data, current_user)

@router.delete("/delete", response_model=OrgResponse)
async def delete(organization_name: str, current_user: dict = Depends(get_current_user)):
    return await service.delete_org(organization_name, current_user)
