import pytest
from datetime import datetime, timezone


@pytest.mark.asyncio
async def test_create_property(client, auth_headers, created_organization):
    response = await client.post(
        f'/api/organizations/{created_organization['id']}/properties',
        json={
            'name': 'Тестовое property',
            'description': 'Тестовый description',
            'address': 'Тестовый address'
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    print(data['created_at'])
    assert data['id'] == 1
    assert data['name'] == 'Тестовое property'
    assert data['description'] == 'Тестовый description'
    assert data['address'] == 'Тестовый address'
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
    assert data['id'] == 1
    assert data['name'] == 'Тестовое property'
    assert data['description'] == 'Тестовый description'
    assert data['address'] == 'Тестовый address'
    assert data['is_active'] == True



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
    new_data = [
        ('name', 'Новое тестовое property'),
        ('description', 'Новое тестовое description'),
        ('address', 'Новый тестовый address'),
        ('is_active', False)
    ]
    response = await client.patch(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}',
        json={key: value for key, value in new_data},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    for key, value in new_data:
        assert data[key] == value


@pytest.mark.asyncio
async def test_delete_property(client, auth_headers, created_organization, created_property):
    response = await client.delete(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}',
        headers=auth_headers
    )
    assert response.status_code == 204
