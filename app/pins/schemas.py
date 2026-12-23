from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.users.schemas import UserShort

class PinCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    image_url: str
    link: str | None = None


class PinUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    link: str | None = None

    @field_validator("title")
    @classmethod
    def title_not_null(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("title нельзя сделать пустым")
        return value


class PinOut(PinCreate):
    id: int
    author: UserShort
    created_at: datetime