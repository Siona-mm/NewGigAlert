from urllib.parse import urlparse


def detect_greenhouse(careers_url: str) -> tuple[str, str] | None:
    result = urlparse(careers_url)
    if result.netloc == "boards.greenhouse.io":
        board_token = result.path.lstrip("/")
        return ("greenhouse", board_token)
    return None

def detect_ats(careers_url: str) -> tuple[str, str] | None:
    result = detect_greenhouse(careers_url)
    if result is not None:
        return result

    return None
