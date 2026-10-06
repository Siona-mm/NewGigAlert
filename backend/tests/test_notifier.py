from sqlalchemy import select

from datetime import datetime, timezone
from app.models import Company, JobPosting, ScrapeRun
from app.services.job_sync import sync_jobs
from app.services.notifier import get_unnotified_jobs, check_number_of_scrapes, format_new_jobs_email, send_email
from conftest import make_test_company


def test_get_unnotified_jobs_returns_only_unnotified(session):
    #Arrange
    company = make_test_company(session)

    scraped_jobs = [
        {
            "external_job_id": "1001",
            "title": "Backend Engineer",
            "location": "Remote",
            "department": "Engineering",
            "url": "https://boards.greenhouse.io/testco/jobs/1001",
        },
        {
            "external_job_id": "1002",
            "title": "Data Analyst",
            "location": "New York",
            "department": "Data",
            "url": "https://boards.greenhouse.io/testco/jobs/1002",
        },
    ]

    sync_jobs(session, company, scraped_jobs)
    session.commit()

    all_jobs = session.scalars(
        select(JobPosting).where(JobPosting.company_id == company.id)
    ).all()

    already_notified_job = next(
        job for job in all_jobs if job.external_job_id == "1001"
    )
    already_notified_job.notified = True
    session.commit()

    #Act

    unnotified_jobs = get_unnotified_jobs(session, company)

    unnotified_job = None
    for job in unnotified_jobs:
        if job.external_job_id == '1002':
            unnotified_job = job


    #Assert
    assert len(unnotified_jobs) == 1
    assert unnotified_job.notified == False


def test_check_number_of_scrapes_returns_correct_count(session):
    #Arrange
    company = make_test_company(session)

    session.add(
        ScrapeRun(
            company_id=company.id,
            started_at=datetime.now(timezone.utc),
            status="success",
        )
    )
    session.add(
        ScrapeRun(
            company_id=company.id,
            started_at=datetime.now(timezone.utc),
            status="success",
        )
    )
    session.commit()

    #Act

    number_of_scrapes = check_number_of_scrapes(session, company)

    #Assert
    assert number_of_scrapes == 2



def test_format_new_jobs_email_builds_subject_and_body():
    # Arrange
    company = Company(name="TestCo")
    jobs = [
        JobPosting(
            title="Backend Engineer",
            location="Remote",
            url="https://boards.greenhouse.io/testco/jobs/1001",
        ),
        JobPosting(
            title="Data Analyst",
            location=None,
            url="https://boards.greenhouse.io/testco/jobs/1002",
        ),
    ]

    # Act
    subject, body = format_new_jobs_email(company, jobs)

    # Assert
    assert subject == "2 new jobs at TestCo"
    assert "Backend Engineer" in body
    assert "Data Analyst" in body
    assert "Location not provided" in body



def test_send_email_calls_smtp_with_correct_message(monkeypatch):
    # Arrange
    company = Company(notify_email="test@example.com")

    sent_messages = []

    class FakeSMTP:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def login(self, email, password):
            pass

        def send_message(self, message):
            sent_messages.append(message)

    monkeypatch.setattr("app.services.notifier.smtplib.SMTP_SSL", FakeSMTP)

    # Act
    send_email("Test Subject", "Test Body", company)

    # Assert
    assert len(sent_messages) == 1
    assert sent_messages[0]["Subject"] == "Test Subject"
    assert sent_messages[0]["To"] == "test@example.com"