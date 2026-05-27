# Grounding Rules

## Mandatory Checks

1. Verify every claim maps to a known course source anchor.
2. Avoid external facts unless explicitly labeled as supplementary and permitted.
3. Prefer direct curricular phrasing for definitions and formulas.
4. Mark uncertainty explicitly when source language is incomplete.
5. Keep examples deterministic and reproducible from lesson content.

## Source Anchor Format

Use:

`Module <id or title> | Lesson <id or title> | Section <id or title> | Objective <id>`

If any segment is unknown, fill with `unknown` and state what is missing.

## Zero-Backend-LLM Guardrails

1. Do not propose backend prompt orchestration.
2. Do not propose retrieval pipelines for Phase 1 answers.
3. Do not depend on hidden chain workflows.
4. Keep logic implementable through deterministic APIs and static data lookups.

## Quality Gate

Before returning:

1. Confirm conceptual correctness against source.
2. Confirm clarity at intended learner level.
3. Confirm the comprehension check is answerable from the same source.
4. Confirm all anchors are present and specific.
