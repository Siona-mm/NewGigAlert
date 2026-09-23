import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import DATABASE_URL
from app.models import Company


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


def make_test_company(session, **overrides):
    defaults = {
        "name": "Test Co",
        "careers_url": "https://boards.greenhouse.io/testco",
        "board_token": "testco",
    }
    defaults.update(overrides)
    company = Company(**defaults)
    session.add(company)
    session.commit()
    return company