""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

from __future__ import annotations

import ollama

from .types import Message
from typing import Iterable, List, Optional, Generator

class OllamaClient:
    """
    Wrapper around the Ollama Python client for chat completions.
    """
    def __init__(
            self,
            host: str,
            model:str
    ):
        """
        Initialize Ollama client wrapper.

        Args:
            host: Ollama server URL
            model: Ollama model identifier
        """  
        self.host = host
        self.model = model
        self._client = ollama.Client(host=host)

    def chat(
            self,
            messages: List[Message],
            stream: bool = False
    ) -> str | Generator[str, None, None]:
        
        """
        Send a chat request to Ollama using the configured model.

        Args:
            messages: Conversation messages in chronological order
            stream: If True, returns a generator generating incremental text chunks as they arrive.
            If False, returns the full response text as a single string.

        Returns:
            Boolean; either single string or text chunks
        """
        
        payload = [{"role": m.role, "content": m.content} for m in messages]

        if not stream:
            resp = self._client.chat(model=self.model, messages=payload)
            return (resp.get("message") or {}).get("content", "") or ""
        
        def _gen() -> Generator[str, None, None]:
            """
            Yield response chunks from Ollam's streaming API.

            Yields:
                Partial text fragments of the assistant response as they are produced.
            """
            for chunk in self._client.chat(model=self.model, messages=payload, stream=True):
                # chunk shape in general: {"message": {"content": "..."}, ...}
                piece = ((chunk.get("message") or {}).get("content")) or ""
                if piece:
                    yield piece
                
        return _gen()