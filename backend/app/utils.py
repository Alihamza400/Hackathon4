from __future__ import annotations

import json
import re
from typing import Any


def normalize_text(value: str) -> str:
    lowered = value.lower().strip()
    lowered = re.sub(r"[^a-z0-9\s]", "", lowered)
    lowered = re.sub(r"\s+", " ", lowered)
    return lowered


def parse_json_column(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (dict, list)):
        return value
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return None
    return None


def evaluate_answer(question_type: str, answer_key: Any, submitted: Any) -> bool:
    if question_type == "mcq_single":
        if isinstance(submitted, str) and submitted.isdigit():
            submitted = int(submitted)
        return submitted == (answer_key or {}).get("correct_index")

    if question_type == "true_false":
        if isinstance(submitted, str):
            s = submitted.strip().lower()
            if s in {"true", "1", "yes"}:
                submitted = True
            elif s in {"false", "0", "no"}:
                submitted = False
        return bool(submitted) == bool((answer_key or {}).get("correct_boolean"))

    if question_type == "short_text":
        expected = (answer_key or {}).get("correct_text")
        if expected is None:
            return False
        return normalize_text(str(submitted)) == normalize_text(str(expected))

    return False

