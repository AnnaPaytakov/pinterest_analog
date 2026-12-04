from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import SessionDep
from app.pins.models import Pin
from app.pins.schemas import PinCreate, PinOut, PinUpdate

router = APIRouter(prefix="/pins", tags=["Пины"])


async def get_pin_or_404(session: AsyncSession, pin_id: int) -> Pin:
    pin = await session.get(Pin, pin_id)
    if pin is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пин не найден")
    return pin


@router.get("", response_model=list[PinOut])
async def get_pins(
    session: SessionDep,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    query = select(Pin).order_by(Pin.id.desc()).limit(limit).offset(offset)
    result = await session.scalars(query)
    return result.all()


@router.get("/{pin_id}", response_model=PinOut)
async def get_pin(pin_id: int, session: SessionDep):
    return await get_pin_or_404(session, pin_id)


@router.post("", response_model=PinOut, status_code=status.HTTP_201_CREATED)
async def create_pin(data: PinCreate, session: SessionDep):
    pin = Pin(**data.model_dump())
    session.add(pin)
    await session.commit()
    await session.refresh(pin)
    return pin


@router.patch("/{pin_id}", response_model=PinOut)
async def update_pin(pin_id: int, data: PinUpdate, session: SessionDep):
    pin = await get_pin_or_404(session, pin_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(pin, field, value)
    await session.commit()
    return pin


@router.delete("/{pin_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_pin(pin_id: int, session: SessionDep):
    pin = await get_pin_or_404(session, pin_id)
    await session.delete(pin)
    await session.commit()