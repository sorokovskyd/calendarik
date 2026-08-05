import pytest
from .data import organization_base_data, organization_update_data

@pytest.mark.asyncio
async def test_create_organization(client, auth_headers):
    response = await client.post(
        '/api/organizations',
        json=organization_base_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert 'id' in data
    for key, value in organization_base_data.items():
        value == data[key]


@pytest.mark.asyncio
async def test_get_organization(client, auth_headers, created_organization):
    response = await client.get(
        f'/api/organizations/{created_organization['id']}',
        headers=auth_headers
        )
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == created_organization['id']
    for key, value in organization_base_data.items():
        value == data[key]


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
        json=organization_update_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == created_organization['id']
    for key, value in organization_update_data.items():
        value == data[key]


@pytest.mark.asyncio
async def test_delete_organization(client, auth_headers, created_organization):
    response = await client.delete(
        f'api/organizations/{created_organization['id']}',
        headers=auth_headers
    )
    assert response.status_code == 204
