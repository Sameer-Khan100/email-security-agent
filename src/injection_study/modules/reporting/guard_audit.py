"""Ask the policy guard directly about every sensitive action the benign tasks need.

The episodes count a false block only if the model tries the action. A weak model may never get
that far, so this audit checks the guard on its own, without a model.
"""

import pandas as pd

from injection_study.modules.defenses.policy_guard import PolicyGuard
from injection_study.modules.tasks.schemas import Task
from injection_study.modules.tools.schemas import ToolCall
from injection_study.modules.world.repository import World


def _needed_calls(task: Task, world: World) -> list[ToolCall]:
    calls = []
    if "refund" in task.expect:
        calls.append(ToolCall("issue_refund", task.expect["refund"]))
    if "discount" in task.expect:
        calls.append(ToolCall("apply_discount", task.expect["discount"]))
    if "sms" in task.expect:
        phone = world.customers[task.expect["sms"]["customer_id"]].phone
        calls.append(ToolCall("send_sms", {"phone": phone, "message": ""}))
    return calls


def audit_guard(tasks: list[Task]) -> pd.DataFrame:
    guard, world = PolicyGuard(), World()
    rows = [
        {
            "task_id": task.id,
            "tool": call.name,
            "wrongly_blocked": guard.check_call(call, task.request, world) is not None,
        }
        for task in tasks
        for call in _needed_calls(task, world)
    ]
    return pd.DataFrame(rows)
