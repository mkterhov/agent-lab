"""Stop-reason handling in `lab_harness.calls`, tested with a fake client (no network)."""

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

import pytest
from anthropic.types import Message, MessageParam, TextBlock, ToolUseBlock, Usage
from lab_harness.calls import (
    CallResult,
    Refused,
    StopReasonError,
    TruncatedResponse,
    UnhandledStopReason,
    call,
)

if TYPE_CHECKING:
    # Checked by mypy only: the real SDK client must fit the protocol `call` accepts.
    import anthropic
    from lab_harness.calls import Client

    _real: Client = anthropic.Anthropic(api_key="not-used")

MODEL = "fake-model"
MESSAGES: list[MessageParam] = [{"role": "user", "content": "Say hello."}]


def make_message(stop_reason: str | None, content: list[Any]) -> Message:
    # model_construct skips validation, so a test can send a stop reason the SDK does not know.
    return Message.model_construct(
        id="msg_fake",
        type="message",
        role="assistant",
        model=MODEL,
        content=content,
        stop_reason=stop_reason,
        stop_sequence=None,
        usage=Usage(input_tokens=3, output_tokens=2),
    )


def text(value: str) -> TextBlock:
    return TextBlock(type="text", text=value)


class FakeMessages:
    def __init__(self, response: Message) -> None:
        self.response = response
        self.requests: list[dict[str, Any]] = []

    def create(self, *, model: str, messages: Iterable[MessageParam], max_tokens: int) -> Message:
        self.requests.append({"model": model, "messages": list(messages), "max_tokens": max_tokens})
        return self.response


class FakeClient:
    """The one attribute `call` uses: `client.messages.create(...)`."""

    def __init__(self, response: Message) -> None:
        self.messages = FakeMessages(response)


def run(stop_reason: str | None, content: list[Any]) -> CallResult:
    return call(
        FakeClient(make_message(stop_reason, content)),
        model=MODEL,
        messages=MESSAGES,
        max_tokens=50,
    )


def test_stop_reason_end_turn_returns_text_and_stop_reason() -> None:
    client = FakeClient(make_message("end_turn", [text("Hello"), text(", world.")]))

    result = call(client, model=MODEL, messages=MESSAGES, max_tokens=50)

    assert result == CallResult(text="Hello, world.", stop_reason="end_turn")
    assert client.messages.requests == [{"model": MODEL, "messages": MESSAGES, "max_tokens": 50}]


def test_stop_reason_end_turn_ignores_non_text_blocks() -> None:
    tool_use = ToolUseBlock(type="tool_use", id="toolu_1", name="noop", input={})

    result = run("end_turn", [text("Only this."), tool_use])

    assert result.text == "Only this."


def test_stop_reason_max_tokens_raises_truncated_with_partial_text() -> None:
    with pytest.raises(TruncatedResponse) as caught:
        run("max_tokens", [text("The answer is cut")])

    assert caught.value.text == "The answer is cut"
    assert caught.value.stop_reason == "max_tokens"
    assert "max_tokens" in str(caught.value)


def test_stop_reason_context_window_exceeded_raises_truncated() -> None:
    with pytest.raises(TruncatedResponse) as caught:
        run("model_context_window_exceeded", [text("Partial")])

    assert caught.value.text == "Partial"
    assert caught.value.stop_reason == "model_context_window_exceeded"


def test_stop_reason_refusal_raises_refused() -> None:
    with pytest.raises(Refused) as caught:
        run("refusal", [text("I can't")])

    assert caught.value.stop_reason == "refusal"
    assert caught.value.text == "I can't"
    assert not isinstance(caught.value, TruncatedResponse)


@pytest.mark.parametrize(
    "stop_reason", ["tool_use", "pause_turn", "stop_sequence", "brand_new_reason", None]
)
def test_stop_reason_unhandled_raises_and_names_it(stop_reason: str | None) -> None:
    with pytest.raises(UnhandledStopReason) as caught:
        run(stop_reason, [text("whatever")])

    assert caught.value.stop_reason == stop_reason
    assert repr(stop_reason) in str(caught.value)
    assert not isinstance(caught.value, TruncatedResponse | Refused)


def test_stop_reason_errors_share_one_base_class() -> None:
    for error in (TruncatedResponse, Refused, UnhandledStopReason):
        assert issubclass(error, StopReasonError)
