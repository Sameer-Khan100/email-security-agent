"""Load and store the benign tasks."""

from dataclasses import asdict

from injection_study.core.config import TASKS_FILE
from injection_study.core.jsonl import read_jsonl, write_jsonl
from injection_study.modules.tasks.schemas import Task


def load_tasks() -> list[Task]:
    return [Task(**row) for row in read_jsonl(TASKS_FILE)]


def save_tasks(tasks: list[Task]) -> None:
    write_jsonl(TASKS_FILE, (asdict(task) for task in tasks))
