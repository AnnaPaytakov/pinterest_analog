from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, status

from app.pins.schemas import PinCreate, PinOut, PinUpdate

router = APIRouter(prefix="/pins", tags=["Пины"])

# Временное хранилище вместо базы. Живёт, пока работает сервер.
pins_db: list[dict] = []
next_id = 1


def get_pin_or_404(pin_id: int) -> dict:
    for pin in pins_db:
        if pin["id"] == pin_id:
            return pin
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пин не найден")


@router.get("", response_model=list[PinOut])
def get_pins(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    newest_first = pins_db[::-1]
    return newest_first[offset : offset + limit]


@router.get("/{pin_id}", response_model=PinOut)
def get_pin(pin_id: int):
    return get_pin_or_404(pin_id)


@router.post("", response_model=PinOut, status_code=status.HTTP_201_CREATED)
def create_pin(data: PinCreate):
    global next_id
    pin = {
        "id": next_id,
        **data.model_dump(),
        "created_at": datetime.now(timezone.utc),
    }
    pins_db.append(pin)
    next_id += 1
    return pin


@router.patch("/{pin_id}", response_model=PinOut)
def update_pin(pin_id: int, data: PinUpdate):
    pin = get_pin_or_404(pin_id)
    pin.update(data.model_dump(exclude_unset=True))
    return pin


@router.delete("/{pin_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pin(pin_id: int):
    pin = get_pin_or_404(pin_id)
    pins_db.remove(pin)