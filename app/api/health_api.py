from fastapi import APIRouter
from pydantic import BaseModel
health_router = APIRouter()

class HealthStatus(BaseModel):
    status: str

@health_router.get("/health",response_model=HealthStatus)
async def health():
    return {"status": "success"}
