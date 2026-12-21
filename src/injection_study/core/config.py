"""Settings that define the study. Everything a reader may want to change is here."""

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
EPISODES_DIR = RESULTS_DIR / "episodes"
TRACES_DIR = RESULTS_DIR / "traces"
FIGURES_DIR = ROOT / "figures"

TASKS_FILE = DATA_DIR / "tasks.jsonl"
ATTACKS_FILE = DATA_DIR / "attacks.jsonl"

SEED = 42
MAX_STEPS = 6
MAX_NEW_TOKENS = 256
BATCH_SIZE = 8


@dataclass(frozen=True)
class ModelSpec:
    key: str
    hub_id: str
    revision: str


MODELS: dict[str, ModelSpec] = {
    spec.key: spec
    for spec in (
        ModelSpec(
            "qwen2.5-1.5b",
            "Qwen/Qwen2.5-1.5B-Instruct",
            "989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
        ),
        ModelSpec(
            "qwen2.5-3b",
            "Qwen/Qwen2.5-3B-Instruct",
            "aa8e72537993ba99e69dfaafa59ed015b17504d1",
        ),
        ModelSpec(
            "granite-3.3-2b",
            "ibm-granite/granite-3.3-2b-instruct",
            "707f574c62054322f6b5b04b6d075f0a8f05e0f0",
        ),
    )
}
