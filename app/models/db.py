# app/models/db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = None
SessionLocal = None
Base = declarative_base()

def init_db_sqlite(sqlite_path: str):
    global engine, SessionLocal
    engine = create_engine(f"sqlite:///{sqlite_path}", connect_args={"check_same_thread": False}, future=True)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    # IMPORTANT: import models so Base.metadata knows them
    from .sqlite_repo import User, History, Reminder  # noqa: F401

    Base.metadata.create_all(bind=engine)

def get_session():
    if SessionLocal is None:
        raise RuntimeError("DB not initialized. Call Repo.init() early.")
    return SessionLocal()
