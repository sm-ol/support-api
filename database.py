from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from config import settings

DATABASE_URL = settings.database_url
engine = create_engine(DATABASE_URL)

class Base(DeclarativeBase):
    pass