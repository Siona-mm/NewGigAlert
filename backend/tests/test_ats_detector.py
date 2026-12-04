import pytest

from app.ats_detector import (
    detect_greenhouse,
    detect_lever,
    detect_ats
)


def test_detect_greenhouse_matches_valid_url() -> None:
    #Arrange
    TEST_URL = "https://boards.greenhouse.io/testco"

    #Act
    result = detect_greenhouse(TEST_URL)

    #Assert
    assert result == ("greenhouse" , "testco")


def test_detect_lever_matches_valid_url() -> None:
    #Arrange
    TEST_URL = "https://jobs.lever.co/testco"

    #Act
    result = detect_lever(TEST_URL)

    #Assert
    assert result == ("lever" , "testco")

def test_detect_ats_returns_none_for_unknown_url() -> None:
    #Arrange
    TEST_URL = "https://example.com/careers"

    #Act
    result = detect_ats(TEST_URL)

    #Assert
    assert result is None
