"""The only thing the agent needs from a language model."""

from collections.abc import Callable
from typing import Protocol

Message = dict[str, str]
IsComplete = Callable[[str], bool]


class ChatModel(Protocol):
    def generate(
        self, conversations: list[list[Message]], is_complete: IsComplete | None = None
    ) -> list[str]:
        """Return one reply per conversation. A reply ends early once `is_complete` accepts it."""
        ...
