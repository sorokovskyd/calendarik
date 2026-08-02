from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.core.dependencies import get_owner_plan, check_organization_access
from backend.schemas import (
    PropertyCreate, PropertyResponse, PropertyUpdate
)
from backend.models.models import Property, Organization, OrganizationMembership, User

router = APIRouter()


@router.post('/properties', response_model=PropertyResponse)
async def create_property(org_id: int,
                          data: PropertyCreate,
                          db: AsyncSession = Depends(get_db),
                          owner_plan: str = Depends(get_owner_plan),
                          membership: OrganizationMembership = Depends(check_organization_access)):
    if membership.role not in ['owner', 'admin']:
        raise HTTPException(status_code=403, detail='Недостаточно прав')

    query_count = select(func.count(Property.id)).where(
        Property.organization_id == org_id
    )
    result = await db.execute(query_count)
    properties_count = result.scalar_one()
    if properties_count >= 5:
        raise HTTPException(status_code=403, detail='Достигнут максимальный лимит объектов')
    elif properties_count >= 1 and owner_plan == 'free':
        raise HTTPException(status_code=403, detail='На бесплатном плане доступен только 1 объект')

    property = Property(**data.model_dump())
    property.organization_id = org_id
    db.add(property)
    await db.commit()
    await db.refresh(property)
    return property


@router.get('/properties', response_model=list[PropertyResponse])
async def get_properties(org_id: int,
                         db: AsyncSession = Depends(get_db),
                         membership: OrganizationMembership = Depends(check_organization_access)):
    query = select(Property).where(Property.organization_id == org_id)
    result = await db.execute(query)
    properties = result.scalars().all()
    return properties


@router.get('/properties/{pr_id}', response_model=PropertyResponse)
async def get_property(org_id: int,
                       pr_id: int,
                       db: AsyncSession = Depends(get_db),
                       membership: OrganizationMembership = Depends(check_organization_access)):
    query = select(Property).where(Property.id == pr_id,
                                   Property.organization_id == org_id)
    result = await db.execute(query)
    property = result.scalar_one_or_none()
    if property is None:
        raise HTTPException(status_code=404, detail='Объект не найден')
    return property


@router.patch('/properties/{pr_id}', response_model=PropertyResponse)
async def update_property(org_id: int,
                          data: PropertyUpdate,
                          pr_id: int,
                          db: AsyncSession = Depends(get_db),
                          membership: OrganizationMembership = Depends(check_organization_access)):
    if membership.role not in ['owner', 'admin']:
        raise HTTPException(status_code=403, detail='Недостаточно прав')
    query = select(Property).where(Property.id == pr_id,
                                   Property.organization_id == org_id)
    result = await db.execute(query)
    property = result.scalar()
    if property is None:
        raise HTTPException(status_code=404, detail='Объект не найден')
    updated_data = data.model_dump(exclude_unset=True)
    for key, value in updated_data.items():
        setattr(property, key, value)
    await db.commit()
    await db.refresh(property)
    return property


@router.delete('/properties/{pr_id}')
async def delete_property(org_id: int,
                          pr_id: int,
                          db: AsyncSession = Depends(get_db),
                          membership: OrganizationMembership = Depends(check_organization_access)):
    if membership.role not in ['owner', 'admin']:
        raise HTTPException(status_code=403, detail='Недостаточно прав')
    query = select(Property).where(Property.id == pr_id,
                                   Property.organization_id == org_id)
    result = await db.execute(query)
    property = result.scalar_one_or_none()
    if property is None:
        raise HTTPException(status_code=404, detail='Объект не найден')
    await db.delete(property)
    await db.commit()
    return Response(status_code=204)
