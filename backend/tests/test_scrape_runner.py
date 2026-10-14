from sqlalchemy import select

from app.models import JobPosting
from app.services.job_sync import sync_jobs
from app.services.scrape_runner import run_scrape_for_company
from conftest import make_test_company


def fake_fetch_jobs(board_token, user_agent):
    raise PermissionError("Blocked for test")


def test_run_scrape_for_company_failed_scrape_does_not_deactivate_jobs(session, monkeypatch):
    # Arrange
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

    monkeypatch.setattr("app.scrapers.greenhouse.fetch_jobs", fake_fetch_jobs)

    # Act
    scrape_run = run_scrape_for_company(session, company)

    # Assert
    all_jobs = session.scalars(
        select(JobPosting).where(JobPosting.company_id == company.id)
    ).all()

    backend_job = None
    for job in all_jobs:
        if job.external_job_id == "1001":
            backend_job = job

    data_job = None
    for job in all_jobs:
        if job.external_job_id == "1002":
            data_job = job

    assert backend_job.is_active == True
    assert data_job.is_active == True
    assert len(all_jobs) == 2
    assert scrape_run.status == 'blocked'


def test_run_scrape_for_company_unsupported_ats_records_error(session):
    # Arrange
    company = make_test_company(session, ats_platform="workday")

    # Act
    scrape_run = run_scrape_for_company(session, company)

    # Assert
    assert scrape_run.status == 'error'
    assert "Unsupported ATS" in scrape_run.error_message


def test_run_scrape_for_company_uses_lever_scraper_for_lever_companies(session, monkeypatch):
    # Arrange
    company = make_test_company(
        session,
        ats_platform="lever",
        careers_url="https://jobs.lever.co/testco",
        board_token="testco",
    )

    def fake_lever_fetch_jobs(board_token, user_agent):
        return [
            {
                "id": "abc-123",
                "text": "Backend Engineer",
                "categories": {"location": "Remote", "department": "Engineering"},
                "hostedUrl": "https://jobs.lever.co/testco/abc-123",
            },
        ]

    monkeypatch.setattr("app.scrapers.lever.fetch_jobs", fake_lever_fetch_jobs)

    # Act
    scrape_run = run_scrape_for_company(session, company)

    # Assert
    assert scrape_run.status == 'success'
    assert scrape_run.jobs_found == 1
    assert scrape_run.new_jobs == 1