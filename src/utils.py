"""
General-purpose utility functions.

This module contains reusable helper functions shared
across the RPA Client Registration application.
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path


def get_timestamp() -> str:
    """
    Return the current date and time in a filename-safe format.

    Returns:
        Timestamp formatted as YYYYMMDD_HHMMSS.
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def get_datetime_string() -> str:
    """
    Return the current date and time as a human-readable string.

    Returns:
        Date and time formatted as DD/MM/YYYY HH:MM:SS.
    """
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def sanitize_filename(filename: str) -> str:
    """
    Remove characters that are unsafe for filenames.

    Args:
        filename: Original filename.

    Returns:
        Sanitized filename.
    """
    sanitized = re.sub(
        r'[<>:"/\\|?*]',
        "_",
        filename,
    )

    sanitized = re.sub(
        r"\s+",
        "_",
        sanitized.strip(),
    )

    return sanitized


def ensure_directory(directory: Path) -> Path:
    """
    Ensure that a directory exists.

    Args:
        directory: Directory path.

    Returns:
        The same directory path after ensuring it exists.
    """
    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    return directory


def build_screenshot_name(
    prefix: str = "error",
) -> str:
    """
    Generate a unique screenshot filename.

    Args:
        prefix: Prefix used in the filename.

    Returns:
        Filename containing the prefix and timestamp.
    """
    safe_prefix = sanitize_filename(prefix)

    return (
        f"{safe_prefix}_"
        f"{get_timestamp()}.png"
    )


def normalize_text(value: object) -> str:
    """
    Convert a value to a normalized string.

    Leading and trailing whitespace is removed and
    repeated internal whitespace is reduced to one space.

    Args:
        value: Value to normalize.

    Returns:
        Normalized string.
    """
    if value is None:
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(value).strip(),
    )


def only_digits(value: object) -> str:
    """
    Return only numeric characters from a value.

    Args:
        value: Input value.

    Returns:
        String containing only digits.
    """
    return re.sub(
        r"\D",
        "",
        normalize_text(value),
    )