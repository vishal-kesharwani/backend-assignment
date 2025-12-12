from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
from app.config import settings

class Database:
    client: Optional[AsyncIOMotorClient] = None

    def connect(self):
        self.client = AsyncIOMotorClient(settings.MONGO_URL)

    def close(self):
        if self.client:
            self.client.close()

    @property
    def master_db(self):
        if self.client is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self.client[settings.MASTER_DB_NAME]

    def get_tenant_collection(self, org_name: str):
        if self.client is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self.client[settings.MASTER_DB_NAME][f"org_{org_name}"]

db = Database()
