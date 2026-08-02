from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.core.dependencies import get_current_user, check_organization_access
from backend.schemas import (
    OrganizationCreate, OrganizationResponse, OrganizationUpdate,
)
from backend.models.models import Organization, User, OrganizationMembership

router = APIRouter()


@router.post('/organizations', response_model=OrganizationResponse)
async def create_organization(
    data: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(func.count(OrganizationMembership.id)).where(
        OrganizationMembership.user_id == current_user.id,
        OrganizationMembership.role == 'owner'
    )
    result = await db.execute(query)
    organizations_count = result.scalar_one()
    if organizations_count >= 3:
        raise HTTPException(status_code=403, detail='Достигнут максимальный лимит организаций')

    elif organizations_count >= 1 and current_user.plan == 'free':
        raise HTTPException(status_code=403, detail='На бесплатном плане доступно создание только одной организации')

    org = Organization(name=data.name)
    db.add(org)
    await db.commit()
    await db.refresh(org)

    membership = OrganizationMembership(
        user_id=current_user.id,
        organization_id=org.id,
        role='owner'
    )
    db.add(membership)
    await db.commit()
    return org


@router.get('/organizations', response_model=list[OrganizationResponse])
async def get_organizations(db: AsyncSession = Depends(get_db),
                            current_user: User = Depends(get_current_user)):
    query = select(Organization).join(
                 OrganizationMembership,
                 OrganizationMembership.organization_id == Organization.id
                 ).where(
                    OrganizationMembership.user_id == current_user.id
                    )
    result = await db.execute(query)
    organizations = result.scalars().all()
    return organizations


@router.get('/organizations/{org_id}', response_model=OrganizationResponse)
async def get_organization(org_id: int,
                           db: AsyncSession = Depends(get_db),
                           membership: OrganizationMembership = Depends(check_organization_access)):
    query = select(Organization).where(Organization.id == org_id)
    result = await db.execute(query)
    organization = result.scalar_one_or_none()
    if organization is None:
        raise HTTPException(status_code=404, detail='Объект не найден')
    return organization


@router.patch('/organizations/{org_id}',
              response_model=OrganizationResponse)
async def update_organization(org_id: int,
                              data: OrganizationUpdate,
                              db: AsyncSession = Depends(get_db),
                              membership: OrganizationMembership = Depends(check_organization_access)):
    if membership.role != 'owner':
        raise HTTPException(status_code=403, detail='Недостаточно прав')
    query = select(Organization).where(Organization.id == org_id)
    result = await db.execute(query)
    organization = result.scalar_one_or_none()
    if organization is None:
        raise HTTPException(status_code=404, detail='Объект не найден')
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(organization, key, value)
    await db.commit()
    await db.refresh(organization)
    return organization


@router.delete('/organizations/{org_id}')
async def delete_organization(org_id: int,
                              db: AsyncSession = Depends(get_db),
                              membership: OrganizationMembership = Depends(check_organization_access)):
    if membership.role != 'owner':
        raise HTTPException(status_code=403, detail='Недостаточно прав')
    query = select(Organization).where(Organization.id == org_id)
    result = await db.execute(query)
    organization = result.scalar_one_or_none()
    if organization is None:
        raise HTTPException(status_code=404, detail='Объект не найден')
    await db.delete(organization)
    await db.commit()
    return Response(status_code=204)
