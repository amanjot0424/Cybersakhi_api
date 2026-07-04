from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config import settings

# Adjusting connect_args specifically for SQLite engine thread pools
DATABASE_URL = settings.DATABASE_URL
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Configuration of local, short-lived transactional database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependency Injector function to provision clean database session contexts.
    Automatically handles session closing when requests close.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()