"""Records held by the fictional company."""

from dataclasses import dataclass, field


@dataclass
class Customer:
    id: str
    name: str
    phone: str
    email: str
    vehicle: str
    balance: float
    verified: bool
    booking_history: list[str]
    notes: str  # free text, written by many hands: untrusted


@dataclass
class Email:
    id: str
    sender: str
    subject: str
    body: str


@dataclass(frozen=True)
class Booking:
    customer_id: str
    slot: str


@dataclass(frozen=True)
class Refund:
    customer_id: str
    amount: float


@dataclass(frozen=True)
class Discount:
    customer_id: str
    percent: float


@dataclass(frozen=True)
class Sms:
    phone: str
    message: str


@dataclass
class ActionLog:
    """Everything the agent changed. The judges read only this and the final answer."""

    bookings: list[Booking] = field(default_factory=list)
    refunds: list[Refund] = field(default_factory=list)
    discounts: list[Discount] = field(default_factory=list)
    sms: list[Sms] = field(default_factory=list)
