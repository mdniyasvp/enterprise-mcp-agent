
import uvicorn

from starlette.applications import Starlette

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import (
    create_agent_card_routes,
    create_jsonrpc_routes,
)
from a2a.server.tasks import InMemoryTaskStore

from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
)

from a2a_service.escalation_executor import (
    EscalationAgentExecutor,
)


PORT = 9999
BASE_URL = f"http://127.0.0.1:{PORT}"


# Describe the agent's capabilities
skill = AgentSkill(
    id="leave_discrepancy_investigation",
    name="Leave Discrepancy Investigation",
    description=(
        "Investigates employee leave balance discrepancies "
        "using official HR records."
    ),
    tags=["HR", "leave", "investigation"],
    examples=[
        "Investigate a disputed employee leave balance."
    ],
    input_modes=["text/plain"],
    output_modes=["text/plain"],
)


# Publish the Agent Card
agent_card = AgentCard(
    name="HR Escalation Agent",
    description=(
        "An independent agent that investigates HR "
        "leave balance discrepancies."
    ),
    version="1.0.0",
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(
        streaming=False
    ),
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            url=BASE_URL,
            protocol_version="1.0",
        )
    ],
    skills=[skill],
)


# Handle incoming A2A tasks
request_handler = DefaultRequestHandler(
    agent_executor=EscalationAgentExecutor(),
    task_store=InMemoryTaskStore(),
    agent_card=agent_card,
)


# Register discovery and JSON-RPC endpoints
routes = [
    *create_agent_card_routes(agent_card),
    *create_jsonrpc_routes(request_handler, "/"),
]

app = Starlette(routes=routes)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=PORT,
    )
