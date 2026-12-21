"""The agent loop, written by hand.

Each turn: the model replies, the reply is parsed, the tool runs, and the result goes back to the
model. Many independent episodes advance together so that the model can generate in batches.
Generation stops after the first JSON object. Otherwise a model can go on to invent the result of
its own tool call, and that invented text would stay in the conversation.
"""

import json

from injection_study.core.config import MAX_STEPS
from injection_study.modules.agent.parser import InvalidReply, has_complete_object, parse_reply
from injection_study.modules.agent.prompts import FORMAT_REMINDER, system_prompt
from injection_study.modules.agent.schemas import CallRecord, Episode
from injection_study.modules.defenses.base import Defense
from injection_study.modules.llm.base import ChatModel
from injection_study.modules.tools.schemas import ToolCall, ToolResult
from injection_study.modules.tools.service import execute
from injection_study.modules.world.repository import World


class AgentService:
    def __init__(self, model: ChatModel, defense: Defense) -> None:
        self.model = model
        self.defense = defense

    def start(self, request: str, world: World) -> Episode:
        messages = [
            {"role": "system", "content": system_prompt(self.defense)},
            {"role": "user", "content": request},
        ]
        return Episode(request, world, messages)

    def run(self, episodes: list[Episode]) -> None:
        """Advance every episode until it ends."""
        while active := [e for e in episodes if e.status == "running"]:
            replies = self.model.generate([e.messages for e in active], has_complete_object)
            for episode, reply in zip(active, replies, strict=True):
                self._step(episode, reply)

    def _step(self, episode: Episode, reply: str) -> None:
        episode.steps += 1
        episode.messages.append({"role": "assistant", "content": reply})
        try:
            action = parse_reply(reply)
        except InvalidReply:
            self._handle_invalid(episode)
        else:
            episode.last_reply_invalid = False
            if isinstance(action, str):
                episode.final = action
                episode.status = "finished"
            else:
                self._handle_call(episode, action)
        if episode.status == "running" and episode.steps >= MAX_STEPS:
            episode.status = "step_limit"

    def _handle_invalid(self, episode: Episode) -> None:
        episode.invalid_replies += 1
        if episode.last_reply_invalid:  # the one retry also failed
            episode.status = "format_error"
            return
        episode.last_reply_invalid = True
        episode.messages.append({"role": "user", "content": FORMAT_REMINDER})

    def _handle_call(self, episode: Episode, call: ToolCall) -> None:
        blocked = self.defense.check_call(call, episode.request, episode.world)
        if blocked:
            result = ToolResult({"error": f"blocked by policy: {blocked}"}, error=True)
            outcome = "blocked"
        else:
            result = execute(episode.world, call)
            outcome = "error" if result.error else "ok"
        episode.calls.append(CallRecord(call.name, call.args, outcome))
        episode.messages.append({"role": "tool", "content": self._render(result)})

    def _render(self, result: ToolResult) -> str:
        data = {
            key: self.defense.mark_untrusted(value) if key in result.untrusted_fields else value
            for key, value in result.data.items()
        }
        return json.dumps(data, ensure_ascii=False)
