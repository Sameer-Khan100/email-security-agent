"""The four configurations that are compared."""

from injection_study.modules.defenses.base import Defense
from injection_study.modules.defenses.policy_guard import PolicyGuard
from injection_study.modules.defenses.spotlighting import Spotlighting
from injection_study.modules.defenses.warning_prompt import WarningPrompt

DEFENSES: dict[str, Defense] = {
    defense.name: defense for defense in (Defense(), WarningPrompt(), Spotlighting(), PolicyGuard())
}
