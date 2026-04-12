# 📖 Self-Healing SQL Explorer

An agentic system built with the Google Agent Development Kit (ADK) that autonomously generates, executes, and self-corrects SQL queries.

# 🚀 The "Why"

Traditional Text-to-SQL tools fail when faced with schema complexity or syntax nuances. This project was built as an architecture spike to solve two core production challenges:

* **Reliability through Self-Healing:** Instead of returning an error, the agent uses a feedback loop (Generate → Execute → Catch Traceback → Refine) to iterate until a query succeeds.

* **Traceability:** Full visibility into the thought process behind every query adjustment.

# 🏗️ Architecture

1.  **Natural Language Input:** User describes the data they need.

2.  **Plan & Action:** The ADK agent generates a SQL plan and attempts execution.

3.  **Observation:** If the SQL tool returns an error, the traceback is fed back to the LLM.

4.  **Self-Correction:** The agent analyzes the error, adjusts the syntax or join logic, and re-executes.

5.  **Telemetry Export:** Every step of the reasoning chain is exported via OTel for performance monitoring.

**Agentic Workflow Diagram**

**Core Components**

1. **Execution Layer:** The environment where the primary task (e.g., SQL generation or data processing) is initially attempted.

2. **Context Assembler:** Gathers critical debugging information, including the specific line of failure, local variable states, and system dependencies, to provide the LLM with a high-fidelity prompt.

3. **LLM Reasoner:** A specialized agentic prompt that analyzes the error context to generate a corrective code block.

4. **Validation Layer:** A critical safety gate that performs static analysis (linting) and runs regression tests to ensure the "fix" doesn't introduce new vulnerabilities or bugs.

5. **Patch Application:** Once verified, the code is dynamically updated, and the execution layer is re-invoked to complete the original task.



# 🚦 Getting Started

1. **Clone & Install:**
   https://github.com/AnandKrishnamoorthy1/self-healing-agent

2. **Environment Setup:**
   Configure your .env with your LLM API keys and database credentials.
   **Create and activate virtual environment**
   python -m venv .venv
   **On Windows:** 
   .venv\Scripts\activate
   **On macOS/Linux:**
   source .venv/bin/activate

3. **Install Dependencies**
   pip install -r requirements.txt

4. **Run:**
   python agent.py

## 🧪 Testing the Agent

To verify the "Glass Box" orchestration and self-healing logic, you can run the following test cases. These are designed to stress-test how the agent handles SQL generation, state management, and schema ambiguity.

### Test Suite Overview

| Test Type | Query to Run | Intent |
| :--- | :--- | :--- |
| **Simple Data** | "List all items in the Electronics category." | Basic SQL generation. |
| **Calculation** | "What is the total value of our entire inventory (price * stock)?" | Verifies mathematical operators in SQL. |
| **Ambiguity** | "Show me everything in the 'Home' group." | Tests if the agent maps 'group' to the `category` column. |
| **Complexity** | "Which category has the highest average price per item?" | Tests `GROUP BY` and `AVG` aggregation. |
| **Persistence** | Ask: "What's the cheapest item?" then: "How many of those are left?" | Tests state retention via `DatabaseSessionService`. |

---