from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.schemas import (
    OrganizationCreate, OrganizationResponse, OrganizationUpdate,
)
from backend.models.models import Organization

router = APIRouter()

@router.post('/organizations', response_model=OrganizationResponse)
async def create_organization(data: OrganizationCreate, db: AsyncSession = Depends(get_db)):
    org = Organization(name=data.name)

    db.add(org)

    await db.commit()

    await db.refresh(org)

    return org

@router.get('/organizations', response_model=list[OrganizationResponse])
async def get_organizations(db: AsyncSession = Depends(get_db)):
    query = select(Organization)
    result = await db.execute(query)
    organizations = result.scalars().all()
    return organizations

@router.get('/organizations/{org_id}', response_model=OrganizationResponse)
async def get_organization(org_id: int, db: AsyncSession = Depends(get_db)):
    query = select(Organization).where(Organization.id == org_id)
    result = await db.execute(query)
    organization = result.scalar_one_or_none()
    if organization is None:
        raise HTTPException(status_code=404, detail='Объект не найден')
    return organization

@router.patch('/organizations/{org_id}', response_model=OrganizationResponse)
async def update_organization(org_id: int, data: OrganizationUpdate, db: AsyncSession = Depends(get_db)):
    query = select(Organization).where(Organization.id == org_id)
    result = await db.execute(query)
    organization = result.scalar_one_or_none()
    if organization is None: 
        raise HTTPException(status_code=404, detail='Объект не найден')
    data = data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(organization, key, value)
    await db.commit()
    await db.refresh(organization)
    return organization

@router.delete('/organizations/{org_id}')
async def delete_organization(org_id: int, db: AsyncSession = Depends(get_db)):
    query = select(Organization).where(Organization.id == org_id)
    result = await db.execute(query)
    organization = result.scalar_one_or_none()
    if organization is None: 
        raise HTTPException(status_code=404, detail='Объект не найден')
    await db.delete(organization)
    await db.commit()
    return Response(status_code=204)



