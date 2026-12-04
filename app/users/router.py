from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import or_, select

from app.config import settings
from app.dependencies import CurrentUserDep, SessionDep
from app.users.models import User
from app.users.schemas import UserCreate, UserLogin, UserMe, UserOut
from app.users.security import create_access_token, hash_password, verify_password


router = APIRouter(prefix="/auth", tags=["Авторизация"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate, session: SessionDep):
    existing_user = await session.scalar(
        select(User).where(or_(User.email == data.email, User.username == data.username))
    )
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким email или username уже существует",
        )

    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

@router.post("/login")
async def login(data: UserLogin, response: Response, session: SessionDep):
    user = await session.scalar(select(User).where(User.email == data.email))
    if user is None or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный email или пароль"
        )

    token = create_access_token(user.id)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    return {"message": "Вы вошли"}


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Вы вышли"}


@router.get("/me", response_model=UserMe)
async def me(user: CurrentUserDep):
    return user