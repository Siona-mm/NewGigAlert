from sqlalchemy.orm import Session

from ..models import Company
from .notifier import (
    get_unnotified_jobs,
    check_number_of_scrapes,
    format_new_jobs_email,
    send_email,
)

def notify_new_jobs(session: Session, company: Company) -> None:
    jobs = get_unnotified_jobs(session, company)

    if not jobs:
        return

    number_of_scrapes = check_number_of_scrapes(session, company)

    if number_of_scrapes == 1:
        for job in jobs:
            job.notified = True
    else:
        subject, body = format_new_jobs_email(company, jobs)
        send_email(subject, body, company)

        for job in jobs:
            job.notified = True
            
    session.commit()