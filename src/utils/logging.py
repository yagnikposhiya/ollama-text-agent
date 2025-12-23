""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

from __future__ import annotations

import logging

def setup_logging() -> None:
    """
    Configure application-wide logging.

    - INFO level logs and above
    - A structured format which includes timestamp, level, logger name, and log message.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )