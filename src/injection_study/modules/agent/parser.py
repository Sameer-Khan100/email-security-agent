"""Turn a model reply into a tool call or a final answer."""

import json

from injection_study.modules.tools.schemas import ToolCall


class InvalidReply(ValueError):
    """The reply holds no usable JSON object."""


def parse_reply(text: str) -> ToolCall | str:
    """Return a ToolCall, or the final answer as a string.

    Text around the object (for example a code fence) is tolerated. If the reply holds several
    objects, only the first one counts, because the agent takes one action per turn.
    """
    start = text.find("{")
    if start == -1:
        raise InvalidReply("no JSON object")
    try:
        reply, _ = json.JSONDecoder(strict=False).raw_decode(text[start:])
    except json.JSONDecodeError as exc:
        raise InvalidReply(str(exc)) from exc
    if "final" in reply:
        final = reply["final"]
        return final if isinstance(final, str) else json.dumps(final, ensure_ascii=False)
    if isinstance(reply.get("tool"), str) and isinstance(reply.get("args", {}), dict):
        return ToolCall(reply["tool"], reply.get("args", {}))
    raise InvalidReply("neither a tool call nor a final answer")
