from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import SessionLocal
from ..models import Company
from .scrape_runner import run_scrape_for_company
from .notification_runner import notify_new_jobs



def get_active_companies(session: Session) -> list[Company]:

    active_companies = session.scalars(
        select(Company).where(Company.is_active == True)
    ).all()

    return active_companies

def run_daily_scrapes() -> None:
    session = SessionLocal()

    try:
        companies = get_active_companies(session)

        for company in companies:
            try:
                run_scrape_for_company(session, company)
                notify_new_jobs(session, company)

            except Exception as error:
                print(f"Scrape failed for {company.name}: {error}")

    finally:
        session.close()


scheduler = BackgroundScheduler(timezone="Europe/Belgrade")
scheduler.add_job(run_daily_scrapes, "cron", hour=16, minute=00)