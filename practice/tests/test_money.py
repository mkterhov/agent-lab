import pytest

from splitter.money import format_cents, parse_amount, split_by_weights, split_evenly


def test_even_split_with_no_remainder():
    assert split_evenly(900, 3) == [300, 300, 300]


def test_uneven_split_adds_up_exactly_to_the_expense():
    parts = split_evenly(1000, 3)
    assert parts == [334, 333, 333]
    assert sum(parts) == 1000


@pytest.mark.parametrize("amount", [1, 2, 7, 99, 100, 101, 12345])
@pytest.mark.parametrize("people", [1, 2, 3, 6, 7])
def test_even_split_parts_differ_by_at_most_one_cent(amount, people):
    parts = split_evenly(amount, people)
    assert sum(parts) == amount
    assert max(parts) - min(parts) <= 1


def test_weighted_split_adds_up_exactly():
    parts = split_by_weights(1000, [2, 1, 1])
    assert parts == [500, 250, 250]
    parts = split_by_weights(1001, [1, 1, 1])
    assert sum(parts) == 1001


def test_split_rejects_bad_input():
    with pytest.raises(ValueError):
        split_evenly(100, 0)
    with pytest.raises(ValueError):
        split_by_weights(100, [0, 0])
    with pytest.raises(ValueError):
        split_evenly(-5, 2)


@pytest.mark.parametrize(
    ("text", "cents"),
    [("12", 1200), ("12.3", 1230), ("12.34", 1234), ("0.05", 5), (" 7.00 ", 700)],
)
def test_parse_amount(text, cents):
    assert parse_amount(text) == cents


@pytest.mark.parametrize("text", ["", "abc", "-1", "1.234", "1,50", "1.", ".5"])
def test_parse_amount_rejects_bad_text(text):
    with pytest.raises(ValueError):
        parse_amount(text)


def test_format_cents():
    assert format_cents(1234) == "12.34"
    assert format_cents(5) == "0.05"
    assert format_cents(-250) == "-2.50"
