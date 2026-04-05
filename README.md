📖 **Self-Healing SQL Explorer**

An agentic system built with the Google Agent Development Kit (ADK) that autonomously generates, executes, and self-corrects SQL queries.

🚀 **The "Why"**

Traditional Text-to-SQL tools fail when faced with schema complexity or syntax nuances. This project was built as an architecture spike to solve two core production challenges:

Reliability through Self-Healing: Instead of returning an error, the agent uses a feedback loop (Generate → Execute → Catch Traceback → Refine) to iterate until a query succeeds.

🏗️ **Architecture**

Natural Language Input: User describes the data they need.

Plan & Action: The ADK agent generates a SQL plan and attempts execution.

Observation: If the SQL tool returns an error, the traceback is fed back to the LLM.

Self-Correction: The agent analyzes the error, adjusts the syntax or join logic, and re-executes.

Telemetry Export: Every step of the reasoning chain is exported via OTel for performance monitoring.

🚦 **Getting Started**

1. Clone & Install:
   https://github.com/AnandKrishnamoorthy1/self-healing-agent
2. Environment Setup:
   Configure your .env with your LLM API keys and database credentials.
3. Run:
   python main.py
