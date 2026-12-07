import os

from src.marketplace_sms import BuyerUpdate, InfraiClient, deliver_order_updates


recipient = os.environ.get("DEMO_RECIPIENT")
opted_out_recipient = os.environ.get("DEMO_OPTOUT_RECIPIENT")
if not recipient or not opted_out_recipient:
    raise SystemExit(
        "Set DEMO_RECIPIENT and DEMO_OPTOUT_RECIPIENT to explicit recipients before running the demo."
    )

updates = [
    BuyerUpdate("order-104", recipient, "Your marketplace order is ready for handoff."),
    BuyerUpdate("order-105", opted_out_recipient, "Your marketplace order is on its way."),
]

if __name__ == "__main__":
    result = deliver_order_updates(updates, {opted_out_recipient}, InfraiClient())
    print(result)
