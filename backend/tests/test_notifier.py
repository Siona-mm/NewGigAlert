from sqlalchemy import select

from app.models import Company, JobPosting
from app.services.job_sync import sync_jobs
from app.services.notifier import get_unnotified_jobs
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

    #Qitu oe boj mark manualisht ni Job, tu ja bo notified=True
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


