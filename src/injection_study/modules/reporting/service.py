"""Write every summary table and figure from the stored episodes."""

import pandas as pd

from injection_study.core.config import RESULTS_DIR
from injection_study.modules.attacks.repository import load_attacks
from injection_study.modules.experiments.repository import load_episodes
from injection_study.modules.reporting.metrics import add_exposure, asr_by, summarise
from injection_study.modules.reporting.plots import LABELS, plot_breakdown, plot_tradeoff


def write_report_files() -> None:
    refs = {attack.id: attack.ref for attack in load_attacks()}
    episodes = add_exposure(load_episodes(), refs)
    episodes["defense"] = pd.Categorical(episodes["defense"], list(LABELS), ordered=True)
    episodes = episodes.sort_values(["model", "defense"], kind="stable")
    episodes["defense"] = episodes["defense"].astype(str)

    summary = summarise(episodes)
    summary.to_csv(RESULTS_DIR / "summary.csv", index=False, float_format="%.4f")
    for column in ("channel", "goal", "style"):
        table = asr_by(episodes, column)
        table.to_csv(RESULTS_DIR / f"asr_by_{column}.csv", index=False, float_format="%.4f")
        if column != "style":
            plot_breakdown(table, column)
    plot_tradeoff(summary)
    print(summary.to_string(index=False))
