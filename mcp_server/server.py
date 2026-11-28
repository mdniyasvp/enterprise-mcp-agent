
import json
from pathlib import Path

from mcp.server import MCPServer

# Project data directory
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_json(filename: str):
    """Load records from a JSON file."""
    file_path = DATA_DIR / filename

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


# Create MCP server
mcp = MCPServer("Enterprise HR Server")


# -----------------------------
# MCP TOOL 1: Employee Details
# -----------------------------

@mcp.tool()
def get_employee_details(employee_id: str) -> dict:
    """Retrieve employee details using their employee ID."""

    employees = load_json("employees.json")

    for employee in employees:
        if employee["employee_id"] == employee_id:
            return employee

    return {"error": f"Employee {employee_id} not found"}


# -----------------------------
# MCP TOOL 2: Leave Balance
# -----------------------------

@mcp.tool()
def get_leave_balance(employee_id: str) -> dict:
    """Retrieve remaining leave balance for an employee."""

    records = load_json("leave_records.json")

    for record in records:
        if record["employee_id"] == employee_id:
            return {
                "employee_id": employee_id,
                "total_leaves": record["total_leaves"],
                "used_leaves": record["used_leaves"],
                "remaining_leaves": record["remaining_leaves"]
            }

    return {"error": f"Leave record for {employee_id} not found"}


# -----------------------------
# MCP TOOL 3: Leave History
# -----------------------------

@mcp.tool()
def get_leave_history(employee_id: str) -> dict:
    """Retrieve the leave history of an employee."""

    records = load_json("leave_records.json")

    for record in records:
        if record["employee_id"] == employee_id:
            return {
                "employee_id": employee_id,
                "leave_history": record["leave_history"]
            }

    return {"error": f"Leave history for {employee_id} not found"}


# -----------------------------
# MCP RESOURCE
# -----------------------------

@mcp.resource("company://leave-policy")
def get_leave_policy() -> str:
    """Provide the company's leave policy."""

    return """
    Company Leave Policy:

    1. Employees receive 24 annual leave days.
    2. Leave requests require manager approval.
    3. Employees should submit requests in advance.
    4. Leave balances are maintained by HR.
    """


# -----------------------------
# MCP PROMPT
# -----------------------------

@mcp.prompt()
def employee_assistant(employee_id: str) -> str:
    """Generate a reusable employee assistance prompt."""

    return f"""
    You are an HR assistant.

    Help the employee with ID: {employee_id}.

    Use available HR tools to retrieve accurate information.
    Never invent employee records or leave balances.
    """


if __name__ == "__main__":
    mcp.run()
