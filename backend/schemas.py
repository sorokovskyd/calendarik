from pydantic import BaseModel
from datetime import date, datetime
from decimal import Decimal

class OrganizationCreate(BaseModel):
    name: str


class OrganizationUpdate(BaseModel):
    name: str | None = None
    plan: str | None = None


class OrganizationResponse(BaseModel):
    id: int
    name: str
    plan: str

    model_config = {'from_attributes': True}


class PropertyCreate(BaseModel):
    name: str
    description: str | None = None
    address: str | None = None


class PropertyUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    address: str | None = None
    is_active: bool | None = True


class PropertyResponse(BaseModel):
    id: int
    name: str
    description: str | None
    address: str | None
    is_active: bool
    created_at: datetime

    model_config = {'from_attributes': True}


class RoomCreate(BaseModel):
    name: str
    description: str | None
    floor: int | None
    price_per_night: Decimal


class RoomUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price_per_night: Decimal | None = None
    is_active: bool | None = True
    floor: int | None = None


class RoomResponse(BaseModel):
    id: int
    name: str
    description: str | None
    price_per_night: Decimal
    is_active: bool
    floor: int

    model_config = {'from_attributes': True}


class BookingCreate(BaseModel):
    guest_name: str
    guest_contact: str | None = None
    notes: str | None = None
    check_in: date
    check_out: date
    early_check_in: bool = False
    late_check_out: bool = False
    early_check_in_price: Decimal | None = None
    late_check_out_price: Decimal | None = None
    discount: int | None = None
    full_price: Decimal | None = None


class BookingUpdate(BaseModel):
    room_id: int
    guest_name: str | None = None
    guest_contact: str | None = None
    notes: str | None = None
    check_in: date | None = None
    check_out: date | None = None
    early_check_in: bool | None = None
    late_check_out: bool | None = None
    early_check_in_price: Decimal | None = None
    late_check_out_price: Decimal | None = None
    status: str | None = None
    discount: int | None = None
    full_price: Decimal | None = None
    source: str | None = None

class BookingResponse(BaseModel):
    id: int
    room_id: int
    created_by_id: int
    guest_name: str
    guest_contact: str
    notes: str
    check_in: date
    check_out: date
    early_check_in: bool
    late_check_out: bool
    early_check_in_price: Decimal
    late_check_out_price: Decimal
    status: str
    discount: int
    price: Decimal
    source: str
    external_id: str
    created_at: datetime
    updated_at: datetime
    model_config = {'from_attributes': True}
