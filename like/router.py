from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from jose import jwt, JWTError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from like.models import Like
from post.models import Post
from user.models import User
from user.schemas import Settings
from database import get_db

router = APIRouter(prefix="/likes", tags=["likes"])

settings = Settings()
SECRET_KEY = settings.auth_secret_key
ALGORITHM = "HS256"
security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token noto'g'ri")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Token noto'g'ri yoki muddati o'tgan")


async def get_user_from_db(username: str, db: AsyncSession):
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    return user


@router.post("/{post_id}", status_code=200)
async def toggle_like(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)

    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalars().first()
    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")

    result = await db.execute(
        select(Like).where(Like.user_id == user.id, Like.post_id == post_id)
    )
    existing_like = result.scalars().first()

    if existing_like:
        await db.delete(existing_like)
        await db.commit()
        return {"status": "unliked", "message": "Like olib tashlandi"}
    else:
        new_like = Like(user_id=user.id, post_id=post_id)
        db.add(new_like)
        await db.commit()
        await db.refresh(new_like)
        return {"status": "liked", "message": "Like qo'shildi"}


@router.get("/{post_id}/count")
async def get_like_count(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalars().first()
    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")

    result = await db.execute(select(Like).where(Like.post_id == post_id))
    likes = result.scalars().all()
    return {"post_id": post_id, "like_count": len(likes)}


@router.get("/my/likes")
async def get_my_likes(
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)
    result = await db.execute(select(Like).where(Like.user_id == user.id))
    likes = result.scalars().all()
    return {"likes": [{"post_id": like.post_id, "liked_at": like.created_at} for like in likes]}