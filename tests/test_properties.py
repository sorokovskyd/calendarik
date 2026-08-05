import pytest

from datetime import datetime, timezone
from .data import property_base_data, property_update_data

@pytest.mark.asyncio
async def test_create_property(client, auth_headers, created_organization):
    response = await client.post(
        f'/api/organizations/{created_organization['id']}/properties',
        json=property_base_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert 'id' in data
    assert data['is_active'] == True
    for key, value in property_base_data.items():
        assert value == data[key]
    created_at = datetime.fromisoformat(data['created_at'])
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    now = datetime.now(timezone.utc)
    assert (now - created_at).total_seconds() < 5


@pytest.mark.asyncio
async def test_get_property(client, auth_headers, created_organization, created_property):
    response = await client.get(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}',
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert 'id' in data
    for key, value in property_base_data.items():
        assert value == data[key]



@pytest.mark.asyncio
async def test_get_properties(client, auth_headers, created_organization, created_properties):
    response = await client.get(
        f'/api/organizations/{created_organization['id']}/properties',
        headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.asyncio
async def test_update_property(client, auth_headers, created_organization, created_property):
    response = await client.patch(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}',
        json=property_update_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == created_property['id']
    for key, value in property_update_data.items():
        assert value == data[key]


@pytest.mark.asyncio
async def test_delete_property(client, auth_headers, created_organization, created_property):
    response = await client.delete(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}',
        headers=auth_headers
    )
    assert response.status_code == 204
