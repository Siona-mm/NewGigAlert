import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import DATABASE_URL
from app.models import Company


@pytest.fixture
def session():
    engine = create_engine(DATABASE_URL)
    connection = engine.connect()
    transaction = connection.begin() 
    SessionLocal = sessionmaker(bind=connection)
    db_session = SessionLocal()

    yield db_session

    db_session.close()
    transaction.rollback()  
    connection.close()


def make_test_company(session, **overrides):
    defaults = {
        "name": "Test Co",
        "careers_url": "https://boards.greenhouse.io/testco",
        "board_token": "testco",
        "notify_email": "test@example.com",
        "ats_platform": "greenhouse",
    }
    defaults.update(overrides)
    company = Company(**defaults)
    session.add(company)
    session.commit()
    return company