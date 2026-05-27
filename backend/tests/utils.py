import json
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas import QuizQuestionOut
import uuid

def seed_test_data(db: Session):
    # This is a simplified seeder for tests
    # In a real scenario, we might parse the actual course JSONs
    
    # 1. Add a test user
    user_id = "test-user-id"
    db.execute(
        text("INSERT INTO users (id, email, password_hash, status) VALUES (:id, :email, :pw, 'active')"),
        {"id": user_id, "email": "test@example.com", "pw": "hashed_pw"}
    )
    
    # 2. Add a test course/lesson
    course_id = "course-ai-agent-development"
    lesson_id = "lesson-aad-01"
    db.execute(
        text("INSERT INTO courses (id, slug, title, is_published) VALUES (:id, :slug, :title, 1)"),
        {"id": course_id, "slug": "ai-agent-development", "title": "AI Agent Development"}
    )
    db.execute(
        text("INSERT INTO modules (id, course_id, position, title, is_published) VALUES ('mod-1', :cid, 1, 'Module 1', 1)"),
        {"cid": course_id}
    )
    db.execute(
        text("INSERT INTO lessons (id, module_id, position, title, objective_code, is_published) VALUES (:lid, 'mod-1', 1, 'Lesson 1', 'OBJ-1', 1)"),
        {"lid": lesson_id}
    )
    
    # 3. Add a test quiz question
    question_id = str(uuid.uuid4())
    db.execute(
        text("""
            INSERT INTO quiz_questions 
            (id, lesson_id, objective_code, question_type, difficulty, prompt, options_json, answer_key_json, points, is_active)
            VALUES 
            (:id, :lid, 'OBJ-1', 'mcq_single', 'easy', 'Test Prompt', :options, :answer, 1.0, 1)
        """),
        {
            "id": question_id,
            "lid": lesson_id,
            "options": json.dumps(["Opt A", "Opt B"]),
            "answer": json.dumps({"correct_index": 0})
        }
    )
    db.commit()
    return {"user_id": user_id, "lesson_id": lesson_id, "question_id": question_id}
