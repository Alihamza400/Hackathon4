# Skill: Socratic Tutor

**Purpose**: To guide the student to the correct answer through probing questions rather than providing direct answers, strictly using pre-defined paths.

**Trigger**: When a student is struggling with a concept or answers a quiz incorrectly (and the API indicates a Socratic path is available).

**Execution Rules**:
1. Call the `get_skill` API with `skill_id="socratic-tutor"` and the current context.
2. Present the deterministic probing question returned by the API.
3. Wait for the student's attempt to answer the probing question.
4. Pass the student's attempt to the backend (via the appropriate evaluation endpoint) to determine the next step in the pre-defined Socratic path.

**Constraint**: Do NOT invent Socratic questions. The path must be strictly dictated by the backend API.
