from fastapi import FastAPI
from user.router import router as users_router
from post.router import router as posts_router
from like.router import router as likes_router
from comment.router import router as comments_router
from fastapi_jwt_auth2 import AuthJWT
from user.schemas import Settings

app = FastAPI()
app.include_router(router = users_router)
app.include_router(router = posts_router)
app.include_router(router = likes_router)
app.include_router(router = comments_router)




@AuthJWT.load_config
def get_config():
    return Settings()


@app.get("/")
def test_db():
    return {"message": "Salom"}