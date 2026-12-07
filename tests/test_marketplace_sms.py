from src.marketplace_sms import BuyerUpdate, deliver_order_updates


class RecordingClient:
    def __init__(self):
        self.calls = []

    def send_batch(self, messages, request_id):
        self.calls.append((messages, request_id))
        return {"message_id": "example"}


def test_opted_out_buyer_is_suppressed_and_other_update_is_sent():
    client = RecordingClient()
    updates = [
        BuyerUpdate("order-1", "+15550001", "Ready for pickup"),
        BuyerUpdate("order-2", "+15550002", "Handed to carrier"),
    ]

    decisions = deliver_order_updates(updates, {"+15550002"}, client)

    assert [(item.order_id, item.sent, item.reason) for item in decisions] == [
        ("order-2", False, "buyer opted out"),
        ("order-1", True, "sent"),
    ]
    assert client.calls == [
        ([{"to": "+15550001", "body": "Ready for pickup"}], "order-updates-order-1")
    ]
