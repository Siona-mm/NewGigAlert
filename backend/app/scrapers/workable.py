import requests

from ..robots_checker import is_scraping_allowed

WORKABLE_API_BASE_URL = "https://www.workable.com/api/accounts"


def build_jobs_url(board_token: str) -> str:
    return f"{WORKABLE_API_BASE_URL}/{board_token}?details=true"


def fetch_jobs(board_token: str, user_agent: str) -> dict:
    jobs_url = build_jobs_url(board_token)
    if not is_scraping_allowed(jobs_url, user_agent):
        raise PermissionError(f"robots.txt does not allow scraping {jobs_url}")

    response = requests.get(
        jobs_url,
        headers={"User-Agent": user_agent, "Accept": "application/json"},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def normalize_job(job: dict) -> dict:
    job_id = job.get("id") or job.get("shortcode")
    if job_id is None:
        raise KeyError("id")

    location = job.get("location") or {}
    if isinstance(location, str):
        location_name = location
    else:
        location_name = location.get("location_str")
        if not location_name:
            location_parts = [location.get("city"), location.get("country")]
            location_name = ", ".join(part for part in location_parts if part)

    title = job.get("title") or job.get("full_title")
    if not title:
        raise KeyError("title")

    return {
        "external_job_id": str(job_id),
        "title": title,
        "location": location_name or ("Remote" if location.get("telecommuting") else None),
        "department": job.get("department"),
        "url": job.get("url") or job.get("shortlink"),
    }


def normalize_jobs(payload: dict) -> list[dict]:
    raw_jobs = payload.get("jobs")
    if not isinstance(raw_jobs, list):
        raise ValueError("Workable response must contain a jobs list")

    jobs = []
    seen_ids = set()
    for raw_job in raw_jobs:
        if raw_job.get("state") not in (None, "published"):
            continue
        normalized = normalize_job(raw_job)
        if normalized["external_job_id"] in seen_ids:
            continue
        seen_ids.add(normalized["external_job_id"])
        jobs.append(normalized)
    return jobs
