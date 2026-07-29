from contextlib import asynccontextmanager
from fastapi import FastAPI
from backend.api.v1.routers import (
    organizations, properties, rooms, bookings, users, auth, memberships
)
from backend.database import engine
from backend.models.models import Base


app = FastAPI()

app.include_router(organizations.router, prefix='/api')
app.include_router(properties.router, prefix='/api/organizations/{org_id}')
app.include_router(rooms.router, prefix='/api/organizations/{org_id}/properties/{pr_id}')
app.include_router(bookings.router, prefix='/api/organizations/{org_id}/properties/{pr_id}/rooms/{room_id}')
app.include_router(auth.router, prefix='/api/auth')
app.include_router(users.router, prefix='/api')
app.include_router(memberships.router, prefix='/api/organizations/{org_id}')
