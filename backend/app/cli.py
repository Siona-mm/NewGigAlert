import argparse
from .scrapers.greenhouse import fetch_jobs, normalize_jobs

USER_AGENT = (
    "NewGigAlertBot/0.1 "
    "(personal use; contact: https://github.com/Siona-mm/NewGigAlert)"
)

def main() -> None:
    parser = argparse.ArgumentParser(
        description = "Fetch jobs from a Greenhouse job board"
    )
    parser.add_argument(
        "--company",
        required=True,
        help="Greenhouse board token, such as canonical",
    )

    args = parser.parse_args()
    payload = fetch_jobs(args.company, USER_AGENT)
    jobs = normalize_jobs(payload)

    print(f"Found {len(jobs)} jobs")

    for job in jobs:
        location = job["location"] or "Location not provided"
        print(f"- {job['title']} | {location} | {job['url']}")

if __name__ == "__main__":
    main()