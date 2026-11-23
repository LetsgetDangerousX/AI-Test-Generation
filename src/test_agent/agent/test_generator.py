"""Test generator: asks the LLM for a pytest file and extracts the code.

Generated code is untrusted text. Nothing here executes it.
"""

import re
from dataclasses import dataclass

from test_agent.agent.llm import LLMClient, LLMResponse
from test_agent.agent.prompts import SYSTEM_PROMPT

FENCE = re.compile(r"```(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL)


@dataclass(frozen=True)
class Generation:
    """One LLM call: the prompt, the raw response, and the extracted tests."""

    prompt: str
    response: LLMResponse
    test_source: str


def extract_code(text: str) -> str:
    """Return the longest fenced code block, or the whole text if there is none."""
    blocks = FENCE.findall(text)
    if blocks:
        return max(blocks, key=len).strip() + "\n"
    return text.strip() + "\n"


def generate(llm: LLMClient, prompt: str) -> Generation:
    """Send ``prompt`` and extract the test file from the reply."""
    response = llm.complete(SYSTEM_PROMPT, prompt)
    return Generation(prompt, response, extract_code(response.text))
