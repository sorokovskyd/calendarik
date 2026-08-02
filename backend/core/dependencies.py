from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.models.models import User, OrganizationMembership

from .security import decode_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user(
        db: AsyncSession = Depends(get_db),
        token: str = Depends(oauth2_scheme)):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Could not validate credentials',
        headers={'WWW-Authenticate': "Bearer"},
    )

    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    user_id = payload['sub']
    if user_id is None:
        raise credentials_exception

    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception

    return user


async def check_organization_access(
        org_id: int,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    query = select(OrganizationMembership).where(
        OrganizationMembership.user_id == current_user.id,
        OrganizationMembership.organization_id == org_id)
    result = await db.execute(query)
    membership = result.scalar_one_or_none()
    if membership is None:
        raise HTTPException(status_code=403,
                             detail='Нет доступа к этой организации')
    return membership


async def get_owner_plan(
        org_id: int,
        db: AsyncSession = Depends(get_db)
):
    query_owner = select(User.plan).join(
        OrganizationMembership, OrganizationMembership.user_id == User.id
    ).where(
        OrganizationMembership.organization_id == org_id,
        OrganizationMembership.role == 'owner'
    )
    result = await db.execute(query_owner)
    owner_plan = result.scalar_one()
    return owner_plan
