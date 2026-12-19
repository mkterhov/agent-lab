# Changelog

## 0.2.0 (unreleased)

- New module `lab_harness.calls`: `call(client, *, model, messages, max_tokens)` makes one Messages API call and returns `CallResult(text, stop_reason)` only when the stop reason is `end_turn`.
- Every other stop reason raises a subclass of `StopReasonError`, which carries `stop_reason` and the partial `text`:
  - `TruncatedResponse` for `max_tokens` and `model_context_window_exceeded`;
  - `Refused` for `refusal`;
  - `UnhandledStopReason` for `tool_use`, `pause_turn`, `stop_sequence`, a missing stop reason, and any value the SDK adds later.
- `Client` is a protocol: anything with `messages.create(model=..., messages=..., max_tokens=...)` returning an `anthropic.types.Message`. `anthropic.Anthropic()` fits it, and so does a small test fake.
- No new dependencies. Nothing to migrate: 0.1.0 had no public API.

## 0.1.0 (unreleased)

- Package created. No public API yet.
