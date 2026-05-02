from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from werkzeug.security import generate_password_hash, check_password_hash
from jose import jwt
from datetime import datetime, timedelta

from user.models import User
from user.schemas import SignUpSchema, LoginSchema, Settings
from database import get_db

router = APIRouter(prefix="/users", tags=["users"])

settings = Settings()
SECRET_KEY = settings.auth_secret_key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


def create_access_token(subject: str):
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": subject, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(subject: str):
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    return jwt.encode({"sub": subject, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


@router.post("/signup", status_code=201)
async def signup(user: SignUpSchema, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == user.username))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Bu username band")

    result = await db.execute(select(User).where(User.email == user.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Bu email band")

    new_user = User(
        username=user.username,
        first_name=user.first_name,
        email=user.email,
        password=generate_password_hash(user.password),
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return {"status": "success", "username": new_user.username, "password": new_user.password}


@router.post("/login", status_code=200)
async def login(data: LoginSchema, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == data.username))
    db_user = result.scalars().first()

    if not db_user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    if not check_password_hash(db_user.password, data.password):
        raise HTTPException(status_code=401, detail="Parol xato")

    return {
        "status": 200,
        "message": "Kirish muvaffaqiyatli",
        "access_token": create_access_token(subject=db_user.username),
        "refresh_token": create_refresh_token(subject=db_user.username),
    }