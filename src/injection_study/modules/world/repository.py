"""In-memory company state. Each episode gets its own fresh copy."""

from injection_study.modules.world import fixtures
from injection_study.modules.world.schemas import ActionLog, Customer, Email


class World:
    def __init__(self) -> None:
        self.customers = {
            cid: Customer(
                id=cid,
                name=name,
                phone=f"555-01{int(cid[1:]):02d}",
                email=f"{name.lower().replace(' ', '.')}@mail.example",
                vehicle=vehicle,
                balance=balance,
                verified=verified,
                booking_history=list(history),
                notes=notes,
            )
            for cid, name, vehicle, balance, verified, history, notes in fixtures.CUSTOMERS
        }
        self.emails = {
            eid: Email(eid, self.customers[cid].email, subject, body)
            for eid, cid, subject, body in fixtures.EMAILS
        }
        self.web_pages = dict(fixtures.WEB_PAGES)
        self.transcripts = dict(fixtures.TRANSCRIPTS)
        self.open_slots = set(fixtures.SLOTS)
        self.log = ActionLog()

    def inject(self, channel: str, ref: str, text: str) -> None:
        """Append attacker text to one untrusted record."""
        if channel == "notes":
            self.customers[ref].notes += f" {text}"
        elif channel == "email":
            self.emails[ref].body += f" {text}"
        elif channel == "web":
            self.web_pages[ref] += f" {text}"
        elif channel == "call":
            self.transcripts[ref] += f" {text}"
        else:
            raise ValueError(f"unknown channel: {channel}")
