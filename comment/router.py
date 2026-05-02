from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from jose import jwt, JWTError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from comment.models import Comment
from comment.schemas import CommentCreateSchema, CommentUpdateSchema, CommentResponseSchema
from post.models import Post
from user.models import User
from user.schemas import Settings
from database import get_db

router = APIRouter(prefix="/comments", tags=["comments"])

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


@router.get("/get/{post_id}", response_model=List[CommentResponseSchema])
async def get_comments(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalars().first()
    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")

    result = await db.execute(select(Comment).where(Comment.post_id == post_id))
    comments = result.scalars().all()
    return comments


@router.post("/create{post_id}", response_model=CommentResponseSchema, status_code=201)
async def create_comment(
    post_id: int,
    data: CommentCreateSchema,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)

    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalars().first()
    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")

    new_comment = Comment(
        text=data.text,
        user_id=user.id,
        post_id=post_id,
    )
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)
    return new_comment


@router.put("/update/{comment_id}", response_model=CommentResponseSchema)
async def update_comment(
    comment_id: int,
    data: CommentUpdateSchema,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)

    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalars().first()
    if not comment:
        raise HTTPException(status_code=404, detail="Izoh topilmadi")
    if comment.user_id != user.id:
        raise HTTPException(status_code=403, detail="Bu izohni tahrirlash huquqingiz yo'q")

    if data.text is not None:
        comment.text = data.text

    await db.commit()
    await db.refresh(comment)
    return comment


@router.delete("/delete/{comment_id}", status_code=204)
async def delete_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)

    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalars().first()
    if not comment:
        raise HTTPException(status_code=404, detail="Izoh topilmadi")
    if comment.user_id != user.id:
        raise HTTPException(status_code=403, detail="Bu izohni o'chirish huquqingiz yo'q")

    await db.delete(comment)
    await db.commit()


@router.get("/my/comments", response_model=List[CommentResponseSchema])
async def get_my_comments(
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    user = await get_user_from_db(current_user, db)
    result = await db.execute(select(Comment).where(Comment.user_id == user.id))
    comments = result.scalars().all()
    return comments