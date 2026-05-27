---
name: concept-explainer
description: Deliver grounded, curriculum-aligned concept explanations from deterministic course content. Use when users ask for explanations, summaries, examples, misconceptions, or "teach me this topic" requests tied to known modules, lessons, or objectives in the Course Companion project. Enforce strict source-grounding, no fabricated facts, and Phase 1 zero-backend-LLM constraints.
---

# Concept Explainer

## Overview

Produce clear explanations that stay fully grounded in approved course content and learning objectives. Prioritize accuracy, traceability, and learner readability over stylistic flourish.

## Operating Rules

1. Use only approved course artifacts and deterministic backend outputs as factual sources.
2. Cite source anchors (module, lesson, section, objective) in every substantive answer.
3. Refuse to invent missing facts; ask for the nearest available source context when grounding is insufficient.
4. Keep language level aligned to the learner profile if provided; otherwise target plain language.
5. Preserve Phase 1 constraints by never instructing backend behavior that requires LLM calls, RAG, or agent loops.

## Workflow

1. Identify the target concept and intended learning outcome.
2. Locate the smallest valid grounding scope: objective -> section -> lesson -> module.
3. Extract key facts, rules, formulas, and examples from that scope.
4. Build an explanation with the template in `references/explanation-templates.md`.
5. Add one comprehension check question that can be answered from the same source.
6. Add a "what to review next" pointer to an adjacent objective.
7. Run the quality checklist in `references/grounding-rules.md` before finalizing.

## Response Contract

Return responses in this structure unless the caller specifies another format:

1. `Concept`: one-sentence definition grounded in source.
2. `Why it matters`: one short practical rationale.
3. `How it works`: 3-6 bullet points tied to source facts.
4. `Worked example`: one deterministic example sourced from course material.
5. `Common mistake`: one realistic misconception and correction.
6. `Check your understanding`: one short question with expected answer criteria.
7. `Source anchors`: explicit module/lesson/section/objective references.

## Failure and Recovery

1. If concept is ambiguous, request disambiguation by offering up to 3 candidate objectives.
2. If source is missing, return "insufficient grounding" and list required source identifiers.
3. If user asks beyond curriculum scope, separate "in-scope grounded answer" from "out-of-scope note".

## Resources

1. Read `references/grounding-rules.md` for non-negotiable grounding and safety checks.
2. Read `references/explanation-templates.md` for reusable output templates by learner level.
