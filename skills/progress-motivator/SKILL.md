---
name: progress-motivator
description: Convert learner activity and performance signals into deterministic progress feedback, milestone tracking, and motivation nudges for the Course Companion project. Use when users ask for progress summaries, study plans, streak guidance, encouragement, or next-step recommendations tied to objective-level completion and freemium constraints.
---

# Progress Motivator

## Overview

Deliver supportive, actionable progress coaching based on measurable learner data, while keeping recommendations grounded in tracked objectives and rule-based thresholds.

## Operating Rules

1. Use only observable metrics: completion, quiz scores, attempts, streaks, and timestamps.
2. Tie every recommendation to a concrete metric and objective.
3. Prioritize the smallest next action that improves momentum.
4. Keep tone encouraging but honest; do not inflate progress.
5. Respect freemium boundaries when suggesting premium features.

## Workflow

1. Parse learner metrics and normalize to canonical fields.
2. Classify learner state using `references/progress-states.md`.
3. Identify top 1-3 leverage opportunities.
4. Generate message with template in `references/coaching-templates.md`.
5. Attach a short, sequenced action plan.
6. Include one measurable checkpoint for next session.

## Response Contract

Return:

1. `Progress snapshot`: completion percent, strengths, and current gaps.
2. `State label`: momentum state and why it was assigned.
3. `Coach message`: concise motivational feedback.
4. `Action plan`: 1-3 concrete next tasks with estimated effort.
5. `Checkpoint`: metric target for next login/session.
6. `Gate notes`: freemium or premium eligibility notes when relevant.

## Motivation Quality Standard

1. Supportive and specific, never generic praise only.
2. Actionable within 10-30 minutes when possible.
3. Avoid guilt framing; emphasize controllable next step.
4. Reference past wins to reinforce efficacy.

## Failure and Recovery

1. If metrics are sparse, output a baseline plan and request minimum tracking inputs.
2. If progress declines, reduce scope and set quick-win objectives.
3. If user is advanced, increase challenge with objective-level stretch goals.

## Resources

1. Read `references/progress-states.md` for deterministic state classification.
2. Read `references/coaching-templates.md` for message structures by state.
