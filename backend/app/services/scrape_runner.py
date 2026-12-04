from datetime import datetime, timezone

from sqlalchemy.orm import Session

from ..models import Company, ScrapeRun
from ..scrapers import ashby, greenhouse, lever, smartrecruiters, workable
from .job_sync import sync_jobs

USER_AGENT = (
    "NewGigAlertBot/0.1 "
    "(personal use; contact: https://github.com/Siona-mm/NewGigAlert)"
)

SCRAPERS = {
    "greenhouse": greenhouse,
    "lever": lever,
    "ashby": ashby,
    "smartrecruiters": smartrecruiters,
    "workable": workable,
}


def run_scrape_for_company(session: Session, company: Company) -> ScrapeRun:
    started_at = datetime.now(timezone.utc)

    try:
        scraper = SCRAPERS.get(company.ats_platform)

        if scraper is None:
            raise ValueError(f"Unsupported ATS: {company.ats_platform}")

        payload = scraper.fetch_jobs(company.board_token, USER_AGENT)
        jobs = scraper.normalize_jobs(payload)
        new_job_count = sync_jobs(session, company, jobs)

        scrape_run = ScrapeRun(
            company_id=company.id,
            started_at=started_at,
            finished_at=datetime.now(timezone.utc),
            status='success',
            jobs_found=len(jobs),
            new_jobs=new_job_count,
            error_message=None,
        )

    except PermissionError as error:
        scrape_run = ScrapeRun(
            company_id=company.id,
            started_at=started_at,
            finished_at=datetime.now(timezone.utc),
            status='blocked',
            jobs_found=None,
            new_jobs=None,
            error_message=f"Blocked by robots.txt: {error}",
        )

    except Exception as error:
        scrape_run = ScrapeRun(
            company_id=company.id,
            started_at=started_at,
            finished_at=datetime.now(timezone.utc),
            status='error',
            jobs_found=None,
            new_jobs=None,
            error_message=f"Error occured: {error}",
        )

    session.add(scrape_run)
    session.commit()

    return scrape_run
