import pytest


@pytest.mark.asyncio
async def test_create_organization(client, auth_headers):
    response = await client.post(
        '/api/organizations',
        json={'name': 'Тестовый дом'},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()['name'] == 'Тестовый дом'


@pytest.mark.asyncio
async def test_get_organization(client, auth_headers, created_organization):
    response = await client.get(
        f'/api/organizations/{created_organization['id']}',
        headers=auth_headers
        )
    assert response.status_code == 200
    assert response.json() == {
        'id': 1,
        'name': 'Тестовый дом',
        }


@pytest.mark.asyncio
async def test_get_organizations(client, auth_headers, created_organizations):
    response = await client.get(
        '/api/organizations',
        headers=auth_headers
        )
    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.asyncio
async def test_update_organization(client, auth_headers, created_organization):
    response = await client.patch(
        f'api/organizations/{created_organization['id']}',
        json={'name': 'Новое имя организации'},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json() == {
        'id': 1,
        'name': 'Новое имя организации'
        }


@pytest.mark.asyncio
async def test_delete_organization(client, auth_headers, created_organization):
    response = await client.delete(
        f'api/organizations/{created_organization['id']}',
        headers=auth_headers
    )
    assert response.status_code == 204
