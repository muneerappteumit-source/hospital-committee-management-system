import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Load environment variables from the project root.
PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")


# Validate required database settings.
required_settings = [
    "DB_USER",
    "DB_PASSWORD",
    "DB_HOST",
    "DB_NAME",
]

missing_settings = [
    setting
    for setting in required_settings
    if not os.getenv(setting)
]

if missing_settings:
    raise RuntimeError(
        "Missing required database settings: "
        + ", ".join(missing_settings)
    )


# Build the MySQL connection URL.
database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME"),
)


# Create the database engine.
engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=3600,
)


# Shared SQLAlchemy model base.
class Base(DeclarativeBase):
    pass


# Database session factory.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


# Provide database sessions to application components.
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
