
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def run_mcp_checks():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.server"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Verify tool discovery
            tools = await session.list_tools()

            tool_names = {tool.name for tool in tools.tools}

            assert tool_names == {
                "get_employee_details",
                "get_leave_balance",
                "get_leave_history",
            }

            # 2. Verify employee details
            employee = await session.call_tool(
                "get_employee_details",
                {"employee_id": "EMP001"},
            )

            assert not employee.is_error

            employee_data = json.loads(employee.content[0].text)

            assert employee_data["name"] == "Arun Kumar"
            assert employee_data["department"] == "Engineering"

            # 3. Verify leave balance
            balance = await session.call_tool(
                "get_leave_balance",
                {"employee_id": "EMP001"},
            )

            assert not balance.is_error

            balance_data = json.loads(balance.content[0].text)

            assert balance_data["remaining_leaves"] == 16

            # 4. Verify leave history
            history = await session.call_tool(
                "get_leave_history",
                {"employee_id": "EMP001"},
            )

            assert not history.is_error

            history_data = json.loads(history.content[0].text)

            assert history_data["employee_id"] == "EMP001"
            assert history_data["leave_history"]

            return True


def test_mcp_tools_integration():
    assert asyncio.run(run_mcp_checks()) is True
