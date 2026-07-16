from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.middleware.auth import auth_middleware
from database.init_db import init_db
from core.env import env
from api import router
import core.audit

init_db()

app = FastAPI()

app.middleware("http")(auth_middleware)


app.add_middleware(
    CORSMiddleware,
    allow_origins=env.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/uploads",
    StaticFiles(directory="uploads", check_dir=False),
    name="uploads",
)

app.include_router(
    router,
    prefix=env.API_PREFIX,
)