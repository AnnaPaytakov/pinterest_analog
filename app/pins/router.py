from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.dependencies import CurrentUserDep, SessionDep
from app.pins.models import Pin
from app.pins.schemas import PinCreate, PinOut, PinUpdate
from app.users.models import User

router = APIRouter(prefix="/pins", tags=["Пины"])


async def get_pin_or_404(session: AsyncSession, pin_id: int) -> Pin:
    query = select(Pin).options(joinedload(Pin.author)).where(Pin.id == pin_id)
    pin = await session.scalar(query)
    if pin is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пин не найден")
    return pin


async def get_own_pin(session: AsyncSession, pin_id: int, user: User) -> Pin:
    pin = await get_pin_or_404(session, pin_id)
    if pin.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Это не ваш пин")
    return pin


@router.get("", response_model=list[PinOut])
async def get_pins(
    session: SessionDep,
    user_id: int | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    query = select(Pin).options(joinedload(Pin.author))
    if user_id is not None:
        query = query.where(Pin.user_id == user_id)
    query = query.order_by(Pin.id.desc()).limit(limit).offset(offset)
    result = await session.scalars(query)
    return result.all()


@router.get("/{pin_id}", response_model=PinOut)
async def get_pin(pin_id: int, session: SessionDep):
    return await get_pin_or_404(session, pin_id)


@router.post("", response_model=PinOut, status_code=status.HTTP_201_CREATED)
async def create_pin(data: PinCreate, user: CurrentUserDep, session: SessionDep):
    pin = Pin(**data.model_dump(), author=user)
    session.add(pin)
    await session.commit()
    return pin


@router.patch("/{pin_id}", response_model=PinOut)
async def update_pin(pin_id: int, data: PinUpdate, user: CurrentUserDep, session: SessionDep):
    pin = await get_own_pin(session, pin_id, user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(pin, field, value)
    await session.commit()
    return pin


@router.delete("/{pin_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_pin(pin_id: int, user: CurrentUserDep, session: SessionDep):
    pin = await get_own_pin(session, pin_id, user)
    await session.delete(pin)
    await session.commit()