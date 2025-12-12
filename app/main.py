from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import db
from app.routers import organization, admin

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.connect()
    yield
    db.close()

app = FastAPI(
    title="Organization Management Service",
    description="A Multi-Tenant Backend Service with dynamic collection creation and JWT Authentication",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(organization.router)
app.include_router(admin.router)

@app.get("/", tags=["Health"])
async def root():
    return {"status": "healthy", "message": "Organization Management Service is running"}
