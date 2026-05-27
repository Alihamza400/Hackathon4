# Courses Content Pack

This folder contains Phase 1 enterprise-grade course content packs for:

1. `ai-agent-development`
2. `cloud-native-python`
3. `modern-python`
4. `generative-ai-fundamentals`

## Important

1. Content in lesson JSON files is original curriculum synthesis for your app.
2. `sources.json` files contain canonical source links used for topic grounding and drift review.
3. `assessment_blueprint.json` files define auditable scoring and difficulty targets.
4. `ENTERPRISE_QUALITY_STANDARD.md` defines release quality gates.
5. Do not bulk copy third-party platform text without checking license/terms for each source.

## Suggested ingestion flow

1. Upload each lesson JSON to Cloudflare R2 with stable keys.
2. Insert course/module/lesson metadata into MySQL tables.
3. Insert R2 pointers into `lesson_assets` with `asset_type='content_json'`.
4. Register course-level metadata (`competency_outcomes`, policy fields) in your backend catalog service.
5. Run deterministic content QA checks before enabling `is_published=true`.

## Enterprise Release Checklist

1. JSON parse validation: pass.
2. Objective coverage: every lesson has one `objective_code`.
3. Assessment coverage: each course has `assessment_blueprint.json`.
4. Capstone presence: each course includes at least one capstone lesson.
5. Review pipeline: `review_workflow.json` stage approvals complete.
