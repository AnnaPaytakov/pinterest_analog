from fastapi import FastAPI

from app.pins.router import router as pins_router
from app.users.router import router as users_router

app = FastAPI(title="Pinterest Analog")

app.include_router(users_router)
app.include_router(pins_router)