""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

from __future__ import annotations

from collections import deque
from llm.types import Message
from typing import Deque, List

class ChatMemory:
    """
    Stores user/assistant turns and returns the last N turns for context.
    N turns => up to 2N messages (user+assistant)
    """

    def __init__(
            self,
            max_turns: int
    ):
        """
        Initialize the chat memory.

        Args:
            max_turns: Maximum number of turns to retain. Internally this is stored as a maximum of max_turns*2 messages.
        """
        self.max_turns = max_turns
        self._messages: Deque[Message] = deque()

    def add_user(
            self,
            text: str
    ) -> None:
        """
        Append a user message to memory and trim old messages if needed.

        Args:
            text: User message content.
        """
        self._messages.append(Message(role="user", content=text))
        self._trim()

    def add_assistant(
            self,
            text: str
    ) -> None:
        """
        Append an assistant message to memory and trim old messages if needed.

        Args:
            text: Assistant message content.
        """
        self._messages.append(Message(role="assistant", content=text))
        self._trim()

    def context(self) -> List[Message]:
        """
        Return the stored conversation context in chronological order.

        Returns:
            A list of 'Message' objects representing the current conversation window.
        """
        return list(self._messages)
    
    def _trim(self) -> None:
        """
        Trim the stored messages to fit within the configured window size.
        """
        # Keep at most (max_turns * 2) messages
        limit = self.max_turns * 2
        while len(self._messages) > limit:
            self._messages.popleft()