from fastapi import HTTPException
from app.database import db
from app.models import OrgCreate, OrgUpdate
from app.utils import hash_password

class OrgService:
    async def create_org(self, data: OrgCreate) -> dict:
        master = db.master_db["organizations"]
        
        if await master.find_one({"organization_name": data.organization_name}):
            raise HTTPException(status_code=400, detail="Organization already exists")

        org_doc = {
            "organization_name": data.organization_name,
            "admin_email": data.email,
            "admin_password": hash_password(data.password),
            "collection_name": f"org_{data.organization_name}"
        }
        await master.insert_one(org_doc)

        tenant_col = db.get_tenant_collection(data.organization_name)
        await tenant_col.insert_one({"info": "Tenant Initialized", "created_at": str(__import__('datetime').datetime.utcnow())})

        return {
            "organization_name": data.organization_name,
            "collection_name": f"org_{data.organization_name}",
            "message": "Created successfully"
        }

    async def get_org(self, name: str) -> dict:
        org = await db.master_db["organizations"].find_one({"organization_name": name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        return {
            "organization_name": org["organization_name"],
            "collection_name": org["collection_name"],
            "message": "Found"
        }

    async def update_org(self, data: OrgUpdate, current_user: dict) -> dict:
        master = db.master_db["organizations"]
        
        org = await master.find_one({"organization_name": data.organization_name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        if org["admin_email"] != current_user["email"]:
            raise HTTPException(status_code=403, detail="Not authorized to update this organization")

        update_fields = {}
        new_org_name = data.organization_name
        
        if data.new_organization_name and data.new_organization_name != data.organization_name:
            if await master.find_one({"organization_name": data.new_organization_name}):
                raise HTTPException(status_code=400, detail="New organization name already exists")
            
            old_collection = db.get_tenant_collection(data.organization_name)
            new_collection = db.get_tenant_collection(data.new_organization_name)
            
            cursor = old_collection.find({})
            docs = await cursor.to_list(length=None)
            if docs:
                await new_collection.insert_many(docs)
            
            await old_collection.drop()
            
            update_fields["organization_name"] = data.new_organization_name
            update_fields["collection_name"] = f"org_{data.new_organization_name}"
            new_org_name = data.new_organization_name

        if data.email:
            update_fields["admin_email"] = data.email
        if data.password:
            update_fields["admin_password"] = hash_password(data.password)

        if update_fields:
            await master.update_one(
                {"organization_name": data.organization_name},
                {"$set": update_fields}
            )

        return {
            "organization_name": new_org_name,
            "collection_name": f"org_{new_org_name}",
            "message": "Updated successfully"
        }

    async def delete_org(self, name: str, current_user: dict) -> dict:
        master = db.master_db["organizations"]
        
        org = await master.find_one({"organization_name": name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        if org["admin_email"] != current_user["email"]:
            raise HTTPException(status_code=403, detail="Not authorized to delete this organization")

        tenant_col = db.get_tenant_collection(name)
        await tenant_col.drop()
        
        await master.delete_one({"organization_name": name})

        return {
            "organization_name": name,
            "collection_name": f"org_{name}",
            "message": "Deleted successfully"
        }
