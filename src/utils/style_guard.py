""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

from __future__ import annotations

import re

from dataclasses import dataclass
from utils.prompts import rewrite_prompt

def _word_count(text: str) -> int:
    """
    Count the number of word-like tokens in a string

    Args:
        text: Input string.

    Returns:
        Number of word tokens found.
    """
    return len(re.findall(r"\b\w+\b", text)) # Regex word boundary heuristic to approximate length limits

def _sentence_count(text: str) -> int:
    """
    Estimate the number of sentences in a string.

    Args:
        text: Input string

    Returns:
        Estimated sentence count. Returns 0 for empty/whitespace input.
    """
    # Heuristic
    parts = re.split(r"[.!?]+", text.strip())
    parts = [p.strip() for p in parts if p.strip()]
    return max(1, len(parts)) if text.strip() else 0

def _looks_too_formal(text: str) -> bool:
    """
    Detect whether a response sounds overly formal.

    Args:
        text: Input string

    Returns:
        True if formal markers are detected, otherwise False.
    """
    # Lightweight signals
    formal_markers = [
        "hereby", "therefore", "furthermore", "in conclusion", "as per",
        "kindly note", "please be informed", "it is recommended that",
    ]
    t = text.lower()
    return any(m in t for m in formal_markers)

def _looks_too_listy(text: str) -> bool:
    """
    Detect whether a response is overly list-heavy (likely verbose).

    Args:
        text: Input string

    Returns:
        True if there are 4+ bullets/numbered list lines, otherwise False.
    """
    # Many bullets/numbered items -> likely verbose
    bullets = len(re.findall(r"^\s*[-*•]\s+", text, flags=re.M))
    numbers = len(re.findall(r"^\s*\d+\.\s+", text, flags=re.M))
    return (bullets + numbers) >= 4

def _normalize(text: str) -> str:
    """
    Normalize an assistant response for consistent style evaluation.

    Args:
        text: Input string.

    Returns:
        Normalized string
    """
    return re.sub(r"\n{3,}", "\n\n", text.strip())

@dataclass(frozen=True)
class StyleLimits:
    """
    Limits used to enforce concise, conversational reponses.

    Attributes:
        max_words: Maximum allowed words in the final response.
        max_sentence: Maximum allowed sentences in the final response.
    """
    max_words: int
    max_sentences: int

class StyleGuard:
    """
    Enforces a concise and conversational response style.
    """
    def __init__(
            self,
            limits: StyleLimits
    ):
        """
        Args:
            limits: Style limits (word and sentence caps) to enforce.
        """
        self.limits = limits
    
    def violates(
            self,
            text: str
    ) -> bool:
        """
        Check whether a given response violates the configured style limits.

        Args:
            text: Candidate assistant response.

        Returns:
            True if any violation is detected, otherwise False.
        """
        text = _normalize(text)
        if not text:
            return True
        if _word_count(text) > self.limits.max_words:
            return True
        if _sentence_count(text) > self.limits.max_sentences:
            return True
        if _looks_too_formal(text):
            return True
        if _looks_too_listy(text):
            return True
        return False
    
    def hard_trim(
            self,
            text: str
    ) -> str:
        """
        Trim a response to fit within style limits without another LLM call.
        Safe fallback if rewrite is disabled/unavailable.
        Trim by sentences then by words.

        Args:
            text: Candidate assistant response.

        Returns:
            A trimmed response that is likely to fit within style limits.
        """

        text = _normalize(text)

        # Sentence trim
        sentences = re.split(r"(?<=[.!?])\s+", text)
        sentences = [s.strip() for s in sentences if s.strip()]
        sentences = sentences[: self.limits.max_sentences]
        trimmed = " ".join(sentences).strip()

        # Word trim
        words = re.findall(r"\S+", trimmed)
        if len(words) > self.limits.max_words:
            trimmed = " ".join(words[: self.limits.max_words]).rstrip()
            if not re.search(r"[.!?]$", trimmed):
                trimmed += "."

        return trimmed
    
    def build_rewrite_instruction(self, original: str) -> str:
        """
        Build a rewrite instruction prompt to make an answer concise and conversational.

        Args:
            original: Original assistant answer to be written.

        Returns:
            A prompt string that instructs the LLM to rewrite the answer to match configured style limits.
        """
        return rewrite_prompt(
            original_answer=_normalize(original),
            max_words=self.limits.max_words,
            max_sentences=self.limits.max_sentences,
        )