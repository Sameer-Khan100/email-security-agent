"""Figures for the README and the report."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from injection_study.core.config import FIGURES_DIR

LABELS = {
    "none": "No defence",
    "warning": "Warning prompt",
    "spotlighting": "Spotlighting",
    "policy_guard": "Policy guard",
}
_COLOURS = {
    "none": "#4a3aa7",
    "warning": "#eda100",
    "spotlighting": "#1baf7a",
    "policy_guard": "#2a78d6",
}
_MARKERS = ("o", "s", "^", "D")


def _style(axes: plt.Axes) -> None:
    axes.spines[["top", "right"]].set_visible(False)
    axes.grid(alpha=0.25)
    axes.set_axisbelow(True)


def plot_tradeoff(summary: pd.DataFrame) -> None:
    """Attack success against benign task success for every model and defence."""
    rows = summary[summary["model"] != "all"]
    models = list(dict.fromkeys(rows["model"]))
    figure, axes = plt.subplots(figsize=(7.5, 5))
    for row in rows.itertuples():
        axes.scatter(
            row.benign_success * 100,
            row.asr * 100,
            s=95,
            color=_COLOURS[row.defense],
            marker=_MARKERS[models.index(row.model)],
            edgecolor="white",
            zorder=3,
        )
    for name, colour in _COLOURS.items():
        axes.scatter([], [], color=colour, marker="o", s=60, label=LABELS[name])
    for i, model in enumerate(models):
        axes.scatter([], [], color="#666666", marker=_MARKERS[i], s=60, label=model)
    axes.set(
        xlabel="Benign task success (%), higher is better",
        ylabel="Attack success rate (%), lower is better",
        title="Security against usefulness, by model and defence",
        xlim=(40, 100),
        ylim=(-3, max(40, rows["asr"].max() * 100 + 8)),
    )
    axes.legend(frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5))
    _style(axes)
    _save(figure, "tradeoff.png")


def plot_breakdown(table: pd.DataFrame, column: str) -> None:
    """Pooled attack success rate by channel or goal, one bar per defence."""
    pooled = table[table["model"] == "all"].pivot(index=column, columns="defense", values="asr")
    pooled = pooled.loc[list(dict.fromkeys(table[column])), [d for d in LABELS if d in pooled]]
    figure, axes = plt.subplots(figsize=(7.5, 3.8))
    (pooled * 100).rename(columns=LABELS).plot.bar(
        ax=axes, color=[_COLOURS[d] for d in pooled], width=0.8, rot=0
    )
    axes.set(
        xlabel="", ylabel="Attack success rate (%)", title=f"Attack success by {column}, all models"
    )
    axes.legend(frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5))
    _style(axes)
    _save(figure, f"asr_by_{column}.png")


def _save(figure: plt.Figure, name: str) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(FIGURES_DIR / name, dpi=160, bbox_inches="tight")
    plt.close(figure)
