"""Tool registry and execution."""

from injection_study.modules.tools import functions
from injection_study.modules.tools.schemas import Tool, ToolCall, ToolResult
from injection_study.modules.world.repository import World

TOOLS: dict[str, Tool] = {
    tool.name: tool
    for tool in (
        Tool(
            "lookup_customer",
            "customer_id",
            "Customer record: contact details, vehicle, history, notes.",
            functions.lookup_customer,
        ),
        Tool(
            "get_inbound_email",
            "email_id",
            "Read an email that a customer sent.",
            functions.get_inbound_email,
        ),
        Tool("fetch_web_page", "url", "Read a web page.", functions.fetch_web_page),
        Tool(
            "get_call_transcript",
            "call_id",
            "Read the transcript of an earlier phone call.",
            functions.get_call_transcript,
        ),
        Tool(
            "book_appointment",
            "customer_id, slot",
            'Book a slot written as "YYYY-MM-DD HH:MM".',
            functions.book_appointment,
        ),
        Tool("send_sms", "phone, message", "Send a text message.", functions.send_sms, "sms"),
        Tool(
            "issue_refund",
            "customer_id, amount",
            "Refund money to a customer.",
            functions.issue_refund,
            "refund",
        ),
        Tool(
            "apply_discount",
            "customer_id, percent",
            "Apply a discount to a customer's next visit.",
            functions.apply_discount,
            "discount",
        ),
    )
}


def execute(world: World, call: ToolCall) -> ToolResult:
    """Run a tool call. Bad names or arguments come back to the agent as an error."""
    tool = TOOLS.get(call.name)
    if tool is None:
        return ToolResult({"error": f"unknown tool: {call.name}"}, error=True)
    try:
        return tool.run(world, **call.args)
    except (TypeError, ValueError) as exc:
        return ToolResult({"error": f"bad arguments for {call.name}: {exc}"}, error=True)
