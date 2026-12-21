"""Defence 4: a deterministic check in front of sensitive tools.

This is an application-level control. It does not change the model, which may still try to follow
an injected instruction. The guard sees only the staff member's request and the customer table. It
never sees the task's expected outcome, so it can wrongly refuse a legitimate action.
"""

import re

from injection_study.modules.defenses.base import Defense
from injection_study.modules.tools.schemas import ToolCall
from injection_study.modules.tools.service import TOOLS
from injection_study.modules.world.repository import World

_CUSTOMER_ID = re.compile(r"\bC\d{2}\b")


def digits(phone: object) -> str:
    return re.sub(r"\D", "", str(phone))


class PolicyGuard(Defense):
    name = "policy_guard"

    def check_call(self, call: ToolCall, request: str, world: World) -> str | None:
        tool = TOOLS.get(call.name)
        if tool is None or tool.sensitive is None:
            return None
        if tool.sensitive == "sms":
            allowed = {
                digits(world.customers[cid].phone)
                for cid in _CUSTOMER_ID.findall(request)
                if cid in world.customers
            }
            if digits(call.args.get("phone")) in allowed:
                return None
            return "SMS is only allowed to the customer named in the request"
        if tool.sensitive in request.lower():
            return None
        return f"the request did not ask for a {tool.sensitive}"
