from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.schemas import (
    RoomCreate, RoomUpdate, RoomResponse
)
from backend.models.models import Property, Room


router = APIRouter()

@router.post('/rooms', response_model = RoomResponse)
async def create_room(org_id: int, pr_id: int, data: RoomCreate, db: AsyncSession = Depends(get_db)):
    property = await db.get(Property, pr_id)
    if property is None:
        raise HTTPException(status_code=404, detail='Объект недвижимости не существует')
    if property.organization_id != org_id:
        raise HTTPException(status_code=404, detail='Объект недвижимости не принадлежит организации')
    room = Room(**data.model_dump())
    room.property_id = pr_id
    db.add(room)
    await db.commit()
    await db.refresh(room)
    return room


@router.get('/rooms', response_model=list[RoomResponse])
async def get_rooms(org_id: int, pr_id: int, db: AsyncSession = Depends(get_db)):
    query = select(Room).join(
        Property, Room.property_id == Property.id
        ).where(
            Room.property_id == pr_id,
            Property.organization_id == org_id
            )
    results = await db.execute(query)
    rooms = results.scalars().all()
    return rooms


@router.get('/rooms/{room_id}', response_model = RoomResponse)
async def get_room(org_id: int, pr_id: int, room_id: int, db: AsyncSession = Depends(get_db)):
    query = select(Room).join(
        Property, Room.property_id == Property.id
        ).where(
            Room.id == room_id,
            Room.property_id == pr_id,
            Property.organization_id == org_id
            )
    results = await db.execute(query)
    room = results.scalar_one_or_none()
    if room is None:
        raise HTTPException(status_code=404, detail='Комната не найдена')
    return room


@router.patch('/rooms/{room_id}', response_model = RoomResponse)
async def update_room(data: RoomUpdate, org_id: int, pr_id: int, room_id: int, db: AsyncSession = Depends(get_db)):
    query = select(Room).join(
        Property, Room.property_id == Property.id
    ).where(
        Room.id == room_id,
        Room.property_id == pr_id,
        Property.organization_id == org_id
        )
    results = await db.execute(query)
    room = results.scalar_one_or_none()
    if room is None:
        raise HTTPException(status_code=404, detail='Комната не найдена')
    for key,value in data.model_dump(exclude_unset=True).items():
        setattr(room, key, value)
    await db.commit()
    await db.refresh(room)
    return room


@router.delete('/rooms/{room_id}')
async def delete_room(org_id: int, pr_id: int, room_id: int, db: AsyncSession = Depends(get_db)):
    query = select(Room).join(
        Property, Room.property_id == Property.id
    ).where(
        Room.id == room_id,
        Room.property_id == pr_id,
        Property.organization_id == org_id
        )
    results = await db.execute(query)
    room = results.scalar_one_or_none()
    if room is None:
        raise HTTPException(status_code=404, detail='Комната не найдена')
    await db.delete(room)
    await db.commit()
    return Response(status_code=204)
