from fastapi import APIRouter

from app.schemas.user import UserCredentials
from app.services.user_service import UserService

router = APIRouter(prefix="/user", tags=["Users"])


@router.post("/signup")
async def signup(data: UserCredentials):
    return await UserService().signup(data)


@router.post("/signin")
async def signin(data: UserCredentials):
    return await UserService().signin(data)
