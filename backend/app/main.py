from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session
from fastapi import Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from .models import Company, JobPosting

from .db import get_db
from .services.scrape_runner import run_scrape_for_company

from .ats_detector import detect_ats

app = FastAPI()



class CreateCompanyRequest(BaseModel):
    careers_url: str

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

    company = Company(
        name=board_token,
        careers_url=request.careers_url,
        ats_platform=ats_platform,
        board_token=board_token,
    )

    session.add(company)
    session.commit()

    scrape_run = run_scrape_for_company(session, company)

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
def list_company_jobs(company_id: int, session: Session = Depends(get_db)):

    company = session.get(Company, company_id)

    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    
    company_jobs = session.scalars(
        select(JobPosting).where(JobPosting.company_id==company_id)
    ).all()

    company_job_responses = [JobPostingResponse.model_validate(company_job) for company_job in company_jobs]

    return company_job_responses

@app.delete("/companies/{company_id}", status_code=204)
def delete_company(company_id: int, session: Session = Depends(get_db)):
    company = session.get(Company, company_id)
    
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")

    session.delete(company)
    session.commit()

   