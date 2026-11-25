import os

os.environ["DATABASE_URL"] = "sqlite:///test_support.db"

import pytest
from main import app
from database import Base, engine

@pytest.fixture(autouse=True)
def clean_database():
    if engine.url.database != "test_support.db":
        raise RuntimeError("Очистка разрешена только для тестовой базы")

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)