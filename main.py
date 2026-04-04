import os
import sqlite3
import asyncio
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.adk.plugins import RetryAndReflectPlugin
from dotenv import load_dotenv

# 1. Load the .env file
load_dotenv()

# 2. MAP YOUR KEY: Map your 'API_KEY' to the 'GOOGLE_API_KEY' expected by Gemini
gemini_key = os.getenv("API_KEY")
if gemini_key:
    os.environ["GOOGLE_API_KEY"] = gemini_key
else:
    print("⚠️ Warning: API_KEY not found in .env file. Please check your .env.")

# 3. THE TOOL: Direct SQL Execution
def query_database(sql_query: str):
    try:
        conn = sqlite3.connect("inventory.db")
        cursor = conn.cursor()
        cursor.execute(sql_query)
        result = cursor.fetchall()
        conn.close()
        return result
    except Exception as e:
        return f"SQL Error: {str(e)}"

# 4. THE SESSION: Local persistent storage for chat history
session_service = DatabaseSessionService(connection_string="sqlite:///agent_sessions.db")

# 5. THE AGENT: Gemini Setup
sql_agent = LlmAgent(
    name="gemini_sql_explorer",
    model_name="gemini-flash-latest", # Use 'gemini-3-flash'
    instruction="""
    You are a Data Analyst. Answer user questions by querying the 'inventory' table.
    If you encounter a SQL Error, correct your query and try again.
    Always provide a friendly summary of the results.
    """,
    tools=[query_database]
)

# 6. THE HEALING: Attach the self-correction loop
retry_plugin = RetryAndReflectPlugin(max_retries=3)

# 7. THE RUNNER: Execution loop with persistence
runner = Runner(
    agent=sql_agent,
    session_service=session_service,
    plugins=[retry_plugin]
)

async def chat_loop():
    print("🤖 Gemini SQL Explorer is online! Type 'exit' to stop.")
    while True:
        user_input = input("\nUser: ")
        if user_input.lower() in ['exit', 'quit']: break
        
        # The runner automatically handles retries and session memory
        response = await runner.run(user_input)
        print(f"Agent: {response.content}")

if __name__ == "__main__":
    asyncio.run(chat_loop())