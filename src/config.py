"""
Application configuration module.

Centralizes environment variables, project paths,
and runtime configuration used by the RPA application.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


# ---------------------------------------------------------------------------
# Project directories
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
HTML_DIR = BASE_DIR / "html"
LOGS_DIR = BASE_DIR / "logs"
REPORTS_DIR = BASE_DIR / "reports"
SCREENSHOTS_DIR = BASE_DIR / "screenshots"

EXCEL_FILE = DATA_DIR / "clientes.xlsx"
HTML_FILE = HTML_DIR / "formulario.html"


# ---------------------------------------------------------------------------
# Environment configuration
# ---------------------------------------------------------------------------

ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)


def _get_bool(value: str | None, default: bool = False) -> bool:
    """
    Convert an environment variable value to a boolean.

    Args:
        value: Environment variable value.
        default: Value returned when the variable is not defined.

    Returns:
        Boolean representation of the value.
    """
    if value is None:
        return default

    return value.strip().lower() in {
        "true",
        "1",
        "yes",
        "y",
        "on",
    }


def _get_int(value: str | None, default: int) -> int:
    """
    Convert an environment variable value to an integer.

    Args:
        value: Environment variable value.
        default: Value returned when the variable is not defined
            or cannot be converted.

    Returns:
        Integer configuration value.
    """
    if value is None:
        return default

    try:
        return int(value)
    except ValueError:
        return default


# ---------------------------------------------------------------------------
# Application settings
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Settings:
    """
    Runtime configuration for the RPA application.
    """

    app_name: str
    log_level: str
    headless: bool
    timeout: int
    browser: str


settings = Settings(
    app_name=os.getenv(
        "APP_NAME",
        "RPA Client Registration",
    ),
    log_level=os.getenv(
        "LOG_LEVEL",
        "INFO",
    ).upper(),
    headless=_get_bool(
        os.getenv("HEADLESS"),
        default=False,
    ),
    timeout=_get_int(
        os.getenv("TIMEOUT"),
        default=15,
    ),
    browser=os.getenv(
        "BROWSER",
        "chrome",
    ).lower(),
)


# ---------------------------------------------------------------------------
# Directory initialization
# ---------------------------------------------------------------------------


def ensure_directories() -> None:
    """
    Create application directories when they do not exist.

    The operation is idempotent, meaning that calling this function
    multiple times does not produce an error.
    """
    directories = (
        DATA_DIR,
        HTML_DIR,
        LOGS_DIR,
        REPORTS_DIR,
        SCREENSHOTS_DIR,
    )

    for directory in directories:
        directory.mkdir(
            parents=True,
            exist_ok=True,
        )