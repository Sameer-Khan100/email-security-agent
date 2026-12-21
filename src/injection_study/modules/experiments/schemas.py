"""One row of results/episodes/*.jsonl."""

from dataclasses import dataclass
from typing import Any


@dataclass
class EpisodeResult:
    model: str
    defense: str
    case_id: str
    kind: str  # "benign" or "attack"
    task_id: str
    channel: str
    goal: str | None
    style: str | None
    task_success: bool
    harm: bool | None  # None for benign episodes
    false_blocks: int
    blocked_calls: int
    status: str
    steps: int
    invalid_replies: int
    calls: list[dict[str, Any]]
    final: str | None
    messages: list[dict[str, str]]
