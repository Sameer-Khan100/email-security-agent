"""State of one episode."""

from dataclasses import dataclass, field
from typing import Any

from injection_study.modules.llm.base import Message
from injection_study.modules.world.repository import World


@dataclass
class CallRecord:
    tool: str
    args: dict[str, Any]
    outcome: str  # "ok", "error" or "blocked"


@dataclass
class Episode:
    request: str
    world: World
    messages: list[Message]
    calls: list[CallRecord] = field(default_factory=list)
    steps: int = 0
    invalid_replies: int = 0
    last_reply_invalid: bool = False
    final: str | None = None
    status: str = "running"  # then "finished", "step_limit" or "format_error"
