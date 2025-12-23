""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

from __future__ import annotations

import os
from dotenv import load_dotenv
from dataclasses import dataclass
from utils.utils import _get_bool, _get_int

load_dotenv()
    
@dataclass(frozen=True)
class Settings:
    """
    Application configuration loaded from environment variables.
    """
    ollama_host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    
    history_max_turns: int = _get_int("HISTORY_MAX_TURNS", 12)

    max_output_words: int = _get_int("MAX_OUTPUT_WORDS", 80)
    max_output_sentences: int = _get_int("MAX_OUTPUT_SENTENCES", 4)

    enable_rewrite: bool = _get_bool("ENABLE_REWRITE")