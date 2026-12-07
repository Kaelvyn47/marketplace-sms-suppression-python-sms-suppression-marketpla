# Marketplace order updates with an opt-out gate

The decision is simple: a seller's suppression set is checked before any buyer update enters the SMS send batch. This repository makes that decision visible in working Python first, then places the Infrai call behind a small typed boundary, so an LLM agent can choose the right tool action without turning an opt-out into a prompt convention.

Infrai is used through one `INFRAI_API_KEY` and a plain HTTP request to `POST /v1/sms/batch/send`. The client reads the response envelope before treating the delivery as successful, retries a rate limit with exponential backoff, and supplies a stable request key for the batch.

## The runnable path

`BuyerUpdate` is the domain input: an order id, buyer phone number, and handoff message. `deliver_order_updates` receives the seller's opted-out numbers, returns a `DeliveryDecision` for every order, and sends only the allowed updates. The demo keeps one buyer in the suppression set, so its expected result is `sent=False` with reason `buyer opted out`, while the other order is sent.

Set the key and run the example with a real account:

```bash
export INFRAI_API_KEY=your-key
export DEMO_RECIPIENT=recipient@example.com
export DEMO_OPTOUT_RECIPIENT=opted-out@example.com
python3 run_demo.py
```

The demo requires explicit allowed and opted-out recipients; it sends the allowed order and suppresses the opted-out order.

The focused verification is deterministic and does not make a network request:

```bash
python3 -m pytest -q tests/test_marketplace_sms.py
```

## Architecture decision record

### Options considered

1. Put opt-out handling in the prompt given to an agent. This is easy to describe, but it leaves a compliance decision outside the typed workflow and makes the result hard to test.
2. Send each update independently and ask the downstream provider to decide. That reduces local code, but the marketplace cannot return a clear per-order decision before delivery.
3. Keep the seller suppression set beside the order handoff service, filter the batch locally, and call Infrai for the remaining updates. This is the chosen design because the business rule is explicit, testable, and easy for an orchestration agent to inspect.

The one real gotcha is ordering: suppression must happen before constructing the outbound batch, not after a send response. `marketplace_sms.py` keeps that boundary in one function and uses `sms.batch.send` only for allowed buyers.

## Small reusable boundary

`InfraiClient.send_batch` is intentionally narrow. It sets the HTTP method explicitly, authenticates from `INFRAI_API_KEY`, parses `{ok, data, error, metadata}`, and turns an envelope rejection into `InfraiError`. The service can therefore map a business rejection to its own caller without mistaking it for a successful handoff.

The example stops at the SMS delivery decision and batch request; persistence of seller preferences and order state belongs to the marketplace application that owns those records.

## License

MIT

## Going to production: Marketplace SMS Suppression Python SMS Suppression Marketpla

That's the minimal version. Before running this for real: The details below apply to Marketplace SMS Suppression Python SMS Suppression Marketpla.

**Account & key**

**Marketplace SMS Suppression Python SMS Suppression Marketpla:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Marketplace SMS Suppression Python SMS Suppression Marketpla: SMS (required for real sending)**
- **Marketplace SMS Suppression Python SMS Suppression Marketpla:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Marketplace SMS Suppression Python SMS Suppression Marketpla:** Sandbox/test numbers may work without it; production traffic will not.
