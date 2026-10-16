import requests

from ..robots_checker import is_scraping_allowed

LEVER_API_BASE_URL = "https://api.lever.co/v0/postings"

#https://api.lever.co/v0/postings/
#https://api.lever.co/v0/postings/{companySlug}?mode=json
#kjo per irl
#e para per testing

#ashby
#iCIMS
#Workable

def build_jobs_url(board_token: str)->str:
    return f"{LEVER_API_BASE_URL}/{board_token}?mode=json"

def fetch_jobs(board_token: str, user_agent: str)->list:
    jobs_url = build_jobs_url(board_token)

    if not is_scraping_allowed(jobs_url, user_agent):
        raise PermissionError(
            f"robots.txt does not allow scraping {jobs_url}"
        )

    response = requests.get(
        jobs_url,
        headers={"User-Agent": user_agent},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()

#Ndrron formati

def normalize_job(job: dict) -> dict:
    categories = job.get("categories") or {}

    return {
        "external_job_id": str(job["id"]),
        "title": job["text"],
        "location": categories.get("location"),
        "department": categories.get("department") or categories.get("team"),
        "url": job.get("hostedUrl"),
    }


def normalize_jobs(payload: list) -> list[dict]:
    if not isinstance(payload, list):
        raise ValueError("Lever response must be a jobs list")

    jobs = []
    seen_ids = set()

    for raw_job in payload:
        job = normalize_job(raw_job)

        if job["external_job_id"] in seen_ids:
            continue

        seen_ids.add(job["external_job_id"])
        jobs.append(job)

    return jobs