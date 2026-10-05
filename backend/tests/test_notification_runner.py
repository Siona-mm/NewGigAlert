from datetime import datetime, timezone

from sqlalchemy import select

from app.models import Company, JobPosting, ScrapeRun
from app.services.job_sync import sync_jobs
from app.services.notification_runner import notify_new_jobs
import app.services.notification_runner as notification_runner_module
from conftest import make_test_company


def test_notify_new_jobs_first_scrape_marks_notified_without_sending_email(
    session, monkeypatch
):
    # Arrange
    company = make_test_company(session)

    # Exactly one scrape_runs row -> this is "the first scrape"
    session.add(
        ScrapeRun(
            company_id=company.id,
            started_at=datetime.now(timezone.utc),
            status="success",
        )
    )
    session.commit()

    scraped_jobs = [
        {
            "external_job_id": "1001",
            "title": "Backend Engineer",
            "location": "Remote",
            "department": "Engineering",
            "url": "https://boards.greenhouse.io/testco/jobs/1001",
        },
    ]
    sync_jobs(session, company, scraped_jobs)
    session.commit()

    emails_sent = []

    def fake_send_email(subject, body):
        emails_sent.append((subject, body))

    monkeypatch.setattr(
        notification_runner_module, "send_email", fake_send_email
    )

    # Act
    notify_new_jobs(session, company)

    # Assert
    assert emails_sent == []

    job = session.scalars(
        select(JobPosting).where(JobPosting.company_id == company.id)
    ).all()[0]
    assert job.notified is True


def test_notify_new_jobs_later_scrape_sends_email_and_marks_notified(
    session, monkeypatch
):
    # Arrange
    company = make_test_company(session)

    # Two scrape_runs rows -> this is NOT the first scrape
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

    scraped_jobs = [
        {
            "external_job_id": "1001",
            "title": "Backend Engineer",
            "location": "Remote",
            "department": "Engineering",
            "url": "https://boards.greenhouse.io/testco/jobs/1001",
        },
    ]
    sync_jobs(session, company, scraped_jobs)
    session.commit()

    emails_sent = []

    def fake_send_email(subject, body):
        emails_sent.append((subject, body))

    monkeypatch.setattr(
        notification_runner_module, "send_email", fake_send_email
    )

    # Act
    notify_new_jobs(session, company)

    # Assert
    assert len(emails_sent) == 1
    subject, body = emails_sent[0]
    assert "Backend Engineer" in body

    job = session.scalars(
        select(JobPosting).where(JobPosting.company_id == company.id)
    ).all()[0]
    assert job.notified is True