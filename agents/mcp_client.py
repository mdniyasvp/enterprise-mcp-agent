import json
from mcp import Client, StdioServerParameters

#configure our MCP server
server_params = StdioServerParameters(
    command = "uv",
    args = [
        "run",
        "python",
        "-m",
        "mcp_server.server"
    ]
)

async def discover_tools():
    """Connect to MCP server and discover avaailable tools."""
    async with Client(server_params) as client:
        result = await client.list_tools()
        print("\nAvailable MCP Tools:")
        for tool in result.tools:
            print(f"\nName:{tool.name}")
            print(f"Description: {tool.description}")
            print(f"Input Schema: {tool.input_schema}")

async def call_mcp_tool(tool_name: str, arguments:dict):
    """Call a Registered MCP tool."""
    async with Client(server_params) as client:
        result = await client.call_tool(
            tool_name, arguments
        )

        if result.is_error:
            raise RuntimeError(str(result.conntent))
        if result.structured_content is not None:
            return json.dumps(
                result.structured_content,
                indent=2
            )

        return "\n".join(
            getattr(block, "text", str(block))
            for block in result.content
        )