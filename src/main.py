""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

from __future__ import annotations

import sys

from typing import List
from llm.types import Message
from config.config import Settings
from utils.memory import ChatMemory
from utils.logging import setup_logging
from utils.prompts import SYSTEM_PROMPT
from llm.ollama_client import OllamaClient
from utils.style_guard import StyleGuard, StyleLimits

def build_messages(
        system_prompt: str,
        history: List[Message],
        user_text: str
) -> List[Message]:
    """
    Build the full message list to send to the LLM for a single turn.
    Message order:
        1) system prompt (style + behavior rules)
        2) conversation history (user/assistant messages)
        3) current user message

    Args:
        system_prompt: System instruction that defines assistant behavior.
        history: Conversation history to provide context for multi-turn chat.
        user_text: The current user input.
    
    Returns:
        A list of Message objects in the mentioned order for the LLM chat API.
    """
    msgs: List[Message] = [Message(role="system", content=system_prompt)]
    msgs.extend(history)
    msgs.append(Message(role="user", content=user_text))
    return msgs

def main() -> int:
    """
    Run the interactive CLI chat loop for the agent.

    Returns:
        Process exit code (0 for normal termination)
    """
    setup_logging()
    s = Settings()

    client = OllamaClient(host=s.ollama_host, model=s.ollama_model)
    memory = ChatMemory(max_turns=s.history_max_turns)
    guard = StyleGuard(StyleLimits(max_words=s.max_output_words, max_sentences=s.max_output_sentences))

    print(f"Agent ready (model: {s.ollama_model}). Type 'exit' to quit.\n")

    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            return 0

        if not user_text:
            continue
        if user_text.lower() in {"exit", "quit"}:
            print("Bye.")
            return 0

        memory.add_user(user_text)

        # First pass
        msgs = build_messages(SYSTEM_PROMPT, memory.context(), user_text)
        answer = client.chat(msgs, stream=False)
        answer = answer.strip()

        # Enforce concise + conversational
        if guard.violates(answer):
            if s.enable_rewrite:
                rewrite_instruction = guard.build_rewrite_instruction(answer)
                rewrite_msgs = build_messages(SYSTEM_PROMPT, memory.context(), rewrite_instruction)
                rewritten = client.chat(rewrite_msgs, stream=False).strip()
                if rewritten and not guard.violates(rewritten):
                    answer = rewritten
                else:
                    answer = guard.hard_trim(rewritten or answer)
            else:
                answer = guard.hard_trim(answer)

        print(f"\nAgent: {answer}\n")
        memory.add_assistant(answer)

if __name__ == "__main__":
    raise SystemExit(main())