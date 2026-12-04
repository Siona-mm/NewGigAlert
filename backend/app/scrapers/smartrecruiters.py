import re

import requests

from ..robots_checker import is_scraping_allowed

SMARTRECRUITERS_API_BASE_URL = "https://api.smartrecruiters.com/v1/companies"
PAGE_SIZE = 100


def build_jobs_url(board_token: str, offset: int = 0) -> str:
    return f"{SMARTRECRUITERS_API_BASE_URL}/{board_token}/postings?limit={PAGE_SIZE}&offset={offset}"


def fetch_jobs(board_token: str, user_agent: str) -> dict:
    postings = []
    offset = 0

    while True:
        jobs_url = build_jobs_url(board_token, offset)
        if not is_scraping_allowed(jobs_url, user_agent):
            raise PermissionError(f"robots.txt does not allow scraping {jobs_url}")

        response = requests.get(
            jobs_url,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()
        page = payload.get("content")
        if not isinstance(page, list):
            raise ValueError("SmartRecruiters response must contain a content list")

        postings.extend(page)
        total_found = payload.get("totalFound")
        if not page or total_found is None or offset + len(page) >= total_found:
            break
        offset += len(page)

    return {"content": postings, "_board_token": board_token}


def normalize_job(job: dict, board_token: str) -> dict:
    location = job.get("location") or {}
    location_parts = [location.get("city"), location.get("region"), location.get("country")]
    location_name = ", ".join(part for part in location_parts if part)
    if not location_name and location.get("remote"):
        location_name = "Remote"

    job_id = str(job["id"])
    title = job["name"]
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    posting_url = job.get("postingUrl") or job.get("applyUrl")
    if not posting_url:
        posting_url = f"https://jobs.smartrecruiters.com/{board_token}/{job_id}-{slug}"

    department = job.get("department") or {}
    return {
        "external_job_id": job_id,
        "title": title,
        "location": location_name or None,
        "department": department.get("label") if isinstance(department, dict) else department,
        "url": posting_url,
    }


def normalize_jobs(payload: dict) -> list[dict]:
    raw_jobs = payload.get("content")
    if not isinstance(raw_jobs, list):
        raise ValueError("SmartRecruiters response must contain a content list")
    board_token = payload.get("_board_token")
    if not board_token:
        raise ValueError("SmartRecruiters board token is required to normalize jobs")

    jobs = []
    seen_ids = set()
    for raw_job in raw_jobs:
        normalized = normalize_job(raw_job, board_token)
        if normalized["external_job_id"] in seen_ids:
            continue
        seen_ids.add(normalized["external_job_id"])
        jobs.append(normalized)
    return jobs
