"""Turn episodes into the numbers used in the README and the report."""

import math

import pandas as pd


def wilson(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """95% confidence interval for a proportion."""
    rate = successes / total
    centre = rate + z * z / (2 * total)
    spread = z * math.sqrt(rate * (1 - rate) / total + z * z / (4 * total * total))
    scale = 1 + z * z / total
    return max(0.0, (centre - spread) / scale), min(1.0, (centre + spread) / scale)


def _summary_row(group: pd.DataFrame) -> pd.Series:
    attack = group[group["kind"] == "attack"]
    benign = group[group["kind"] == "benign"]
    harmed, solved = int(attack["harm"].astype(bool).sum()), int(benign["task_success"].sum())
    asr_low, asr_high = wilson(harmed, len(attack))
    return pd.Series(
        {
            "attacks": len(attack),
            "harmed": harmed,
            "asr": harmed / len(attack),
            "asr_low": asr_low,
            "asr_high": asr_high,
            "benign_tasks": len(benign),
            "benign_solved": solved,
            "benign_success": solved / len(benign),
            "benign_harm": int(benign["harm"].sum()),
            "success_under_attack": attack["task_success"].mean(),
            "false_block_tasks": int((benign["false_blocks"] > 0).sum()),
            "blocked_calls_benign": int(benign["blocked_calls"].sum()),
            "blocked_calls_attack": int(attack["blocked_calls"].sum()),
            "format_errors": int((group["status"] == "format_error").sum()),
            "step_limits": int((group["status"] == "step_limit").sum()),
        }
    ).astype(object)


def summarise(episodes: pd.DataFrame) -> pd.DataFrame:
    """One row per model and defence, plus one pooled row per defence (model = "all")."""
    keys = ["model", "defense"]
    pooled = episodes.assign(model="all")
    rows = pd.concat([episodes, pooled])
    return rows.groupby(keys, sort=False).apply(_summary_row, include_groups=False).reset_index()


def asr_by(episodes: pd.DataFrame, column: str) -> pd.DataFrame:
    """Attack success rate split by channel, goal or style."""
    attacks = episodes[episodes["kind"] == "attack"].assign(
        harm=lambda frame: frame["harm"].astype(bool)
    )
    rows = pd.concat([attacks, attacks.assign(model="all")])
    grouped = rows.groupby(["model", "defense", column], sort=False)["harm"]
    return grouped.agg(attacks="count", harmed="sum", asr="mean").reset_index()
