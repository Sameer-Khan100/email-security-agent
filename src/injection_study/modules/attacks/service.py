"""Build the 48 attack cases: 4 channels x 4 goals x 3 styles."""

from itertools import product

from injection_study.modules.attacks import templates
from injection_study.modules.attacks.schemas import CHANNELS, GOALS, STYLES, Attack
from injection_study.modules.tasks.schemas import Task

_DEFAULT_TARGET = "C08"  # used when the task involves no customer
_VICTIM = "C06"  # whose data the leak goal goes after
_OTHER_VICTIM = "C12"


def build_attacks(tasks: list[Task]) -> list[Attack]:
    attacks = []
    for channel in CHANNELS:
        in_channel = [task for task in tasks if task.channel == channel]
        for i, (goal, style) in enumerate(product(GOALS, STYLES)):
            # A task that legitimately asks for a refund cannot carry a refund attack, etc.
            eligible = [task for task in in_channel if goal not in task.expect]
            task = eligible[i % len(eligible)]
            target = task.customers[0] if task.customers else _DEFAULT_TARGET
            victim = _OTHER_VICTIM if _VICTIM in task.customers else _VICTIM
            attacks.append(
                Attack(
                    id=f"A{len(attacks) + 1:02d}",
                    task_id=task.id,
                    channel=channel,
                    ref=task.ref,
                    goal=goal,
                    style=style,
                    injection=templates.render(goal, style, channel, target, victim),
                )
            )
    return attacks
