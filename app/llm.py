import os
import re
import json
from langchain_groq import ChatGroq

MODEL_NAME = os.getenv("CLAIM_LLM_MODEL", "llama-3.3-70b-versatile")

# Matches a JSON value position containing a simple arithmetic expression,
# e.g. `"total_amount": 6418.65 + 206.35` instead of a plain number.
_ARITH_VALUE_RE = re.compile(
    r'(:\s*)(-?\d+(?:\.\d+)?(?:\s*[+\-*/]\s*-?\d+(?:\.\d+)?)+)(\s*[,}\]\r\n])'
)


def get_llm(temperature: float = 0):
    return ChatGroq(model=MODEL_NAME, temperature=temperature)


def _evaluate_simple_arithmetic(expr: str) -> str:
    """Safely evaluate a `number (op number)+` expression. Only digits,
    decimal points, +-*/, parentheses and whitespace are allowed, so this
    cannot execute arbitrary code."""
    if not re.fullmatch(r"[\d.+\-*/()\s]+", expr):
        return expr
    try:
        return repr(eval(expr, {"__builtins__": {}}, {}))
    except Exception:
        return expr


def _repair_arithmetic_in_json(content: str) -> str:
    """Some models occasionally emit a computed field as an unevaluated
    arithmetic expression (e.g. "total_amount": 6418.65 + 206.35), which is
    invalid JSON. Evaluate any such expressions before parsing."""

    def _replace(match: re.Match) -> str:
        prefix, expr, suffix = match.groups()
        return f"{prefix}{_evaluate_simple_arithmetic(expr)}{suffix}"

    return _ARITH_VALUE_RE.sub(_replace, content)


def call_llm_json(prompt: str) -> dict:
    """
    Calls the LLM with a prompt that must return JSON only,
    and parses the response into a Python dict.
    """
    llm = get_llm()
    response = llm.invoke(prompt)
    content = response.content
    if isinstance(content, list):
        # Anthropic may return content as a list of blocks
        content = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        )

    content = content.strip()
    # Strip markdown code fences if present
    if content.startswith("```"):
        content = content.strip("`")
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # Retry once after repairing stray arithmetic expressions in values
    repaired = _repair_arithmetic_in_json(content)
    try:
        return json.loads(repaired)
    except json.JSONDecodeError as e:
        raise ValueError(f"LLM did not return valid JSON: {e}\nRaw output:\n{content}")