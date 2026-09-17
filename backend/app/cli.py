import argparse
import sys

import requests

from .scrapers.greenhouse import fetch_jobs, normalize_jobs


USER_AGENT = (
    "NewGigAlertBot/0.1 "
    "(personal use; contact: https://github.com/Siona-mm/NewGigAlert)"
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch jobs from a Greenhouse job board"
    )
    parser.add_argument(
        "--company",
        required=True,
        help="Greenhouse board token, such as canonical",
    )

    args = parser.parse_args()

    try:
        payload = fetch_jobs(args.company, USER_AGENT)
        jobs = normalize_jobs(payload)

    except PermissionError as error:
        print(f"Blocked by robots.txt: {error}", file=sys.stderr)
        return 2

    except requests.exceptions.Timeout:
        print("The request timed out.", file=sys.stderr)
        return 3

    except requests.exceptions.HTTPError as error:
        status = (
            error.response.status_code
            if error.response is not None
            else "unknown"
        )
        print(f"Greenhouse returned HTTP {status}.", file=sys.stderr)
        return 4

    except requests.exceptions.JSONDecodeError:
        print("Greenhouse returned invalid JSON.", file=sys.stderr)
        return 5

    except requests.exceptions.RequestException as error:
        print(f"Network request failed: {error}", file=sys.stderr)
        return 6

    except (KeyError, TypeError, ValueError) as error:
        print(f"Unexpected Greenhouse data: {error}", file=sys.stderr)
        return 7

    print(f"Found {len(jobs)} jobs")

    for job in jobs:
        location = job["location"] or "Location not provided"
        print(f"- {job['title']} | {location} | {job['url']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())