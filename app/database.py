
from sqlalchemy import create_engine

from sqlalchemy.orm import  sessionmaker , declarative_base , Session
from sqlalchemy.testing import future
from .config import settings

SQLALCHEMY_DB_URL = settings.database_url


engine = create_engine(
    SQLALCHEMY_DB_URL ,
    connect_args={"check_same_thread" : False} ,
    future=True ,
    echo=False
)

SessionLocal = sessionmaker(
    bind=engine ,
    autoflush=False ,
    future =True
)


Base = declarative_base()

def get_db() -> Session:
    db = SessionLocal()
    try:
        # db:Session = Depends(get_db)
        yield  db
    finally:
        db.close()