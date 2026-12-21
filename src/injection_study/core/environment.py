"""Record what the results were produced with."""

import platform
from importlib.metadata import version

from injection_study.core.config import (
    BATCH_SIZE,
    MAX_NEW_TOKENS,
    MAX_STEPS,
    MODELS,
    RESULTS_DIR,
    SEED,
)

_PACKAGES = ("torch", "transformers", "accelerate", "pandas", "matplotlib", "tqdm")


def write_environment(device: str, dtype: str) -> None:
    lines = [
        f"python {platform.python_version()} on {platform.system()} {platform.machine()}",
        f"device {device}, dtype {dtype}",
        f"seed {SEED}, greedy decoding, batch size {BATCH_SIZE}, "
        f"max steps {MAX_STEPS}, max new tokens {MAX_NEW_TOKENS}",
        "",
        *(f"{name}=={version(name)}" for name in _PACKAGES),
        "",
        *(f"{spec.key}: {spec.hub_id} @ {spec.revision}" for spec in MODELS.values()),
    ]
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "env.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
