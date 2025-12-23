""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()

def _get_bool(
        name: str, 
        default: bool = True
) -> bool:
    """
    Read an environment variable and interpret it as a boolean.

    Args:
        name: Environment variable name to read
        default: Value to return if the variable is not set.

    Returns:
        The parsed boolean value, or 'default' if the variale is missing.
    """
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}

def _get_int(
        name: str, 
        default: int
) -> int:
    """
    Read an environment variable and interpret it as an integer.

    Args:
        name: Environment variable name to read.
        default: Value to return if the variable is not set or cannot be parsed.
    
    Returns:
        The parsed integer value, or 'default' if the variable is missing or invalid.
    """
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default