from fastapi import APIRouter, Depends
from backend.schemas import UserResponse
from backend.core.dependencies import get_current_user
from backend.models.models import User


router = APIRouter()


@router.get('/me', response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    return current_user
