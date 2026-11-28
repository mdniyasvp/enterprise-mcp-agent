
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_ollama import ChatOllama

from agents.mcp_client import call_mcp_tool


# --------------------------------
# MCP TOOL 1
# --------------------------------

@tool
async def get_employee_details(employee_id: str) -> str:
    """Retrieve employee information using employee ID."""

    return await call_mcp_tool(
        "get_employee_details",
        {"employee_id": employee_id}
    )


# --------------------------------
# MCP TOOL 2
# --------------------------------

@tool
async def get_leave_balance(employee_id: str) -> str:
    """Check the remaining annual leave balance of an employee."""

    return await call_mcp_tool(
        "get_leave_balance",
        {"employee_id": employee_id}
    )


# --------------------------------
# MCP TOOL 3
# --------------------------------

@tool
async def get_leave_history(employee_id: str) -> str:
    """Retrieve the leave history of an employee."""

    return await call_mcp_tool(
        "get_leave_history",
        {"employee_id": employee_id}
    )


# --------------------------------
# INITIALIZE LLM
# --------------------------------

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)


# --------------------------------
# CREATE AGENT
# --------------------------------

hr_agent = create_agent(
    model=llm,
    tools=[
        get_employee_details,
        get_leave_balance,
        get_leave_history
    ],
    system_prompt="""
    You are an Enterprise HR Assistant.

    Your responsibilities:

    1. Answer employee-related questions.
    2. Use available tools to retrieve employee information.
    3. Never invent employee records.
    4. Never assume leave balances.
    5. If an employee does not exist, clearly explain that.
    6. Provide concise and accurate answers.
    """
)


async def ask_hr_agent(question: str):

    response = await hr_agent.ainvoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    return response["messages"][-1].content
