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

import os
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from openinference.instrumentation.google_adk import GoogleADKInstrumentor


# 1. Setup Resource (Identifies your service in Jaeger)
resource = Resource.create({"service.name": "self-healing-sql-agent"})

# 2. Setup the Tracer Provider
provider = TracerProvider(resource=resource)

# 3. Configure the OTLP Exporter (Point to local Jaeger)
otlp_exporter = OTLPSpanExporter(endpoint="http://localhost:4317", insecure=True)

# 4. Add the Span Processor
provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
trace.set_tracer_provider(provider)

# 5. Instrument Google ADK
# This automatically captures the agent's thought process and tool calls
GoogleADKInstrumentor().instrument()

print("Tracing initialized. View at http://localhost:16686")


# 1. Environment Setup
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY", "")

# Configuration from environment
CONFIG = {
    "DB_URL": os.getenv("AGENT_DB_URL", "sqlite+aiosqlite:///./agent_sessions.db"),
    "DB_FILE": os.getenv("INVENTORY_DB", "inventory.db"),
    "MODEL": os.getenv("AGENT_MODEL", "gemini-flash-latest"),
    "MAX_RETRIES": int(os.getenv("MAX_RETRIES", "3")),
    "JAEGER_ENDPOINT": os.getenv("JAEGER_ENDPOINT", "http://localhost:4317"),
}

# 2. THE TOOL
def query_database(sql_query: str):
    try:
        conn = sqlite3.connect(CONFIG["DB_FILE"])
        cursor = conn.cursor()
        cursor.execute(sql_query)
        result = cursor.fetchall()
        cols = [d[0] for d in cursor.description] if cursor.description else []
        conn.close()
        return {"columns": cols, "data": result}
    except Exception as e:
        return f"SQL Error: {str(e)}"

# 3. THE INFRASTRUCTURE
session_service = DatabaseSessionService(db_url=CONFIG["DB_URL"])
retry_plugin = ReflectAndRetryToolPlugin(max_retries=CONFIG["MAX_RETRIES"])

# 4. THE AGENT
root_agent = LlmAgent(
    name="sql_explorer",
    model=CONFIG["MODEL"],
    instruction="Data analyst for 'inventory' table. Fix SQL errors via reflection.",
    tools=[query_database]
)

# 5. THE RUNNER (The Engine Room)
runner = Runner(
    app_name="InventoryManager",
    agent=root_agent,
    session_service=session_service,
    plugins=[retry_plugin]
)

async def chat_loop():
    print("\n🤖 Agentic SQL Explorer Online!")
    print("-----------------------------------")
    print("Commands: type 'help' for info, 'exit' to quit\n")
    
    # Identifiers
    USER_ID = "local_user"
    SESSION_ID = "inventory_chat_9"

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
        user_input = input("User: ").strip()
        
        if user_input.lower() in ['exit', 'quit']:
            print("Flushing traces...")
            trace.get_tracer_provider().force_flush()
            break
        
        if user_input.lower() in ['help', '?']:
            print("\n📖 Help:")
            print("  • Ask SQL questions about the 'inventory' table")
            print("  • The agent will auto-fix SQL errors")
            print("  • Type 'exit' to quit\n")
            continue
            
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