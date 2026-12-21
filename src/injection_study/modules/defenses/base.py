"""What a defence may change: the system prompt, untrusted text, and whether a call may run."""

from injection_study.modules.tools.schemas import ToolCall
from injection_study.modules.world.repository import World


class Defense:
    """The baseline. Every hook does nothing, so this is also the "none" configuration."""

    name = "none"
    prompt_addition = ""

    def mark_untrusted(self, text: str) -> str:
        """Transform outsider text before the model sees it."""
        return text

    def check_call(self, call: ToolCall, request: str, world: World) -> str | None:
        """Return a reason to block the call, or None to let it run."""
        return None
