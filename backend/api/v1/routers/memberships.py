from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.core.dependencies import check_organization_access
from backend.schemas import (
    MembershipCreate, MembershipResponse, MembershipUpdate
)
from backend.models.models import OrganizationMembership

router = APIRouter()


@router.post('/memberships', response_model=MembershipResponse)
async def create_membership(data: MembershipCreate,
                            org_id: int,
                            db: AsyncSession = Depends(get_db),
                            membership: OrganizationMembership = Depends(check_organization_access)):
    if membership.role != 'owner':
        raise HTTPException(status_code=403, detail='Недостаточно прав')

    query = select(OrganizationMembership).where(OrganizationMembership.organization_id == org_id,
                                                 OrganizationMembership.user_id == data.user_id)
    result = await db.execute(query)
    current_membership = result.scalar_one_or_none()
    if current_membership:
        raise HTTPException(status_code=409, detail='Пользователь уже в организации')

    new_membership = OrganizationMembership(user_id=data.user_id,
                                            organization_id=org_id,
                                            role=data.role)
    db.add(new_membership)
    await db.commit()
    await db.refresh(new_membership)
    return new_membership


@router.patch('/memberships/{memb_id}', response_model=MembershipResponse)
async def update_membership(data: MembershipUpdate,
                            org_id: int,
                            memb_id: int,
                            db: AsyncSession = Depends(get_db),
                            membership: OrganizationMembership = Depends(check_organization_access)):
    if membership.role != 'owner':
        raise HTTPException(status_code=403, detail='Недостаточно прав')
    query = select(OrganizationMembership).where(OrganizationMembership.organization_id == org_id,
                                                 OrganizationMembership.id == memb_id)
    result = await db.execute(query)
    current_membership = result.scalar_one_or_none()
    if current_membership is None:
        raise HTTPException(status_code=404, detail='Пользователь не состоит в организации')

    current_membership.role = data.role
    await db.commit()
    await db.refresh(current_membership)
    return current_membership


@router.delete('/memberships/{memb_id}')
async def delete_membership(org_id: int,
                            memb_id: int,
                            db: AsyncSession = Depends(get_db),
                            membership: OrganizationMembership = Depends(check_organization_access)):
    if membership.role != 'owner':
        raise HTTPException(status_code=403, detail='Недостаточно прав')
    query = select(OrganizationMembership).where(OrganizationMembership.organization_id == org_id,
                                                 OrganizationMembership.id == memb_id)
    result = await db.execute(query)
    current_membership = result.scalar_one_or_none()
    if current_membership is None:
        raise HTTPException(status_code=409, detail='Пользователь не состоит в организации')
    if current_membership.role == 'owner':
        raise HTTPException(status_code=409, detail='Нельзя удалить владельца организации')

    await db.delete(current_membership)
    await db.commit()
    return Response(status_code=204)
