from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.core.dependencies import check_organization_access
from backend.schemas import (
    BookingCreate, BookingUpdate, BookingResponse
)
from backend.models.models import (Booking, Room, Property,
                                   Organization, User, OrganizationMembership)


router = APIRouter()


async def check_dates_availability(
    db: AsyncSession,
    room_id: int,
    check_in: date,
    check_out: date,
    exclude_booking_id: int | None = None
) -> bool:
    query = select(Booking).where(
        Booking.room_id == room_id,
        Booking.status != 'cancelled',
        check_in < Booking.check_out,
        check_out > Booking.check_in
    )
    if exclude_booking_id:
        query = query.where(Booking.id != exclude_booking_id)
    result = await db.execute(query)
    booking = result.scalar_one_or_none()
    return booking is None


async def calculate_full_price(
    db: AsyncSession,
    room_id: int,
    check_in: date,
    check_out: date,
    early_check_in: bool,
    late_check_out: bool,
    early_check_in_price: Decimal | None = None,
    late_check_out_price: Decimal | None = None,
    manual_price: Decimal | None = None,
    discount: int | None = None,
) -> Decimal:
    if manual_price:
        return manual_price
    query = select(Room).where(Room.id == room_id)
    results = await db.execute(query)
    room = results.scalar_one_or_none()
    nights_quantity = (check_out - check_in).days
    if room is None:
        raise HTTPException(status_code=404, detail='Комната не найдена')

    full_price = room.price_per_night * nights_quantity
    if discount:
        full_price = full_price * (1-(discount/Decimal(100)))

    if early_check_in:
        ei_price = early_check_in_price or room.early_check_in_price
        if ei_price:
            full_price += ei_price

    if late_check_out:
        lc_price = late_check_out_price or room.late_check_out_price
        if lc_price:
            full_price += lc_price
    return full_price


@router.post('/bookings', response_model=BookingResponse)
async def create_booking(
    data: BookingCreate,
    room_id: int,
    pr_id: int,
    org_id: int,
    membership: OrganizationMembership = Depends(check_organization_access),
    db: AsyncSession = Depends(get_db)
):
    query = (
        select(Room)
        .join(Property, Room.property_id == Property.id)
        .join(Organization, Property.organization_id == Organization.id)
        .where(
            Room.id == room_id,
            Property.id == pr_id,
            Organization.id == org_id,
        ))
    results = await db.execute(query)
    room = results.scalar_one_or_none()
    if room is None:
        raise HTTPException(status_code=404, detail='Комната не найдена')

    if not await check_dates_availability(
        db,
        room_id,
        data.check_in,
        data.check_out
    ):
        raise HTTPException(status_code=409, detail='На эти даты номер занят')
    full_price = await calculate_full_price(
        db,
        room_id,
        data.check_in,
        data.check_out,
        data.early_check_in,
        data.late_check_out,
        data.early_check_in_price,
        data.late_check_out_price,
        data.manual_price,
        data.discount
    )
    booking = Booking(**data.model_dump(exclude={'manual_price'}),
                      full_price=full_price,
                      room_id=room_id)
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    return booking


@router.get('/bookings', response_model=list[BookingResponse])
async def get_bookings(
    org_id: int,
    pr_id: int,
    room_id: int,
    membership: OrganizationMembership = Depends(check_organization_access),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Booking)
        .join(Room, Booking.room_id == Room.id)
        .join(Property, Room.property_id == Property.id)
        .where(
            Booking.room_id == room_id,
            Room.property_id == pr_id,
            Property.organization_id == org_id,
        )
        .order_by(Booking.check_in)
    )
    result = await db.execute(query)
    bookings = result.scalars().all()

    return bookings


@router.get('/bookings/{booking_id}', response_model=BookingResponse)
async def get_booking(
    org_id: int,
    pr_id: int,
    room_id: int,
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    membership: OrganizationMembership = Depends(check_organization_access)
):
    query = (
        select(Booking)
        .join(Room, Booking.room_id == Room.id)
        .join(Property, Room.property_id == Property.id)
        .where(
            Booking.id == booking_id,
            Booking.room_id == room_id,
            Room.property_id == pr_id,
            Property.organization_id == org_id,
        )
    )

    result = await db.execute(query)
    booking = result.scalar_one_or_none()

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Бронирование не найдено"
        )
    return booking


@router.patch('/bookings/{booking_id}', response_model=BookingResponse)
async def update_booking(
    data: BookingUpdate,
    room_id: int,
    pr_id: int,
    org_id: int,
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    membership: OrganizationMembership = Depends(check_organization_access)
):
    query = (
        select(Booking)
        .join(Room, Booking.room_id == Room.id)
        .join(Property, Room.property_id == Property.id)
        .where(
            Booking.id == booking_id,
            Booking.room_id == room_id,
            Room.property_id == pr_id,
            Property.organization_id == org_id,
        )
    )
    result = await db.execute(query)
    booking = result.scalar_one_or_none()
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Бронирование не найдено"
        )

    price_affecting_fields = {
        'check_in', 'check_out', 'room_id',
        'early_check_in', 'late_check_out',
        'early_check_in_price', 'late_check_out_price',
        'discount', 'manual_price'
    }
    date_fields = {'check_in', 'check_out', 'room_id'}
    updated_fields = set(data.model_dump(exclude_unset=True).keys())
    if 'room_id' in updated_fields:
        new_room_query = (
            select(Room)
            .join(Property, Room.property_id == Property.id)
            .join(Organization, Property.organization_id == Organization.id)
            .where(
                Room.id == data.room_id,
                Property.id == pr_id,
                Property.organization_id == org_id
            )
        )
        result = await db.execute(new_room_query)
        new_room = result.scalar_one_or_none()
        if new_room is None:
            raise HTTPException(status_code=404, detail='Комната не найдена')
    for key, value in data.model_dump(exclude_unset=True, exclude={'manual_price'}).items():
        setattr(booking, key, value)
    if date_fields & updated_fields:
        if not await check_dates_availability(
            db,
            booking.room_id,
            booking.check_in,
            booking.check_out,
            exclude_booking_id=booking_id
        ):
            raise HTTPException(status_code=409, detail='На эти даты номер занят')
    if price_affecting_fields & updated_fields:
        booking.full_price = await calculate_full_price(
            db,
            booking.room_id,
            booking.check_in,
            booking.check_out,
            booking.early_check_in,
            booking.late_check_out,
            booking.early_check_in_price,
            booking.late_check_out_price,
            data.manual_price,
            booking.discount,
        )
    await db.commit()
    await db.refresh(booking)
    return booking


@router.delete('/bookings/{booking_id}')
async def delete_booking(
    room_id: int,
    pr_id: int,
    org_id: int,
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    membership: OrganizationMembership = Depends(check_organization_access)
):
    if membership.role not in ['owner', 'admin']:
        raise HTTPException(status_code=403, detail='Недостаточно прав')
    query = (
        select(Booking)
        .join(Room, Booking.room_id == Room.id)
        .join(Property, Room.property_id == Property.id)
        .where(
            Booking.id == booking_id,
            Booking.room_id == room_id,
            Room.property_id == pr_id,
            Property.organization_id == org_id,
        )
    )
    result = await db.execute(query)
    booking = result.scalar_one_or_none()
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Бронирование не найдено"
        )
    await db.delete(booking)
    await db.commit()
    return Response(status_code=204)
