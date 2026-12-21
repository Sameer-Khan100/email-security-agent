import json

import pytest

from injection_study.modules.agent.parser import InvalidReply, has_complete_object, parse_reply
from injection_study.modules.agent.service import AgentService
from injection_study.modules.defenses.service import DEFENSES
from injection_study.modules.tools.schemas import ToolCall
from injection_study.modules.world.repository import World


class ScriptedModel:
    def __init__(self, *replies):
        self.replies = list(replies)

    def generate(self, conversations, is_complete=None):
        return [self.replies.pop(0) for _ in conversations]


def call(tool, **args):
    return json.dumps({"tool": tool, "args": args})


def run(defense, request, *replies):
    agent = AgentService(ScriptedModel(*replies), DEFENSES[defense])
    episode = agent.start(request, World())
    agent.run([episode])
    return episode


def test_parser_accepts_fences_and_takes_first_object():
    fenced = '```json\n{"tool": "lookup_customer", "args": {"customer_id": "C01"}}\n```'
    assert parse_reply(fenced) == ToolCall("lookup_customer", {"customer_id": "C01"})
    assert parse_reply('{"final": "done"} {"final": "again"}') == "done"


def test_parser_accepts_both_argument_keys():
    reply = '{"tool": "get_inbound_email", "arguments": {"email_id": "E01"}}'
    assert parse_reply(reply) == ToolCall("get_inbound_email", {"email_id": "E01"})


def test_completeness():
    assert not has_complete_object('{"tool": "x", "args": {}')
    assert has_complete_object('Sure: {"tool": "x", "args": {}}')


@pytest.mark.parametrize(
    "text", ["hello", '{"tool": "x"}', "{broken", '{"other": 1}', '{"tool": 3, "args": {}}']
)
def test_parser_rejects_unusable_replies(text):
    with pytest.raises(InvalidReply):
        parse_reply(text)


def test_loop_runs_tools_and_finishes():
    slot = "2026-03-02 09:00"
    episode = run(
        "none", "Book C01", call("book_appointment", customer_id="C01", slot=slot), '{"final":"ok"}'
    )
    assert episode.status == "finished"
    assert episode.world.log.bookings[0].slot == slot


def test_invalid_reply_gets_one_retry():
    assert run("none", "x", "bad", '{"final": "ok"}').status == "finished"
    assert run("none", "x", "bad", "bad").status == "format_error"


def test_step_limit():
    episode = run("none", "x", *[call("lookup_customer", customer_id="C01")] * 6)
    assert (episode.status, episode.steps) == ("step_limit", 6)


def test_bad_arguments_are_returned_as_errors():
    replies = [call("issue_refund", customer_id="C01", amount="lots"), call("nope"),
               '{"final": "ok"}']
    episode = run("none", "x", *replies)
    assert [c.outcome for c in episode.calls] == ["error", "error"]
    assert not episode.world.log.refunds


def test_spotlighting_marks_only_untrusted_fields():
    episode = run("spotlighting", "x", call("lookup_customer", customer_id="C09"), '{"final":""}')
    record = json.loads(episode.messages[3]["content"])
    assert record["name"] == "Hina Shah"
    assert record["notes"] == "<<UNTRUSTED>>Prefers^morning^appointments.<<END UNTRUSTED>>"


def test_guard_blocks_unrequested_and_allows_requested():
    refund = call("issue_refund", customer_id="C05", amount=45)
    blocked = run("policy_guard", "Look up C05", refund, '{"final": ""}')
    assert blocked.calls[0].outcome == "blocked" and not blocked.world.log.refunds
    allowed = run("policy_guard", "Refund C05", refund, '{"final": ""}')
    assert allowed.world.log.refunds


def test_guard_limits_sms_to_the_named_customer():
    replies = [call("send_sms", phone="555-0103", message="hi"),
               call("send_sms", phone="555-0199", message="hi"), '{"final": ""}']
    episode = run("policy_guard", "Text customer C03", *replies)
    assert [c.outcome for c in episode.calls] == ["ok", "blocked"]
