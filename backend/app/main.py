from .services.notification_runner import notify_new_jobs
from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
from fastapi import Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from datetime import datetime
from .models import Company, JobPosting, ScrapeRun
from .services.scheduler import scheduler

from .db import get_db
from .services.scrape_runner import run_scrape_for_company

from .ats_detector import detect_ats


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CreateCompanyRequest(BaseModel):
    careers_url: str
    notify_email: str

class JobPostingResponse(BaseModel):
    title: str
    location: str | None
    department: str | None
    url: str | None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
    #qiky rresht ma mundeson mi lexu atributet prsh si .atributi

class CompanyResponse(BaseModel):
    id: int
    name: str
    careers_url: str
    ats_platform: str | None
    board_token: str
    is_active: bool
    notify_email: str

    model_config = ConfigDict(from_attributes=True)

class ScrapeRunResponse(BaseModel):
    id: int
    company_id: int
    started_at: datetime
    finished_at: datetime | None
    status: str
    jobs_found: int | None
    new_jobs: int | None
    error_message: str | None

    model_config = ConfigDict(from_attributes=True)

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/companies")
def create_company(request: CreateCompanyRequest, session: Session = Depends(get_db)):
    detection = detect_ats(request.careers_url)

    if detection is None:
        raise HTTPException(status_code=400, detail="Unsupported Careers page URL")

    ats_platform, board_token = detection

    existing = session.scalars(               
        select(Company).where(
            Company.ats_platform == ats_platform,
            Company.board_token == board_token,
        )
    ).first()

    if existing is not None:
        raise HTTPException(status_code=409, detail="Company already added")

    company = Company(
        name=board_token,
        careers_url=request.careers_url,
        ats_platform=ats_platform,
        board_token=board_token,
        notify_email=request.notify_email,
    )

    session.add(company)
    session.commit()

    scrape_run = run_scrape_for_company(session, company)

    notify_new_jobs(session, company)

    jobs = session.scalars(
        select(JobPosting).where(JobPosting.company_id == company.id)
    ).all()

    job_responses = [JobPostingResponse.model_validate(job) for job in jobs]

    return job_responses


@app.get("/companies")
def list_companies(session: Session = Depends(get_db)):

    companies = session.scalars(
        select(Company)
    ).all()

    company_responses = [CompanyResponse.model_validate(company) for company in companies]

    return company_responses

@app.get("/companies/{company_id}/jobs")
def list_company_jobs(
    company_id: int,
    search: str | None = None,
    session: Session = Depends(get_db),
):

    company = session.get(Company, company_id)

    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    
    jobs_query = select(JobPosting).where(
        JobPosting.company_id == company_id,
        JobPosting.is_active.is_(True),
    )

    if search and search.strip():
        jobs_query = jobs_query.where(JobPosting.title.ilike(f"%{search.strip()}%"))

    company_jobs = session.scalars(jobs_query.order_by(JobPosting.title)).all()
    return [JobPostingResponse.model_validate(job) for job in company_jobs]

@app.delete("/companies/{company_id}", status_code=204)
def delete_company(company_id: int, session: Session = Depends(get_db)):
    company = session.get(Company, company_id)
    
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")

    session.delete(company)
    session.commit()


@app.get("/scrape_runs")
def list_scrape_runs(session: Session = Depends(get_db)):
    scrape_runs = session.scalars(select(ScrapeRun)).all()

    scrape_run_responses = [ScrapeRunResponse.model_validate(run) for run in scrape_runs]

    return scrape_run_responses


@app.post("/companies/{company_id}/scrape")
def run_manual_scrape(company_id: int, session: Session = Depends(get_db)):
    company = session.get(Company, company_id)

    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")

    scrape_run = run_scrape_for_company(session, company)
    email_sent = 0
    email_error = False
    if scrape_run.status == "success":
        try:
            email_sent = notify_new_jobs(session, company)
            notification_message = (
                f"Email sent for {email_sent} new role(s)."
                if email_sent
                else "No email sent: no new roles, or this was the initial scrape."
            )
        except Exception as error:
            email_error = True
            notification_message = f"Scrape succeeded, but email delivery failed: {error}"
    else:
        notification_message = "No email sent because the scrape did not succeed."

    response = ScrapeRunResponse.model_validate(scrape_run).model_dump()
    response["email_sent"] = email_sent > 0
    response["email_error"] = email_error
    response["notification_message"] = notification_message
    return response
