from fastapi import APIRouter, Depends as Ds
from schemas.analytics import UserAnalyticsResponse
from services.user_svc import UserServices
from services.jwt_svc import JWTService


router = APIRouter()
user_service = UserServices()
jwt_s = JWTService()

# app/api/analytics.py
@router.get("/users", description="Get Users management analytics [admin]", response_model=UserAnalyticsResponse)
async def get_user_management_analytics(dt=Ds(jwt_s.roles_allowed(["admin"]))):
    stats = await user_service.get_user_management_analytics()
    return stats