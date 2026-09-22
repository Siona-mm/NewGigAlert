import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import DATABASE_URL


@pytest.fixture
def session():
    engine = create_engine(DATABASE_URL)
    connection = engine.connect()
    transaction = connection.begin()  # outer transaction

    SessionLocal = sessionmaker(bind=connection)
    db_session = SessionLocal()

    yield db_session

    db_session.close()
    transaction.rollback()  # undoes everything, even committed changes
    connection.close()