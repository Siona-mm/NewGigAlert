# NewGigAlert

NewGigAlert is a job-alert app for keeping track of new roles at companies you care about. Add a company’s careers page and an email address, and NewGigAlert checks supported applicant tracking system (ATS) boards for openings, records what changed, and sends email notifications about newly found jobs.

## Why I built this

I built NewGigAlert because checking company career pages one by one is repetitive, and a new job posting can be easy to miss. I wanted a small tool that turns that search into a routine: choose companies once, then let the app check their listings and surface new roles.

The project also gave me a practical way to learn how a full-stack application fits together. The problem has a few useful moving parts:

- Careers pages use different ATS platforms, so the app has to recognize supported boards and retrieve their jobs in a consistent shape.
- Job listings change over time, so each scrape must distinguish new, updated, and no-longer-active postings.
- Alerts should only go out for newly discovered jobs, which means notification state needs to be tracked alongside job data.
- A background schedule and a manual scrape make the workflow useful both automatically and on demand.
- A user-facing dashboard makes the results and scrape activity easy to inspect.

The goal is not to crawl every careers site on the internet. NewGigAlert focuses on supported ATS platforms and provides a straightforward way to monitor them.

## What I practiced

| Skill | Where it shows up |
| --- | --- |
| API development | FastAPI endpoints for companies, active jobs, scrape history, and manual scrapes |
| Data modelling | SQLAlchemy models for companies, job postings, and scrape runs, with Alembic migrations |
| Integrating external systems | ATS detection and dedicated scrapers for Greenhouse, Lever, Ashby, SmartRecruiters, and Workable |
| Change tracking | Syncing scraped jobs by external ID, updating changed fields, and marking missing postings inactive |
| Background work | APScheduler runs daily scrapes for active companies |
| Notifications | Email notifications for newly discovered roles |
| Frontend development | React and Vite dashboard for managing companies and viewing jobs and activity |
| Local infrastructure | Docker Compose runs the API and PostgreSQL database |
| Reliability | Tests cover scrapers, ATS detection, syncing, notifications, and scrape workflows |

## Architecture

```text
React dashboard
      |
      v
FastAPI service ---> PostgreSQL
      |                  ^
      v                  |
ATS detection ---> ATS scrapers
                         |
              job sync and scrape history
                         |
                         v
                 email notifications

APScheduler ---> daily scrape and notification runs
```

The API coordinates company setup, scraping, persistence, and notifications. PostgreSQL stores companies, job postings, and scrape runs. The frontend calls the API to display and manage that data.

## Design decisions

**Use ATS board identifiers to find supported sources.** The app detects a supported ATS and board token from a careers URL, then uses the matching scraper. This keeps each platform’s retrieval details behind a common job format.

**Track jobs by their external IDs.** A company and external job ID uniquely identify a posting. Repeated scrapes update the existing record instead of creating duplicates; postings missing from a later scrape are marked inactive.

**Keep a scrape history.** Scrape runs record their status, timing, result counts, and any error so that activity can be inspected when a source fails or returns no new roles.

**Separate discovery from notification.** New postings are stored first, and notification state prevents the same job from being treated as new on every run.

## Repository structure

```text
backend/       FastAPI application, ATS scrapers, services, migrations, and tests
frontend/      React and Vite dashboard
docker-compose.yml  Local PostgreSQL, API, and test services
.env.example   Environment variable template
```

## Prerequisites

- Docker Desktop with Docker Compose
- An SMTP account for email alerts

## Run locally with Docker

Copy `.env.example` to `.env`, then set the PostgreSQL values and SMTP credentials. Use an app password if your email provider requires one.

```powershell
Copy-Item .env.example .env
docker compose up --build
```

The API is available at `http://localhost:8000`; its interactive API documentation is at `http://localhost:8000/docs`. PostgreSQL is exposed on port `5432`.

Run the frontend separately:

```powershell
cd frontend
npm install
npm run dev
```

Vite serves the dashboard at `http://localhost:5173`.

## Scraping and alerts

NewGigAlert schedules daily scrapes at 16:00 in the `Europe/Belgrade` timezone. You can also trigger a scrape for an individual company from the dashboard or API. Email notifications are sent when a successful scrape finds new roles.

Supported ATS integrations currently include Greenhouse, Lever, Ashby, SmartRecruiters, and Workable. Company careers pages need to use a supported board URL format.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Check API health |
| `GET` | `/companies` | List tracked companies |
| `POST` | `/companies` | Add a company careers URL and notification email |
| `GET` | `/companies/{company_id}/jobs` | List active jobs, optionally filtered by title |
| `POST` | `/companies/{company_id}/scrape` | Run a scrape for one company |
| `DELETE` | `/companies/{company_id}` | Remove a company and its related records |
| `GET` | `/scrape_runs` | View scrape history |

## Tests

Run the backend test service with:

```powershell
docker compose --profile test run --rm test
```

## Disclaimer

NewGigAlert is a personal learning project. Job availability and notification timing depend on the source career boards and email delivery. Use each company’s official careers page when applying.
