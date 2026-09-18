import pytest

from app.robots_checker import build_robots_url
from app.scrapers.greenhouse import (
    build_jobs_url,
    normalize_job,
    normalize_jobs,
    fetch_jobs
)


def test_build_jobs_url() -> None:
    actual_url = build_jobs_url("canonical")
    expected_url = (
        "https://boards-api.greenhouse.io/v1/boards/canonical/jobs"
    )

    assert actual_url == expected_url


def test_build_robots_url() -> None:
    target_url = (
        "https://boards-api.greenhouse.io/v1/boards/canonical/jobs"
    )

    result = build_robots_url(target_url)

    assert result == "https://boards-api.greenhouse.io/robots.txt"

def test_normalize_job() -> None:
    raw_job = {
        "id": 123,
        "title": "Software Engineer",
        "location": {"name": "Remote"},
        "absolute_url": "https://example.test/jobs/123",
    }

    result = normalize_job(raw_job)
    
    assert result == {
        "external_job_id": "123",
        "title": "Software Engineer",
        "location": "Remote",
        "department": None,
        "url": "https://example.test/jobs/123",
    }

def test_normalize_jobs_removes_duplicate_ids() -> None:
    payload = {
        "jobs": [
            {
                "id": 123,
                "title": "Engineer",
                "location": {"name": "Remote"},
                "absolute_url": "https://example.test/jobs/123",
            },
            {
                "id": 123,
                "title": "Duplicate Engineer",
                "location": {"name": "Remote"},
                "absolute_url": "https://example.test/jobs/123",
            },
        ]
    }

    result = normalize_jobs(payload)

    assert len(result) == 1
    assert result[0]["external_job_id"] == "123"

def test_normalize_jobs_rejects_invalid_jobs_list() -> None:
    payload = {"jobs": "not a list"}

    with pytest.raises(ValueError, match="jobs list"):
        normalize_jobs(payload)

def test_normalize_job_requires_id() -> None:
    raw_job = {
        "title": "Software Engineer",
        "location": {"name": "Remote"},
    }

    with pytest.raises(KeyError):
        normalize_job(raw_job)

def test_fetch_jobs_stops_when_robots_disallow(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.scrapers.greenhouse.is_scraping_allowed",
        lambda target_url, user_agent: False,
    )

    def fail_if_requested(*args, **kwargs):
        pytest.fail("The jobs API must not be called when robots.txt denies access")

    monkeypatch.setattr(
        "app.scrapers.greenhouse.requests.get",
        fail_if_requested,
    )

    with pytest.raises(PermissionError):
        fetch_jobs("canonical", "TestBot/1.0")