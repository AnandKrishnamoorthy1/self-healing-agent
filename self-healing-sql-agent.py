import asyncio
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService # Agnostic local storage
from google.adk.plugins import RetryAndReflectPlugin
from tools import query_database # Your SQL tool from before

# 1. Setup Agnostic Session (Local SQLite)
# This means your agent's memory persists without needing a Google Cloud DB.
session_service = DatabaseSessionService(connection_string="sqlite:///agent_sessions.db")

# 2. Define the Agent (Agnostic Brain)
# Using LiteLLM allows you to just change 'model_name' to switch clouds.
sql_agent = LlmAgent(
    name="sql_explorer",
    model_name="openai/gpt-4o", # Swap to 'anthropic/claude-3-7-sonnet' anytime
    instruction="Execute SQL and fix errors if they occur.",
    tools=[query_database]
)

# 3. Add the Self-Healing Loop
# This is a core ADK feature that works locally or in the cloud.
retry_plugin = RetryAndReflectPlugin(max_retries=3)

# 4. The Runner
# This manages the execution loop on your local machine.
runner = Runner(
    agent=sql_agent,
    session_service=session_service,
    plugins=[retry_plugin]
)

async def main():
    response = await runner.run("Show me sales for 'Q1' from the 'inventory' table.")
    print(f"Agent Output: {response.content}")

if __name__ == "__main__":
    asyncio.run(main())