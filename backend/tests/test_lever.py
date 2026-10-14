import pytest

from app.robots_checker import build_robots_url
from app.scrapers.lever import (
    build_jobs_url,
    fetch_jobs,
    normalize_job,
    normalize_jobs,
)


def test_build_jobs_url() -> None:
    actual_url = build_jobs_url("testco")
    expected_url = "https://api.lever.co/v0/postings/testco?mode=json"

    assert actual_url == expected_url


def test_build_robots_url() -> None:
    target_url = "https://api.lever.co/v0/postings/testco?mode=json"

    result = build_robots_url(target_url)

    assert result == "https://api.lever.co/robots.txt"


def test_normalize_job() -> None:
    raw_job = {
        "id": "abc-123",
        "text": "Backend Engineer",
        "categories": {
            "location": "Remote",
            "department": "Engineering",
            "team": "Platform",
        },
        "hostedUrl": "https://jobs.lever.co/testco/abc-123",
    }

    result = normalize_job(raw_job)

    assert result == {
        "external_job_id": "abc-123",
        "title": "Backend Engineer",
        "location": "Remote",
        "department": "Engineering",
        "url": "https://jobs.lever.co/testco/abc-123",
    }


def test_normalize_job_falls_back_to_team_when_department_missing() -> None:
    raw_job = {
        "id": "abc-123",
        "text": "Data Analyst",
        "categories": {
            "location": "Berlin",
            "team": "Analytics",
        },
        "hostedUrl": "https://jobs.lever.co/testco/abc-123",
    }

    result = normalize_job(raw_job)

    assert result["department"] == "Analytics"


def test_normalize_job_handles_missing_categories() -> None:
    raw_job = {
        "id": "abc-123",
        "text": "Support Specialist",
        "hostedUrl": "https://jobs.lever.co/testco/abc-123",
    }

    result = normalize_job(raw_job)

    assert result["location"] is None
    assert result["department"] is None


def test_normalize_job_requires_id() -> None:
    raw_job = {
        "text": "Backend Engineer",
        "categories": {"location": "Remote"},
    }

    with pytest.raises(KeyError):
        normalize_job(raw_job)


def test_normalize_jobs_removes_duplicate_ids() -> None:
    payload = [
        {
            "id": "abc-123",
            "text": "Engineer",
            "categories": {"location": "Remote"},
            "hostedUrl": "https://jobs.lever.co/testco/abc-123",
        },
        {
            "id": "abc-123",
            "text": "Duplicate Engineer",
            "categories": {"location": "Remote"},
            "hostedUrl": "https://jobs.lever.co/testco/abc-123",
        },
    ]

    result = normalize_jobs(payload)

    assert len(result) == 1
    assert result[0]["external_job_id"] == "abc-123"


def test_normalize_jobs_rejects_non_list_payload() -> None:
    payload = {"jobs": []}

    with pytest.raises(ValueError, match="jobs list"):
        normalize_jobs(payload)


def test_fetch_jobs_stops_when_robots_disallow(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.scrapers.lever.is_scraping_allowed",
        lambda target_url, user_agent: False,
    )

    def fail_if_requested(*args, **kwargs):
        pytest.fail("The jobs API must not be called when robots.txt denies access")

    monkeypatch.setattr(
        "app.scrapers.lever.requests.get",
        fail_if_requested,
    )

    with pytest.raises(PermissionError):
        fetch_jobs("testco", "TestBot/1.0")