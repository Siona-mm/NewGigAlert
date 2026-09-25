from sqlalchemy import select

from app.models import Company, JobPosting
from app.services.scrape_runner import run_scrape_for_company
from app.services.job_sync import sync_jobs
from conftest import make_test_company



def fake_fetch_jobs(board_token, user_agent):
    raise PermissionError("Blocked for test")


def test_run_scrape_for_company_failed_scrape_does_not_deactivate_jobs(session, monkeypatch):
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

    monkeypatch.setattr("app.services.scrape_runner.fetch_jobs", fake_fetch_jobs)


    #Act
    scrape_run = run_scrape_for_company(session, company)


    #Assert
    all_jobs = session.scalars(
        select(JobPosting).where(
            JobPosting.company_id == company.id
        )
    ).all()


    backend_job1 = None
    for job in all_jobs:
        if job.external_job_id == "1001":
            backend_job1=job

    backend_job2 = None
    for job in all_jobs:
        if job.external_job_id == "1002":
            backend_job2=job

    assert backend_job1.is_active == True
    assert backend_job2.is_active == True
    assert len(all_jobs) == 2
    assert scrape_run.status == 'blocked'
