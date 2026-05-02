from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from jose import jwt, JWTError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from post.models import Post
from post.schemas import PostCreateSchema, PostUpdateSchema, PostResponseSchema
from user.models import User
from user.schemas import Settings
from database import get_db

router = APIRouter(prefix="/posts", tags=["posts"])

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


@router.get("/", response_model=List[PostResponseSchema])
async def get_posts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post))
    posts = result.scalars().all()
    return posts


@router.get("/get/{post_id}", response_model=PostResponseSchema)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalars().first()
    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")
    return post


@router.post("/create", response_model=PostResponseSchema, status_code=201)
async def create_post(
    data: PostCreateSchema,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)

    new_post = Post(
        title=data.title,
        content=data.content,
        image=data.image,
        user_id=user.id,
    )
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)
    return new_post


@router.put("/update/{post_id}", response_model=PostResponseSchema)
async def update_post(
    post_id: int,
    data: PostUpdateSchema,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)

    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalars().first()
    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")
    if post.user_id != user.id:
        raise HTTPException(status_code=403, detail="Bu postni tahrirlash huquqingiz yo'q")

    if data.title is not None:
        post.title = data.title
    if data.content is not None:
        post.content = data.content
    if data.image is not None:
        post.image = data.image

    await db.commit()
    await db.refresh(post)
    return post


@router.delete("/delete/{post_id}", status_code=204)
async def delete_post(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)

    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalars().first()
    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")
    if post.user_id != user.id:
        raise HTTPException(status_code=403, detail="Bu postni o'chirish huquqingiz yo'q")

    await db.delete(post)
    await db.commit()


@router.get("/my/posts", response_model=List[PostResponseSchema])
async def get_my_posts(
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)

    result = await db.execute(select(Post).where(Post.user_id == user.id))
    posts = result.scalars().all()
    return posts