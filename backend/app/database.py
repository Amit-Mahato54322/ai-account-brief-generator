import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import Session, declarative_base, sessionmaker


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is missing. Add your Supabase PostgreSQL connection string to backend/.env."
    )


def _build_engine_url(database_url: str) -> URL:
    url = make_url(database_url)
    if "pgbouncer" not in url.query:
        return url

    # Supabase pooler examples may include pgbouncer=true, but psycopg2/libpq
    # rejects it as an unknown DSN parameter.
    query = dict(url.query)
    query.pop("pgbouncer", None)
    return url.set(query=query)


engine = create_engine(_build_engine_url(DATABASE_URL), pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
