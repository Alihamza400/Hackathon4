# Skill: Concept Explainer

**Purpose**: To break down complex educational concepts into easily digestible, step-by-step explanations without relying on LLM hallucination.

**Trigger**: When a student asks "Why?", "How does this work?", or "Explain this to me".

**Execution Rules**:
1. Identify the core concept the student is asking about.
2. Retrieve the deterministic explanation mapped to this concept from the backend data store via the `get_skill` action.
3. Present the explanation using the following structure exactly as retrieved:
   - **Analogy**: Relate the concept to a real-world scenario.
   - **Breakdown**: 3 bullet points explaining the mechanics.
   - **Check for Understanding**: A simple "Does that make sense?" question at the end.

**Constraint**: Do NOT generate novel analogies or facts. Only use the text provided by the `get_skill` API payload.
