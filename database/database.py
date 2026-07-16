from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker , scoped_session
from core.env import env
from sqlalchemy.orm import Session

DATABASE_URL = (
    f"postgresql+psycopg://{env.DB_USER}:{env.DB_PASSWORD}"
    f"@{env.DB_HOST}:{env.DB_PORT}/{env.DB_NAME}"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=engine,
            )

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()