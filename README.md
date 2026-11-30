# Enterprise MCP Agent

An enterprise-style HR AI assistant built with **Model Context Protocol (MCP)**, **Agent2Agent (A2A)**, **LangChain**, and **Ollama**.

The system allows users to interact with HR data through a conversational AI agent. It retrieves employee information and leave records using MCP tools and delegates leave-balance discrepancy investigations to a separate A2A agent.

## Architecture

```text
                   User
                    |
                    v
              main.py
                    |
                    v
             Primary AI Agent
          (LangChain + Ollama)
                    |
          +---------+---------+
          |                   |
          v                   v
      MCP Client          A2A Client
          |                   |
          v                   v
      MCP Server       HR Escalation Agent
          |                   |
          v                   v
    HR JSON Records     Investigation Executor
          |                   |
          v                   v
   Employee / Leave     Investigation Report
       Details
```

## Technology Stack

- Python 3.11+
- uv – dependency and project management
- LangChain – AI agent orchestration
- Ollama – local language model inference
- Qwen 2.5 3B – local LLM
- MCP – standardized access to HR tools and resources
- A2A SDK – communication between independent agents
- FastAPI / Starlette and Uvicorn – A2A service
- HTTPX – asynchronous HTTP communication
- Pytest – automated testing

## Project Structure

```text
enterprise-mcp-agent/
│
├── a2a_service/
│   ├── __init__.py
│   ├── client.py
│   ├── escalation_executor.py
│   └── server.py
│
├── agents/
│   ├── __init__.py
│   ├── mcp_client.py
│   └── primary_agent.py
│
├── data/
│   ├── employees.json
│   ├── leave_records.json
│   └── escalation_records.json
│
├── docs/
│
├── mcp_server/
│   ├── __init__.py
│   └── server.py
│
├── tests/
│   ├── test_a2a_client.py
│   └── test_mcp_integration.py
│
├── main.py
├── pyproject.toml
├── uv.lock
└── README.md
```

## Features

### 1. MCP HR Server

The MCP server exposes HR capabilities through three tools:

- `get_employee_details` – retrieves employee information.
- `get_leave_balance` – retrieves the remaining leave balance.
- `get_leave_history` – retrieves employee leave history.

It also exposes a company leave-policy resource and an employee-assistant prompt.

### 2. A2A HR Escalation Agent

A separate A2A agent handles leave-balance discrepancy investigations.

Workflow:

1. Receives an employee ID and reported leave balance.
2. Reads the official HR leave record.
3. Compares the reported and official balances.
4. Calculates the difference.
5. Generates an HR investigation report.
6. Returns the result as an A2A task artifact.

### 3. Primary AI Agent

The LangChain-based primary agent uses the local Qwen 2.5 3B model through Ollama.

It can:
- Retrieve employee details.
- Check leave balances.
- Retrieve leave history.
- Escalate discrepancies to the A2A investigation agent.

## Setup

### Prerequisites

- Python 3.11 or later
- uv
- Ollama
- Git

Pull the model:

```powershell
ollama pull qwen2.5:3b
```

### Install dependencies

Clone the repository and enter the project directory:

```powershell
git clone https://github.com/mdniyasvp/enterprise-mcp-agent.git
cd enterprise-mcp-agent
```

Install dependencies:

```powershell
uv sync
```

## Running the Project

### Terminal 1 – Start the A2A server

```powershell
uv run uvicorn a2a_service.server:app --host 127.0.0.1 --port 9999
```

The A2A Agent Card is available at:

```text
http://127.0.0.1:9999/.well-known/agent-card.json
```

### Terminal 2 – Start the primary agent

```powershell
uv run python main.py
```

Enter an HR-related question when prompted.

Example questions:

```text
Find the employee details for EMP001.

What is the remaining leave balance of EMP001?

Show the leave history for EMP001.

EMP001 claims that he has only 12 leave days remaining,
but the official HR system may show a different balance.
Investigate this discrepancy.
```

## Testing

Run the automated test suite:

```powershell
uv run python -m pytest -v
```

### Current test coverage

| Test | Purpose |
|---|---|
| `test_detects_leave_discrepancy` | Verifies discrepancy calculation |
| `test_no_discrepancy` | Verifies matching balances |
| `test_unknown_employee` | Handles unknown employee IDs |
| `test_mcp_tools_integration` | Tests MCP tool discovery and execution |

**Latest verified result:** 4 tests passed.

## Example Investigation

Input:

```json
{
  "employee_id": "EMP001",
  "reported_balance": 12,
  "details": "Employee reports an incorrect leave balance."
}
```

Investigation result:

```text
HR INVESTIGATION REPORT

Employee ID: EMP001
Reported Balance: 12
Official HR Balance: 16
Difference: 4

Investigation Status: Discrepancy detected

Recommendation:
Refer the discrepancy to the HR administrator
for verification of leave transactions.
```

## Current Scope and Limitations

- Uses local JSON files as demonstration HR data.
- Uses a locally hosted Ollama model.
- The A2A service is currently a local prototype and does not yet implement production authentication or authorization.
- HR investigation results are recommendations, not automatic changes to employee records.

## Future Improvements

- Add authentication and authorization.
- Integrate a persistent database.
- Add human approval for sensitive HR actions.
- Add structured logging and observability.
- Improve error handling and input validation.
- Add more comprehensive end-to-end tests.

## Author

**Muhammed Niyas V P**

GitHub: https://github.com/mdniyasvp