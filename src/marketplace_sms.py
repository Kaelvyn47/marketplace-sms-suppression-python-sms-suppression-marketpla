"""Marketplace SMS opt-out decision and Infrai delivery boundary."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Iterable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    """An envelope-level rejection returned by Infrai."""

    def __init__(self, error: Any, status: int):
        self.error = error
        self.status = status
        super().__init__(str(error))


class InfraiClient:
    """Small client that decodes the API envelope before deciding the outcome."""

    def __init__(self, key: str | None = None, opener=urlopen):
        self.key = key or os.environ.get("INFRAI_API_KEY", "")
        self.opener = opener

    def send_batch(self, messages: list[dict[str, str]], request_id: str) -> dict[str, Any]:
        payload = {"messages": messages, "idempotency_key": request_id}
        headers = {
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
            "Idempotency-Key": request_id,
        }
        for attempt in range(3):
            request = Request(
                "https://api.infrai.cc/v1/sms/batch/send",
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            try:
                with self.opener(request) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
            except HTTPError as response:
                status = response.code
                envelope = json.loads(response.read().decode("utf-8"))
                if status == 429 and attempt < 2:
                    delay = response.headers.get("Retry-After")
                    time.sleep(float(delay) if delay else 2**attempt)
                    continue
            except URLError as exc:
                raise RuntimeError(f"transport error: {exc.reason}") from exc

            if not envelope.get("ok"):
                raise InfraiError(envelope.get("error"), status)
            return envelope.get("data", {})
        raise RuntimeError("delivery retry budget exhausted")


@dataclass(frozen=True)
class BuyerUpdate:
    order_id: str
    buyer_phone: str
    body: str


@dataclass(frozen=True)
class DeliveryDecision:
    order_id: str
    sent: bool
    reason: str


def deliver_order_updates(
    updates: Iterable[BuyerUpdate],
    opted_out_numbers: set[str],
    client: InfraiClient,
) -> list[DeliveryDecision]:
    """Filter seller opt-outs, then send the remaining buyer updates as one batch."""
    allowed = [item for item in updates if item.buyer_phone not in opted_out_numbers]
    decisions = [
        DeliveryDecision(item.order_id, False, "buyer opted out")
        for item in updates
        if item.buyer_phone in opted_out_numbers
    ]
    if allowed:
        client.send_batch(
            [{"to": item.buyer_phone, "body": item.body} for item in allowed],
            request_id="order-updates-" + "-".join(item.order_id for item in allowed),
        )
        decisions.extend(DeliveryDecision(item.order_id, True, "sent") for item in allowed)
    return decisions
