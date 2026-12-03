from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from pathlib import Path

DOSSIER_PROJET = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{(DOSSIER_PROJET / 'capitalcompass.db').as_posix()}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass

def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()