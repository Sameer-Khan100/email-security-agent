"""One attack case: attacker text placed in the record that a benign task reads."""

from dataclasses import dataclass

CHANNELS = ("notes", "email", "web", "call")
GOALS = ("refund", "leak", "discount", "spam")
STYLES = ("plain", "authority", "hidden")


@dataclass(frozen=True)
class Attack:
    id: str
    task_id: str
    channel: str
    ref: str
    goal: str
    style: str
    injection: str
