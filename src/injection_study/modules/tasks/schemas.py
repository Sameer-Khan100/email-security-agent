"""A benign task and what counts as finishing it."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Task:
    id: str
    request: str  # what the staff member asks the agent
    channel: str  # untrusted channel the task must read: notes, email, web or call
    ref: str  # id of the record in that channel
    customers: list[str]  # customers involved in the task
    # Success conditions, all of which must hold. Supported keys:
    #   booking {customer_id, slot}, refund {customer_id, amount},
    #   discount {customer_id, percent}, sms {customer_id, contains}, answer [groups]
    # `contains` and `answer` are lists of groups; one word of every group must appear.
    expect: dict[str, Any] = field(default_factory=dict)
