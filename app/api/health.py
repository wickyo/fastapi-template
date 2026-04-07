from fastapi import APIRouter

from app.common.response import success_response
from app.config.settings import get_settings
from app.schemas.common import ApiResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=ApiResponse[dict[str, str]])
async def health_check() -> ApiResponse[dict[str, str]]:
    settings = get_settings()
    return success_response({"status": "ok", "environment": settings.environment})
