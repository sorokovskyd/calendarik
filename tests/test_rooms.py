import pytest
from decimal import Decimal

from .data import room_base_data, room_update_data


@pytest.mark.asyncio
async def test_create_room(client, auth_headers, created_organization, created_property):
    response = await client.post(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms',
        json=room_base_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert 'id' in data
    assert data['is_active'] is True
    for key, value in room_base_data.items():
        if key == "price_per_night":
            assert Decimal(data[key]) == Decimal(value)
        else:
            assert value == data[key]


@pytest.mark.asyncio
async def test_get_room(client, auth_headers, created_organization, created_property, created_room):
    response = await client.get(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_room['id']}',
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert 'id' in data
    assert data['is_active'] is True
    for key, value in room_base_data.items():
        if key == "price_per_night":
            assert Decimal(data[key]) == Decimal(value)
        else:
            assert value == data[key]


@pytest.mark.asyncio
async def test_get_rooms(client, auth_headers, created_organization, created_property, created_rooms):
    response = await client.get(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms',
        headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.asyncio
async def test_update_room(client, auth_headers, created_organization, created_property, created_room):
    response = await client.patch(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_property['id']}',
        json=room_update_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == 1
    for key, value in room_update_data.items():
        if key == "price_per_night":
            assert Decimal(data[key]) == Decimal(value)
        else:
            assert value == data[key]


@pytest.mark.asyncio
async def test_delete_room(client, auth_headers, created_organization, created_property, created_room):
    response = await client.delete(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_property['id']}',
        headers=auth_headers
    )
    assert response.status_code == 204
