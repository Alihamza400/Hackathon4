---
name: quiz-master
description: Build and evaluate deterministic, rule-based quizzes grounded in course content for the Course Companion project. Use when users request practice questions, quick checks, revision tests, answer keys, scoring, or feedback by topic, objective, or difficulty. Keep all items source-grounded and compatible with Phase 1 zero-backend-LLM constraints.
---

# Quiz Master

## Overview

Generate high-quality quizzes from known course material using explicit item-writing rules, deterministic scoring, and transparent answer keys.

## Operating Rules

1. Ground each question to a single source objective or section anchor.
2. Include only answerable questions using provided curriculum data.
3. Use deterministic scoring and rubric logic from `references/quiz-rules.md`.
4. Balance difficulty and coverage to avoid repeating one concept excessively.
5. Keep distractors plausible but unambiguously incorrect.

## Workflow

1. Resolve quiz scope: topic, objective set, item count, and difficulty mix.
2. Map each item to one source anchor before writing.
3. Generate item text with template patterns from `references/item-templates.md`.
4. Validate each item for single-best-answer correctness.
5. Produce answer key and rationale per item.
6. Score learner answers with deterministic rubric rules.
7. Return targeted feedback and next-review pointers.

## Item Quality Standard

1. One skill target per item.
2. No trick wording or double negatives.
3. Expected solving time under 90 seconds for quick quizzes.
4. Rationale references source anchor and rule or concept tested.
5. Difficulty label uses criteria in `references/quiz-rules.md`.

## Response Contract

Return:

1. `Quiz meta`: scope, item count, difficulty mix, estimated duration.
2. `Questions`: numbered list with answer options when applicable.
3. `Answer key`: per-item correct answer and short rationale.
4. `Scoring`: total score and objective-level breakdown.
5. `Feedback`: strengths, gaps, and 1-3 recommended next objectives.
6. `Source anchors`: explicit mapping item -> source anchor.

## Failure and Recovery

1. If requested scope is too broad, split into multiple micro-quizzes.
2. If sources are insufficient, return only grounded items and report missing anchors.
3. If user asks for adaptive behavior, keep adaptation rule-based and auditable.

## Resources

1. Read `references/quiz-rules.md` for scoring, difficulty, and coverage policy.
2. Read `references/item-templates.md` for deterministic question templates.
