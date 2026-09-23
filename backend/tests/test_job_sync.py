from sqlalchemy import select

from app.models import Company, JobPosting
from app.services.job_sync import sync_jobs


def test_sync_jobs_first_scrape_marks_everything_new(session):
    # Arrange
    company = Company(
        name="Test Co",
        careers_url="https://boards.greenhouse.io/testco",
    )
    session.add(company)
    session.commit()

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


    # Act
    sync_jobs(session, company, scraped_jobs)
    session.commit()

    # Assert
    all_jobs = session.scalars(
        select(JobPosting).where(
            JobPosting.company_id == company.id
        )
    ).all()

    backend_job = None
    for job in all_jobs:
        if job.external_job_id == "1001":
            backend_job=job

    assert len(all_jobs) == 2
    assert backend_job.title == "Backend Engineer"
    assert backend_job.is_active == True
    assert backend_job.notified == False
    assert backend_job.first_seen_at is not None
    pass



def test_sync_jobs_second_identical_scrape_creates_no_new_jobs(session):
    # Arrange
    company = Company(
        name="Test Co",
        careers_url="https://boards.greenhouse.io/testco",
    )
    session.add(company)
    session.commit()

    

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
        select(JobPosting).where(
            JobPosting.company_id == company.id
        )
    ).all()

    ids_before = {job.id for job in all_jobs}

    #Act
    sync_jobs(session, company, scraped_jobs)
    session.commit()

    all_jobs1 = session.scalars(
        select(JobPosting).where(
            JobPosting.company_id == company.id
        )
    ).all()

    ids_after = {job.id for job in all_jobs1}

    #Assert
    assert ids_before == ids_after

    