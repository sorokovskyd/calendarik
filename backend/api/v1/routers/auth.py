from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.schemas import (
    Token, UserCreate, UserResponse, LoginRequest, RefreshRequest
)
from backend.models.models import User
from backend.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
    decode_token
    )

router = APIRouter()


@router.post('/register', response_model=UserResponse)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    query = select(User).where(User.email == user_data.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if user:
        raise HTTPException(status_code=409, detail='Email уже зарегистрирован')

    hashed_password = hash_password(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


@router.post('/login', response_model=Token)
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    query = select(User).where(User.email == data.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail='Email не зарегистрирован')
    if not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Введен неверный пароль')

    access_token = create_access_token({'sub': str(user.id)})
    refresh_token = create_refresh_token({'sub': str(user.id)})

    return { 
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'bearer'
    }


@router.post('/refresh', response_model=Token)
async def refresh_token(data: RefreshRequest, db: AsyncSession = Depends(get_db)):
    payload = decode_token(data.refresh_token)
    if payload is None:
        raise HTTPException(status_code=401, detail='Invalid refresh token')

    user_id = payload.get('sub')
    if user_id is None:
        raise HTTPException(status_code=401, detail='Invalid refresh token')

    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=401, detail='User not found')

    new_access_token = create_access_token({'sub': str(user.id)})

    return {
        'access_token': new_access_token,
        'refresh_token': data.refresh_token,
        'token_type': 'bearer'
    }
