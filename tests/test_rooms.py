import pytest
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
        value == data[key]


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
        value == data[key]
