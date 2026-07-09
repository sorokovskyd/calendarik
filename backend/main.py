from fastapi import FastAPI
from backend.api.v1.routers import organizations, properties, rooms, bookings

app = FastAPI()

app.include_router(organizations.router)
app.include_router(properties.router, prefix='/organizations/{org_id}')
app.include_router(rooms.router, prefix='/organizations/{org_id}/properties/{pr_id}')
app.include_router(bookings.router, prefix='/organizations/{org_id}/properties/{pr_id}/rooms/{room_id}')
