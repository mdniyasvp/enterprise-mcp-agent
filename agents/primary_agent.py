
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_ollama import ChatOllama

from agents.mcp_client import call_mcp_tool
from a2a_service.client import request_escalation


# --------------------------------
# 1. INITIALIZE LLM
# --------------------------------

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0,
)


# --------------------------------
# 2. MCP TOOL: EMPLOYEE DETAILS
# --------------------------------

@tool
async def get_employee_details(employee_id: str) -> str:
    """Retrieve employee information using employee ID."""

    return await call_mcp_tool(
        "get_employee_details",
        {"employee_id": employee_id},
    )


# --------------------------------
# 3. MCP TOOL: LEAVE BALANCE
# --------------------------------

@tool
async def get_leave_balance(employee_id: str) -> str:
    """Check the remaining annual leave balance."""

    return await call_mcp_tool(
        "get_leave_balance",
        {"employee_id": employee_id},
    )


# --------------------------------
# 4. MCP TOOL: LEAVE HISTORY
# --------------------------------

@tool
async def get_leave_history(employee_id: str) -> str:
    """Retrieve the leave history of an employee."""

    return await call_mcp_tool(
        "get_leave_history",
        {"employee_id": employee_id},
    )


# --------------------------------
# 5. A2A TOOL: ESCALATE DISPUTE
# --------------------------------


@tool
async def escalate_leave_discrepancy(
    employee_id: str,
    reported_remaining_days: int,
    details: str = "",
) -> str:
    """
    Delegate a disputed leave balance investigation
    to the independent HR Escalation Agent.
    """

    return await request_escalation(
        employee_id=employee_id,
        reported_remaining_days=reported_remaining_days,
        details=details,
    )

# --------------------------------
# 6. CREATE PRIMARY HR AGENT
# --------------------------------

hr_agent = create_agent(
    model=llm,
    tools=[
        get_employee_details,
        get_leave_balance,
        get_leave_history,
        escalate_leave_discrepancy,
    ],
    system_prompt="""
    You are an Enterprise HR Assistant.

    Your responsibilities:

    1. Retrieve employee information using MCP tools.
    2. Retrieve official leave balances before answering
       leave-balance questions.
    3. Retrieve leave history when necessary.
    4. If an employee disputes their leave balance:
       - Retrieve the official balance.
       - Identify the employee's reported balance.
       - Delegate the investigation using the A2A tool.
       - Explain the investigation result.
    5. Never invent employee records or balances.
    6. Never claim an investigation was completed
       unless the escalation agent returns a result.
    7. Provide concise and accurate answers.
    """,
)


# --------------------------------
# 7. ASK THE HR AGENT
# --------------------------------

async def ask_hr_agent(question: str):

    response = await hr_agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": question,
            }
        ]
    })

    return response["messages"][-1].content
