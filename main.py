import os
import sqlite3
import asyncio
from dotenv import load_dotenv

# Google ADK 1.0 Standard Imports
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.adk.plugins import ReflectAndRetryToolPlugin
from google.genai.types import Content, Part # Required for structured messaging

# 1. Environment Setup
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY", "")

# 2. THE TOOL
def query_database(sql_query: str):
    try:
        conn = sqlite3.connect("inventory.db")
        cursor = conn.cursor()
        cursor.execute(sql_query)
        result = cursor.fetchall()
        cols = [d[0] for d in cursor.description] if cursor.description else []
        conn.close()
        return {"columns": cols, "data": result}
    except Exception as e:
        return f"SQL Error: {str(e)}"

# 3. THE INFRASTRUCTURE
session_service = DatabaseSessionService(db_url="sqlite+aiosqlite:///./agent_sessions.db")
retry_plugin = ReflectAndRetryToolPlugin(max_retries=3)

# 4. THE AGENT
sql_agent = LlmAgent(
    name="sql_explorer",
    model="gemini-flash-latest", 
    instruction="Data analyst for 'inventory' table. Fix SQL errors via reflection.",
    tools=[query_database]
)

# 5. THE RUNNER (The Engine Room)
runner = Runner(
    app_name="InventoryManager",
    agent=sql_agent,
    session_service=session_service,
    plugins=[retry_plugin]
)

async def chat_loop():
    print("\n🤖 Agentic SQL Explorer Online!")
    print("-----------------------------------")
    
    # Identifiers
    USER_ID = "local_user"
    SESSION_ID = "inventory_chat_4"

    # --- SESSION SHIELD ---
    # We must ensure the session exists in the DB before running.
    try:
        await session_service.get_session(app_name="InventoryManager", session_id=SESSION_ID)
    except:
        # If not found, create it!
        await session_service.create_session(
            app_name="InventoryManager", 
            user_id=USER_ID, 
            session_id=SESSION_ID
        )

    while True:
        user_input = input("User: ")
        if user_input.lower() in ['exit', 'quit']:
            break
            
        try:
            # Packaging the message into the 2026 'Content' format
            new_message = Content(parts=[Part(text=user_input)])

            # runner.run_async returns an iterator of events
            events = runner.run_async(
                user_id=USER_ID,
                session_id=SESSION_ID,
                new_message=new_message
            )

            async for event in events:
                if event.is_final_response():
                    print(f"\nAgent: {event.content.parts[0].text}\n")
            
        except Exception as e:
            print(f"\n❌ Runner Error: {e}\n")

if __name__ == "__main__":
    asyncio.run(chat_loop())