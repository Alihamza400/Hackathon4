import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def deploy_assistant():
    print("🚀 Deploying Course Companion FTE (Phase 1)...")

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    if not client.api_key:
        print("❌ Error: OPENAI_API_KEY not found.")
        return

    # 1. Read System Prompt
    with open("system_prompt.md", "r") as f:
        instructions = f.read()

    # 2. Define Tools (Function Calling)
    # These map directly to your FastAPI endpoints
    tools = [
        {
            "type": "function",
            "function": {
                "name": "list_courses",
                "description": "Get a list of all available educational courses.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_lesson_content",
                "description": "Retrieve the full content of a specific lesson using its lesson_id.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "lesson_id": {"type": "string", "description": "The unique ID of the lesson (e.g., 'lesson-aad-01')"}
                    },
                    "required": ["lesson_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_skill_explanation",
                "description": "Get a deterministic, rule-based explanation for a concept (Socratic, Concept Explainer, etc).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "skill_name": {
                            "type": "string", 
                            "enum": ["concept-explainer", "socratic-tutor", "quiz-master"],
                            "description": "The type of pedagogical skill to apply."
                        }
                    },
                    "required": ["skill_name"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_quiz",
                "description": "Retrieve quiz questions for a specific lesson.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "lesson_id": {"type": "string", "description": "The unique ID of the lesson."}
                    },
                    "required": ["lesson_id"]
                }
            }
        }
    ]

    print("🛠️ Creating/Updating OpenAI Assistant...")
    try:
        assistant = client.beta.assistants.create(
            name="Course Companion FTE",
            instructions=instructions,
            model="gpt-4o",
            tools=tools
        )
        
        # Save Assistant ID to .env for the test script
        with open(".env", "a") as f:
            f.write(f"\nASSISTANT_ID={assistant.id}")

        print("\n✅ Deployment Successful!")
        print(f"Assistant ID: {assistant.id}")
        print("-" * 30)
        print("Next Step: Run 'python test_connection.py' to verify communication.")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    deploy_assistant()
