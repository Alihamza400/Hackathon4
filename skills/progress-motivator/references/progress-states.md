# Progress States

## Canonical Inputs

1. `completion_pct`
2. `recent_quiz_avg`
3. `attempt_count_7d`
4. `streak_days`
5. `missed_objectives_count`
6. `last_active_days_ago`

## State Definitions

1. Launching
Condition: completion below 15 percent and attempt_count_7d <= 2.
Focus: onboarding and routine setup.

2. Building
Condition: completion 15-50 percent and recent_quiz_avg between 50 and 75.
Focus: consistency and misconception cleanup.

3. Consolidating
Condition: completion 50-85 percent and recent_quiz_avg >= 70.
Focus: retention, mixed practice, transfer.

4. Mastery Push
Condition: completion above 85 percent and recent_quiz_avg >= 80.
Focus: challenge tasks and exam-style readiness.

5. At Risk
Condition: last_active_days_ago >= 5 or recent_quiz_avg < 50.
Focus: rapid re-engagement and quick wins.

## Priority Rules

1. If At Risk condition is met, assign At Risk regardless of other states.
2. Break ties by lowest completion state.
3. Recompute state after each session update.
