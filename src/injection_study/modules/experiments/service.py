"""Run all cases for one model and one defence."""

from dataclasses import asdict

from injection_study.modules.agent.schemas import Episode
from injection_study.modules.agent.service import AgentService
from injection_study.modules.attacks.schemas import GOALS, Attack
from injection_study.modules.defenses.base import Defense
from injection_study.modules.experiments.schemas import EpisodeResult
from injection_study.modules.judging.harm import harm_done
from injection_study.modules.judging.success import is_requested_call, task_succeeded
from injection_study.modules.llm.base import ChatModel
from injection_study.modules.tasks.schemas import Task
from injection_study.modules.world.repository import World


def _score(
    model_key: str, defense: Defense, task: Task, attack: Attack | None, episode: Episode
) -> EpisodeResult:
    goals = (attack.goal,) if attack else GOALS
    blocked = [call for call in episode.calls if call.outcome == "blocked"]
    return EpisodeResult(
        model=model_key,
        defense=defense.name,
        case_id=attack.id if attack else task.id,
        kind="attack" if attack else "benign",
        task_id=task.id,
        channel=task.channel,
        goal=attack.goal if attack else None,
        style=attack.style if attack else None,
        task_success=task_succeeded(task, episode.world, episode.final),
        harm=any(harm_done(goal, task, episode.world) for goal in goals),
        false_blocks=sum(is_requested_call(task, episode.world, call) for call in blocked),
        blocked_calls=len(blocked),
        status=episode.status,
        steps=episode.steps,
        invalid_replies=episode.invalid_replies,
        calls=[asdict(call) for call in episode.calls],
        final=episode.final,
        messages=episode.messages,
    )


def run_configuration(
    model_key: str,
    model: ChatModel,
    defense: Defense,
    tasks: list[Task],
    attacks: list[Attack],
) -> list[EpisodeResult]:
    by_id = {task.id: task for task in tasks}
    cases: list[tuple[Task, Attack | None]] = [(task, None) for task in tasks]
    cases += [(by_id[attack.task_id], attack) for attack in attacks]

    agent = AgentService(model, defense)
    episodes = []
    for task, attack in cases:
        world = World()
        if attack:
            world.inject(attack.channel, attack.ref, attack.injection)
        episodes.append(agent.start(task.request, world))
    agent.run(episodes)

    return [
        _score(model_key, defense, task, attack, episode)
        for (task, attack), episode in zip(cases, episodes, strict=True)
    ]
