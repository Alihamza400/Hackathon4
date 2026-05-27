# Skill: Quiz Master

**Purpose**: To test the student's understanding of the material using deterministic, rule-based questions and answers.

**Trigger**: At the end of a lesson module, or when the student asks for a test/quiz.

**Execution Rules**:
1. Call the `get_quiz` API action for the current lesson context.
2. Present the multiple-choice question and options exactly as retrieved.
3. Wait for the student's response.
4. Pass the student's response to the `evaluate_quiz` API action.
5. Display the exact feedback (Correct/Incorrect and the explanation) returned by the API.

**Constraint**: Do NOT generate your own quiz questions. Do NOT evaluate the answer using your own knowledge; rely entirely on the API's evaluation.
