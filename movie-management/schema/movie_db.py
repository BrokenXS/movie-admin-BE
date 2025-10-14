from sqlmodel import SQLModel, create_engine, Session
from typing import Generator
from functools import lru_cache
import os
@lru_cache
def resolved_database_url() -> str:
    # Priority: explicit DATABASE_URL else compose from parts
    direct = os.getenv("DATABASE_URL")
    if direct:
        return direct
    user = os.getenv("POSTGRES_USER", "admin")
    password = os.getenv("POSTGRES_PASSWORD", "admin123")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "movies_db")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"

class MovieDatabase:
    def __init__(self):
        self.DATABASE_URL = resolved_database_url()
        self.engine = create_engine(self.DATABASE_URL, echo=os.getenv("APP_ENV", "development") == "development")

    def get_session(self) -> Generator[Session, None, None]:
        with Session(self.engine) as session:
            yield session

    def create_db_and_tables(self):
        SQLModel.metadata.create_all(self.engine)
db = MovieDatabase()

