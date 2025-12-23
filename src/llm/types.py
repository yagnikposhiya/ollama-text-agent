""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

from __future__ import annotations

from typing import Literal
from dataclasses import dataclass

Role = Literal["system", "user", "assistant"] # Allowed roles for chat messages

@dataclass(frozen=True)
class Message:
    """
    A single chat message used for LLM interaction.

    Attributes:
        role: The message role (system/user/assistant)
        content: Text content of the message.
    """
    role: Role
    content: str