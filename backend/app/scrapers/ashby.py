from urllib.parse import urlparse

import requests

from ..robots_checker import is_scraping_allowed

ASHBY_API_BASE_URL = "https://api.ashbyhq.com/posting-api/job-board"


def build_jobs_url(board_token: str) -> str:
    return f"{ASHBY_API_BASE_URL}/{board_token}"


def fetch_jobs(board_token: str, user_agent: str) -> dict:
    jobs_url = build_jobs_url(board_token)

    if not is_scraping_allowed(jobs_url, user_agent):
        raise PermissionError(f"robots.txt does not allow scraping {jobs_url}")

    response = requests.get(
        jobs_url,
        headers={"User-Agent": user_agent},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def normalize_job(job: dict) -> dict:
    job_url = job["jobUrl"]
    path_parts = urlparse(job_url).path.strip("/").split("/")
    external_job_id = path_parts[-1]
    if not external_job_id:
        raise ValueError("Ashby jobUrl must contain a job identifier")

    return {
        "external_job_id": external_job_id,
        "title": job["title"],
        "location": job.get("location"),
        "department": job.get("department") or job.get("team"),
        "url": job_url,
    }


def normalize_jobs(payload: dict) -> list[dict]:
    raw_jobs = payload.get("jobs")

    if not isinstance(raw_jobs, list):
        raise ValueError("Ashby response must contain a jobs list")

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
