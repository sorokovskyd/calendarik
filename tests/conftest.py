import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import inspect, select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from collections.abc import AsyncGenerator

from backend.main import app
from backend.database import get_db
from backend.models.models import Base, User
from .data import (
    organization_base_data, property_base_data,
    room_base_data, booking_base_data
)

DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    DATABASE_URL,
    echo=True
)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        assert session.is_active
        yield session


@pytest.fixture()
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        assert session.is_active
        yield session


@pytest.fixture(autouse=True, scope="function")
async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        table_names = await conn.run_sync(
            lambda sync_conn: set(inspect(sync_conn).get_table_names())
        )
        assert set(Base.metadata.tables) <= table_names
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        table_names = await conn.run_sync(
            lambda sync_conn: set(inspect(sync_conn).get_table_names())
        )
        assert set(Base.metadata.tables).isdisjoint(table_names)


@pytest.fixture
async def client():
    app.dependency_overrides[get_db] = db
    assert app.dependency_overrides[get_db] is db
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as ac:
        assert not ac.is_closed
        yield ac
    app.dependency_overrides.clear()
    assert ac.is_closed
    assert get_db not in app.dependency_overrides


@pytest.fixture
async def auth_headers(client):
    register_response = await client.post('/api/auth/register', json={
        'email': 'test@gmail.com',
        'password': 'testpassword123'
    })
    assert register_response.status_code == 200, register_response.text
    login_response = await client.post('/api/auth/login', json={
        'email': 'test@gmail.com',
        'password': 'testpassword123'
    })
    assert login_response.status_code == 200, login_response.text
    token = login_response.json().get('access_token')
    assert token
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
async def pro_upgrade(db_session):
    query = select(User).where(User.email == 'test@gmail.com')
    result = await db_session.execute(query)
    user = result.scalar_one()
    user.plan = 'pro'
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    assert user.plan == 'pro'


@pytest.fixture
async def created_organization(client, auth_headers):
    response = await client.post(
        '/api/organizations',
        json=organization_base_data,
        headers=auth_headers
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
async def created_organizations(client, auth_headers, pro_upgrade):
    for organization_name in ['Тестовый дом', 'Тестовый дом 2', 'Тестовый дом 3']:
        response = await client.post(
                '/api/organizations',
                json={'name': organization_name},
                headers=auth_headers
            )
        assert response.status_code == 200, response.text


@pytest.fixture
async def created_property(client, auth_headers, created_organization):
    response = await client.post(
        f'/api/organizations/{created_organization['id']}/properties',
        json=property_base_data,
        headers=auth_headers
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
async def created_properties(client, auth_headers, created_organization, pro_upgrade):
    for name, description, address in [
        ('pr1', 'desc1', 'addr1'),
        ('pr2', 'desc2', 'addr2'),
        ('pr3', 'desc3', 'addr3'),
    ]:
        response = await client.post(
            f'/api/organizations/{created_organization['id']}/properties',
            json={
                'name': name,
                'description': description,
                'address': address
            },
            headers=auth_headers
        )
        assert response.status_code == 200, response.text


@pytest.fixture
async def created_room(client, auth_headers, created_organization, created_property):
    response = await client.post(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms',
        json=room_base_data,
        headers=auth_headers
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
async def created_rooms(client, auth_headers, created_organization, created_property, pro_upgrade):
    for name, description, floor, price in [
        ('pr1', 'desc1', 'addr1', 1000),
        ('pr2', 'desc2', 'addr2', 1500),
        ('pr3', 'desc3', 'addr3', 2000),
    ]:
        response = await client.post(
            f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms',
            json={
                'name': name,
                'description': description,
                'floor': 1,
                'price_per_night': price
            },
            headers=auth_headers
        )
        assert response.status_code == 200, response.text


@pytest.fixture
async def created_booking(client, auth_headers, created_organization, created_property, created_room):
    response = await client.post(
        f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_room['id']}/bookings',
        json=booking_base_data,
        headers=auth_headers
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
async def created_bookings(client, auth_headers, created_organization, created_property, created_room):
    for guest_name, check_in, check_out in [
        ('guest1', '2030-01-01', '2030-01-03'),
        ('guest2', '2030-01-03', '2030-01-05'),
        ('guest3', '2030-01-05', '2030-01-07'),
    ]:
        response = await client.post(
            f'/api/organizations/{created_organization['id']}/properties/{created_property['id']}/rooms/{created_room['id']}/bookings',
            json={
                'guest_name': guest_name,
                'check_in': check_in,
                'check_out': check_out
            },
            headers=auth_headers
        )
        assert response.status_code == 200, response.text
