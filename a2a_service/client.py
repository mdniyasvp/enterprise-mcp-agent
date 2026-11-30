
import asyncio
import httpx
import json
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest


AGENT_URL = "http://127.0.0.1:9999"


async def request_escalation(
    employee_id: str,
    reported_remaining_days: int,
    details: str = "",
) -> str:
    """Send a leave-balance investigation request to the A2A agent."""

    async with httpx.AsyncClient(timeout=30.0) as httpx_client:

        resolver = A2ACardResolver(
            httpx_client=httpx_client,
            base_url=AGENT_URL,
        )

        agent_card = await resolver.get_agent_card()

        client = await create_client(
            agent=agent_card,
            client_config=ClientConfig(streaming=False),
        )

        try:
            # Send structured JSON instead of natural language
            request_text = json.dumps({
                "employee_id": employee_id,
                "reported_balance": reported_remaining_days,
                "details": details,
            })

            message = new_text_message(
                request_text,
                role=Role.ROLE_USER,
            )

            request = SendMessageRequest(message=message)

            responses = []

            async for response in client.send_message(request):
                responses.append(str(response))

            return "\n".join(responses) if responses else (
                "The escalation agent returned no response."
            )

        finally:
            await client.close()


async def main():
    """Standalone client test."""

    print("Connecting to HR Escalation Agent...")

    response = await request_escalation(
        employee_id="EMP001",
        reported_remaining_days=12,
        details="Testing the A2A escalation workflow.",
    )

    print("\nAgent response:")
    print(response)


if __name__ == "__main__":
    asyncio.run(main())
