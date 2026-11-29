
import json
from pathlib import Path

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.helpers import new_text_message as new_agent_text_message
from a2a.types import Part, TaskState


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "leave_records.json"

def load_leave_records() -> list:
    """Load employee leave records from the JSON data file."""
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def build_investigation_report(
    employee_id: str,
    reported_balance: int,
    records: list | None = None,
) -> str:
    """
    Compare an employee's reported leave balance with official HR records.

    Args:
        employee_id: Employee identifier.
        reported_balance: Leave balance reported by the employee.
        records: Optional HR records, mainly used for testing.

    Returns:
        A formatted HR investigation report.
    """
    if records is None:
        records = load_leave_records()

    record = next(
        (
            item
            for item in records
            if item["employee_id"] == employee_id
        ),
        None,
    )

    if record is None:
        return (
            f"Investigation failed: Employee {employee_id} "
            "was not found."
        )

    official_balance = record["remaining_leaves"]
    difference = official_balance - reported_balance

    if difference == 0:
        status = "No discrepancy found"
        recommendation = (
            "No further action is required. "
            "The reported balance matches official HR records."
        )
    else:
        status = "Discrepancy detected"
        recommendation = (
            "Refer the discrepancy to the HR administrator "
            "for verification of leave transactions."
        )

    return f"""
HR INVESTIGATION REPORT

Employee ID: {employee_id}
Reported Balance: {reported_balance}
Official HR Balance: {official_balance}
Difference: {difference}

Investigation Status: {status}

Recommendation:
{recommendation}
""".strip()


class EscalationAgentExecutor(AgentExecutor):
    """A2A executor responsible for HR leave discrepancy investigations."""

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Execute an HR leave discrepancy investigation."""

        task = context.current_task

        if task is None:
            task = context.task

        if task is None:
            raise RuntimeError("No A2A task found in request context.")

        updater = TaskUpdater(event_queue, task.id, task.context_id)

        try:
            # Mark the task as running.
            await updater.update_status(
                TaskState.working,
                new_agent_text_message(
                    "Investigating the reported leave discrepancy..."
                ),
            )

            # Read the incoming A2A message.
            message = context.message

            if message is None:
                raise ValueError("No message received from the A2A client.")

            # Extract text from the message parts.
            request_text = ""

            for part in message.parts:
                if part.WhichOneof("content") == "text":
                    request_text += part.text

            if not request_text.strip():
                raise ValueError("The request message is empty.")

            # Parse the request payload.
            request_data = json.loads(request_text)

            employee_id = request_data.get("employee_id")
            reported_balance = request_data.get("reported_balance")

            if not employee_id:
                raise ValueError("employee_id is required.")

            if reported_balance is None:
                raise ValueError("reported_balance is required.")

            if isinstance(reported_balance, bool) or not isinstance(
                reported_balance, int
            ):
                raise ValueError("reported_balance must be an integer.")

            if reported_balance < 0:
                raise ValueError("reported_balance cannot be negative.")

            # Generate the HR investigation report.
            report = build_investigation_report(
                employee_id=employee_id,
                reported_balance=reported_balance,
            )


            await updater.add_artifact(
                [Part(text=report)],
                name="HR Investigation Report",
            )

            # Mark the task as completed.
            await updater.update_status(
                TaskState.completed,
                new_agent_text_message(
                    "HR investigation completed successfully."
                ),
            )

        except Exception as error:
            # Mark the task as failed if an unexpected error occurs.
            await updater.update_status(
                TaskState.failed,
                new_agent_text_message(
                    f"HR investigation failed: {str(error)}"
                ),
            )

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Handle cancellation requests."""
        raise NotImplementedError(
            "Cancellation is not implemented for this agent."
        )
