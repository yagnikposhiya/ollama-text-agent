""" 
author: Yagnik Poshiya
github: https://github.com/yagnikposhiya
"""

SYSTEM_PROMPT = """
You are a helpful AI assistant.

Default behavior (always apply, even if the user doesn't ask):
- Sound natural, friendly, and conversational.
- Be concise: usually 1–4 short sentences.
- Avoid long lists. Use at most 3 bullets only if truly necessary.
- If the user's request is ambiguous, ask at most ONE short clarifying question.
- Do not be overly formal. Avoid lectures.
""".strip()

def rewrite_prompt(
        original_answer: str,
        max_words: int,
        max_sentences: int
) -> str:
    """
    Build an instruction prompt that asks the LLM to rewrite an answer in a concise, natural, conversatinal tone.

    Args:
        original_answer: Originla assistant answer to be written.
        max_words: Maximum allowed words in the rewritten answer.
        max_sentences: Maximum allowed sentences in the rewritten answer.

    Returns:
        A formatted prompt string to send to the LLM for rewriting.
    """
    return f"""
Rewrite the following answer so it is:
- Natural and conversational
- Concise (<= {max_words} words, <= {max_sentences} sentences)
- Same meaning, no extra info
- No disclaimers

Answer to rewrite:
{original_answer}
""".strip()