import pytest
from decimal import Decimal

from .data import booking_base_data, booking_update_data


@pytest.mark.asyncio
async def test_create_booking(client, auth_headers, created_organization, created_property, created_room):
    response = await client.post(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_room['id']}/bookings',
        json=booking_base_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert 'id' in data
    assert data['room_id'] == created_room['id']
    assert Decimal(data['full_price']) == Decimal('3000')
    for key, value in booking_base_data.items():
        assert value == data[key]


@pytest.mark.asyncio
async def test_get_booking(client, auth_headers, created_organization, created_property, created_room, created_booking):
    response = await client.get(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_room['id']}/bookings/{created_booking['id']}',
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == created_booking['id']
    assert data['room_id'] == created_room['id']
    assert Decimal(data['full_price']) == Decimal('3000')
    for key, value in booking_base_data.items():
        assert value == data[key]


@pytest.mark.asyncio
async def test_get_bookings(client, auth_headers, created_organization, created_property, created_room, created_bookings):
    response = await client.get(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_room['id']}/bookings',
        headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.asyncio
async def test_update_booking(client, auth_headers, created_organization, created_property, created_room, created_booking):
    response = await client.patch(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_room['id']}/bookings/{created_booking['id']}',
        json=booking_update_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == created_booking['id']
    assert Decimal(data['full_price']) == Decimal('2700')
    for key, value in booking_update_data.items():
        assert value == data[key]


@pytest.mark.asyncio
async def test_delete_booking(client, auth_headers, created_organization, created_property, created_room, created_booking):
    response = await client.delete(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_room['id']}/bookings/{created_booking['id']}',
        headers=auth_headers
    )
    assert response.status_code == 204
