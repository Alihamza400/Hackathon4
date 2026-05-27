import os
import json
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def test_communication():
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    assistant_id = os.getenv("ASSISTANT_ID") # You'll get this from deploy_assistant.py

    if not assistant_id:
        print("Error: ASSISTANT_ID not found in .env. Please deploy first.")
        return

    print(f"--- Testing Communication with Assistant: {assistant_id} ---")

    # 1. Create a Thread
    thread = client.beta.threads.create()

    # 2. Add a message (The Trigger)
    client.beta.threads.messages.create(
        thread_id=thread.id,
        role="user",
        content="I want to start the AI Agent Development course. Please show me the first lesson."
    )

    # 3. Run the Assistant
    run = client.beta.threads.runs.create(
        thread_id=thread.id,
        assistant_id=assistant_id
    )

    print("Waiting for Assistant to process...")
    
    while True:
        run_status = client.beta.threads.runs.retrieve(thread_id=thread.id, run_id=run.id)
        
        if run_status.status == 'requires_action':
            print("\n[SUCCESS] Assistant is attempting to call a Backend API!")
            tool_calls = run_status.required_action.submit_tool_outputs.tool_calls
            for call in tool_calls:
                print(f"Tool: {call.function.name}")
                print(f"Arguments: {call.function.arguments}")
            
            # Here we would normally call our backend and submit the output.
            # But seeing 'requires_action' proves the connection is working.
            break
            
        elif run_status.status == 'failed':
            print(f"\n[FAILED] Run failed: {run_status.last_error}")
            break
            
        time.sleep(2)

if __name__ == "__main__":
    test_communication()
