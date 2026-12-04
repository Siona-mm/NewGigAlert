from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
import requests

def build_robots_url(target_url: str)->str:
    parsed_url = urlparse(target_url)
    return f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"

def fetch_robots_txt(robots_url: str, user_agent: str)->str:
    try:
        response = requests.get(
            robots_url,
            headers={"User-Agent": user_agent},
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        raise PermissionError(
            f"Could not verify robots.txt policy at {robots_url}; scrape blocked: {error}"
        ) from error
    return response.text

def is_scraping_allowed(target_url: str, user_agent: str)->bool:
    robots_url = build_robots_url(target_url)
    robots_text = fetch_robots_txt(robots_url, user_agent)

    parser = RobotFileParser()
    parser.set_url(robots_url)

    parser.parse(robots_text.splitlines())
    return parser.can_fetch(user_agent, target_url)
