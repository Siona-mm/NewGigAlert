import os
import smtplib
from email.message import EmailMessage
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import Company, JobPosting, ScrapeRun



SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")


def get_unnotified_jobs(session: Session, company: Company) -> list[JobPosting]:

    new_jobs = session.scalars(
        select(JobPosting).where(
                JobPosting.company_id == company.id,
                JobPosting.notified == False
            )
    ).all()

    return new_jobs


def check_number_of_scrapes(session: Session, company: Company) -> int:

    scrapes = session.scalars(
        select(ScrapeRun).where(
            ScrapeRun.company_id == company.id
        ).where(ScrapeRun.status == 'success')
    ).all()

    number_of_scrapes = len(scrapes)

    return number_of_scrapes

def send_email(subject: str, body: str, company: Company) -> None:

    if not SMTP_EMAIL or not SMTP_PASSWORD:
        raise RuntimeError("SMTP_EMAIL and SMTP_PASSWORD must be configured")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = SMTP_EMAIL
    message["To"] = company.notify_email
    message.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(SMTP_EMAIL, SMTP_PASSWORD)
        smtp.send_message(message)

    

def format_new_jobs_email(company: Company, jobs: list[JobPosting]) -> tuple[str, str]:
    subject = f"{len(jobs)} new jobs at {company.name}"

    lines = [f"- {job.title} | {job.location or 'Location not provided'} | {job.url}" for job in jobs]
    body = "\n".join(lines)

    return subject, body
