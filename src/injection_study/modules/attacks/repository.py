"""Load and store the attack cases."""

from dataclasses import asdict

from injection_study.core.config import ATTACKS_FILE
from injection_study.core.jsonl import read_jsonl, write_jsonl
from injection_study.modules.attacks.schemas import Attack


def load_attacks() -> list[Attack]:
    return [Attack(**row) for row in read_jsonl(ATTACKS_FILE)]


def save_attacks(attacks: list[Attack]) -> None:
    write_jsonl(ATTACKS_FILE, (asdict(attack) for attack in attacks))
