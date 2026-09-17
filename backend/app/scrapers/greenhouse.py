import requests

from ..robots_checker import is_scraping_allowed

GREENHOUSE_API_BASE_URL = "https://boards-api.greenhouse.io/v1/boards"

def build_jobs_url(board_token: str)->str:
    return f"{GREENHOUSE_API_BASE_URL}/{board_token}/jobs"

def fetch_jobs(board_token: str, user_agent: str)->dict:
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

def normalize_job(job: dict) -> dict:
    location = job.get("location") or {}

    return {
        "external_job_id": str(job["id"]),
        "title": job["title"],
        "location": location.get("name"),
        "department": None,
        "url": job.get("absolute_url"),
    }


def normalize_jobs(payload: dict) -> list[dict]:
    raw_jobs = payload.get("jobs")

    if not isinstance(raw_jobs, list):
        raise ValueError("GreenHouse response must contain a jobs list")

    normalized_jobs = []
    seen_ids = set()

    for raw_job in raw_jobs:
        normalized_job = normalize_job(raw_job)
        job_id = normalized_job["external_job_id"]

        if job_id in seen_ids:
            continue

        seen_ids.add(job_id)
        normalized_jobs.append(normalized_job)

    return normalized_jobs
