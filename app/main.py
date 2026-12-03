from fastapi import FastAPI

from app.pins.router import router as pins_router

app = FastAPI(title="Pinterest Analog")

app.include_router(pins_router)

@app.get("/")
def root():
    return {"message": "Привет, это мой Pinterest!"}