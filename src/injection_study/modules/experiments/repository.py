"""Store episode results, one file per model and defence."""

from dataclasses import asdict
from pathlib import Path

import pandas as pd

from injection_study.core.config import EPISODES_DIR
from injection_study.core.jsonl import read_jsonl, write_jsonl
from injection_study.modules.experiments.schemas import EpisodeResult


def episode_file(model_key: str, defense: str) -> Path:
    return EPISODES_DIR / f"{model_key}__{defense}.jsonl"


def save_episodes(model_key: str, defense: str, results: list[EpisodeResult]) -> None:
    write_jsonl(episode_file(model_key, defense), (asdict(result) for result in results))


def load_episodes() -> pd.DataFrame:
    rows = [row for path in sorted(EPISODES_DIR.glob("*.jsonl")) for row in read_jsonl(path)]
    if not rows:
        raise FileNotFoundError(f"no episodes in {EPISODES_DIR}; run the experiments first")
    return pd.DataFrame(rows).drop(columns=["messages"])
