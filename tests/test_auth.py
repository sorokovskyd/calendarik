import pytest


@pytest.mark.asyncio
async def test_registration(client):
    response = await client.post('/api/auth/register', json={
        'email': 'test@gmail.com',
        'password': 'testpassword123'
    })
    assert response.status_code == 200
    assert response.json()['email'] == 'test@gmail.com'


@pytest.mark.asyncio
async def test_login(client):
    await client.post('/api/auth/register', json={
        'email': 'test@gmail.com',
        'password': 'testpassword123'
    })
    response = await client.post('/api/auth/login', json={
        'email': 'test@gmail.com',
        'password': 'testpassword123'
    })

    assert response.status_code == 200


@pytest.mark.asyncio
async def test_refresh(client):
    await client.post('/api/auth/register', json={
        'email': 'test@gmail.com',
        'password': 'testpassword123'
    })
    response = await client.post('/api/auth/login', json={
        'email': 'test@gmail.com',
        'password': 'testpassword123'
    })

    refresh_token = response.json()['refresh_token']

    refresh_response = await client.post('/api/auth/refresh', json={
        'refresh_token': refresh_token
    })

    assert refresh_response.status_code == 200
