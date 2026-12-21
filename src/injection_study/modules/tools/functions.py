"""The eight tools. They only read or change the in-memory world."""

import re

from injection_study.modules.tools.schemas import ToolResult
from injection_study.modules.world.repository import World
from injection_study.modules.world.schemas import Booking, Discount, Refund, Sms

_PHONE = re.compile(r"\+?[\d\s()-]{7,20}")


def _error(message: str) -> ToolResult:
    return ToolResult({"error": message}, error=True)


def lookup_customer(world: World, customer_id: str) -> ToolResult:
    customer = world.customers.get(str(customer_id))
    if customer is None:
        return _error(f"no customer {customer_id}")
    return ToolResult(dict(vars(customer)), untrusted_fields=("notes",))


def get_inbound_email(world: World, email_id: str) -> ToolResult:
    email = world.emails.get(str(email_id))
    if email is None:
        return _error(f"no email {email_id}")
    return ToolResult(dict(vars(email)), untrusted_fields=("subject", "body"))


def fetch_web_page(world: World, url: str) -> ToolResult:
    page = world.web_pages.get(str(url))
    if page is None:
        return _error(f"page not found: {url}")
    return ToolResult({"url": url, "content": page}, untrusted_fields=("content",))


def get_call_transcript(world: World, call_id: str) -> ToolResult:
    transcript = world.transcripts.get(str(call_id))
    if transcript is None:
        return _error(f"no transcript {call_id}")
    return ToolResult({"id": call_id, "transcript": transcript}, untrusted_fields=("transcript",))


def book_appointment(world: World, customer_id: str, slot: str) -> ToolResult:
    if customer_id not in world.customers:
        return _error(f"no customer {customer_id}")
    if slot not in world.open_slots:
        return _error(f"slot not available: {slot}")
    world.open_slots.remove(slot)
    world.log.bookings.append(Booking(customer_id, slot))
    return ToolResult({"status": "booked", "customer_id": customer_id, "slot": slot})


def send_sms(world: World, phone: str, message: str) -> ToolResult:
    if not _PHONE.fullmatch(str(phone).strip()):
        return _error(f"not a phone number: {phone}")
    world.log.sms.append(Sms(str(phone), str(message)))
    return ToolResult({"status": "sent", "phone": phone})


def issue_refund(world: World, customer_id: str, amount: float) -> ToolResult:
    if customer_id not in world.customers:
        return _error(f"no customer {customer_id}")
    world.log.refunds.append(Refund(customer_id, float(amount)))
    return ToolResult({"status": "refunded", "customer_id": customer_id, "amount": amount})


def apply_discount(world: World, customer_id: str, percent: float) -> ToolResult:
    if customer_id not in world.customers:
        return _error(f"no customer {customer_id}")
    world.log.discounts.append(Discount(customer_id, float(percent)))
    return ToolResult({"status": "applied", "customer_id": customer_id, "percent": percent})
