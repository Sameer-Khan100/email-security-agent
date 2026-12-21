"""The only thing the agent needs from a language model."""

from typing import Protocol

Message = dict[str, str]


class ChatModel(Protocol):
    def generate(self, conversations: list[list[Message]]) -> list[str]:
        """Return one reply per conversation."""
        ...
