import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine,inspect,text,URL
from sqlalchemy.exc import SQLAlchemyError

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

# Database configuration
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

required_variables = {
    "DB_HOST": DB_HOST,
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
    "DB_NAME": DB_NAME
}

missing_variables = [
    key for key, value in required_variables.items()
    if not value
]

if missing_variables:
    raise ValueError(
        f"missing database environment variables: {missing_variables}"
    )

database_url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME
)

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False
)

def test_database_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT DATABASE()")
            )
            database_name = result.scalar()
            print(f"connected database : {database_name}")

            return True
    except SQLAlchemyError as e:
        print(f"database connection failed : {e}")
        return False
    