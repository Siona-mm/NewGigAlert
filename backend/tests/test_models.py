from datetime import datetime, timezone

from sqlalchemy import select

from app.models import JobPosting, ScrapeRun
from app.services.job_sync import sync_jobs
from conftest import make_test_company


def test_deleting_company_deletes_its_jobs_and_scrape_runs(session):
    # Arrange
    company = make_test_company(session)
    company_id = company.id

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

    session.add(
        ScrapeRun(
            company_id=company_id,
            started_at=datetime.now(timezone.utc),
            status="success",
        )
    )
    session.commit()

    # Act
    session.delete(company)
    session.commit()

    # Assert
    remaining_jobs = session.scalars(
        select(JobPosting).where(JobPosting.company_id == company_id)
    ).all()
    remaining_runs = session.scalars(
        select(ScrapeRun).where(ScrapeRun.company_id == company_id)
    ).all()

    assert remaining_jobs == []
    assert remaining_runs == []