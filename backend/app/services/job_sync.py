from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime, timezone


from ..models import Company, JobPosting

def sync_jobs(
    session: Session,
    company: Company,
    scraped_jobs: list[dict],
) -> int:
    now = datetime.now(timezone.utc)

    existing_jobs = session.scalars(
        select(JobPosting).where(
            JobPosting.company_id == company.id
        )
    ).all()

    existing_by_external_id = {
        job.external_job_id: job
        for job in existing_jobs
    }

    seen_external_ids = set()

    new_jobs_count = 0

    for scraped_job in scraped_jobs:
        seen_external_ids.add(scraped_job["external_job_id"])
        if scraped_job["external_job_id"] in existing_by_external_id:
            existing_job = existing_by_external_id[scraped_job["external_job_id"]]
            existing_job.title = scraped_job["title"]
            existing_job.location = scraped_job["location"]
            existing_job.department = scraped_job["department"]
            existing_job.url = scraped_job["url"]
            existing_job.is_active = True
            existing_job.last_seen_at = now
        else:
            session.add(
                JobPosting(
                    company_id=company.id,
                    external_job_id=scraped_job["external_job_id"],
                    title=scraped_job["title"],
                    location=scraped_job["location"],
                    department=scraped_job["department"],
                    url=scraped_job["url"],
                    first_seen_at=now,
                    last_seen_at=now,
                    is_active=True,
                    notified=False,
                )
            )

            new_jobs_count+=1

    for external_id, job in existing_by_external_id.items():
        if external_id not in seen_external_ids:
            job.is_active=False
        

    return new_jobs_count