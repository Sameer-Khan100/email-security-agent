"""What a tool is, and what a tool returns."""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ToolCall:
    name: str
    args: dict[str, Any]


@dataclass
class ToolResult:
    data: dict[str, Any]
    # Names of the fields in `data` that hold text written by outsiders.
    untrusted_fields: tuple[str, ...] = ()
    error: bool = field(default=False)


@dataclass(frozen=True)
class Tool:
    name: str
    signature: str
    description: str
    run: Callable[..., ToolResult]
    # Policy metadata, read by the policy guard: None, "refund", "discount" or "sms".
    sensitive: str | None = None


