from urllib.parse import urlparse


def detect_greenhouse(careers_url: str) -> tuple[str, str] | None:
    result = urlparse(careers_url)
    if result.netloc == "boards.greenhouse.io":
        board_token = result.path.strip("/").split("/")[0]
        if board_token:
            return ("greenhouse", board_token)
    return None

def detect_lever(careers_url: str) -> tuple[str, str] | None:
    result = urlparse(careers_url)
    if result.netloc == "jobs.lever.co":
        board_token = result.path.strip("/").split("/")[0]
        if board_token:
            return("lever", board_token)
    return None

def detect_ashby(careers_url: str) -> tuple[str, str] | None:
    result = urlparse(careers_url.strip())
    if result.hostname == "jobs.ashbyhq.com":
        board_token = result.path.strip("/").split("/")[0]
        if board_token:
            return ("ashby", board_token)
    return None

def detect_smartrecruiters(careers_url: str) -> tuple[str, str] | None:
    result = urlparse(careers_url.strip())
    if result.hostname == "careers.smartrecruiters.com":
        board_token = result.path.strip("/").split("/")[0]
        if board_token:
            return ("smartrecruiters", board_token)
    return None

def detect_workable(careers_url: str) -> tuple[str, str] | None:
    result = urlparse(careers_url.strip())
    if result.hostname == "apply.workable.com":
        board_token = result.path.strip("/").split("/")[0]
        if board_token:
            return ("workable", board_token)
    return None

def detect_ats(careers_url: str) -> tuple[str, str] | None:
    result = detect_greenhouse(careers_url)
    if result is not None:
        return result

    result = detect_lever(careers_url)
    if result is not None:
        return result

    result = detect_ashby(careers_url)
    if result is not None:
        return result

    result = detect_smartrecruiters(careers_url)
    if result is not None:
        return result

    result = detect_workable(careers_url)
    if result is not None:
        return result
    
    return None
