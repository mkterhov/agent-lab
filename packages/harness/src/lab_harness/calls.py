"""One model call, with every stop reason handled on purpose.

A response from the Messages API always says why the model stopped. Code that
reads only `content` treats a cut-off answer, a refusal and a request to run a
tool as if they were all finished answers. That bug is silent: the text looks
plausible, and nothing fails until much later. So `call` returns only when the
model finished its turn, and raises a named exception for everything else.

Stop reasons in the installed SDK (anthropic 2.23.0, `anthropic.types.StopReason`)
and what `call` does with each:

- `end_turn`: the model finished. Return a `CallResult`.
- `max_tokens`, `model_context_window_exceeded`: the answer was cut off.
  Raise `TruncatedResponse`, keeping the partial text.
- `refusal`: the model declined. Raise `Refused`.
- `tool_use`, `pause_turn`, `stop_sequence`, and anything new: these need a tool
  loop, a continuation or a caller that set stop sequences, none of which `call`
  does. Raise `UnhandledStopReason` naming it, rather than guess.

The client and the model are arguments; nothing here reads the environment.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Protocol

from anthropic.types import ContentBlock, Message, MessageParam

TRUNCATED = frozenset({"max_tokens", "model_context_window_exceeded"})


class MessagesAPI(Protocol):
    def create(
        self, *, model: str, messages: Iterable[MessageParam], max_tokens: int
    ) -> Message: ...


class Client(Protocol):
    """Anything with `messages.create`, such as `anthropic.Anthropic()` or a test fake."""

    @property
    def messages(self) -> MessagesAPI: ...


@dataclass(frozen=True)
class CallResult:
    """A finished answer: the text the model wrote and why it stopped."""

    text: str
    stop_reason: str


class StopReasonError(Exception):
    """The model stopped for a reason other than finishing its turn.

    Carries the stop reason and whatever text the model wrote before stopping,
    so a caller can log it, retry with a larger budget, or show it as partial.
    """

    def __init__(self, stop_reason: str | None, text: str, message: str) -> None:
        super().__init__(message)
        self.stop_reason = stop_reason
        self.text = text


class TruncatedResponse(StopReasonError):
    """The answer was cut off by the token limit or the context window."""


class Refused(StopReasonError):
    """The model declined to answer."""


class UnhandledStopReason(StopReasonError):
    """A stop reason `call` does not handle, such as `tool_use` or a new one."""


def call(
    client: Client,
    *,
    model: str,
    messages: Sequence[MessageParam],
    max_tokens: int,
) -> CallResult:
    """Make one Messages API call and return its text, or raise why it has none.

    Raises `TruncatedResponse`, `Refused` or `UnhandledStopReason`, all subclasses
    of `StopReasonError`.
    """
    response = client.messages.create(model=model, messages=messages, max_tokens=max_tokens)
    stop_reason = response.stop_reason
    text = text_of(response.content)

    if stop_reason == "end_turn":
        return CallResult(text=text, stop_reason=stop_reason)
    if stop_reason in TRUNCATED:
        raise TruncatedResponse(
            stop_reason, text, f"response truncated (stop reason {stop_reason!r})"
        )
    if stop_reason == "refusal":
        raise Refused(stop_reason, text, "the model refused (stop reason 'refusal')")
    raise UnhandledStopReason(stop_reason, text, f"unhandled stop reason {stop_reason!r}")


def text_of(content: Iterable[ContentBlock]) -> str:
    """Join the text blocks, in order, and skip the rest.

    One answer can arrive as several text blocks (citations split it, for
    example), so they are joined without a separator. Thinking and tool blocks
    are not part of the answer.
    """
    return "".join(block.text for block in content if block.type == "text")
