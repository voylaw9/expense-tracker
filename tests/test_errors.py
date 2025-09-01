import pytest

from expense_tracker.logic import parse_amount_to_cents


def test_amount_must_be_positive():
    with pytest.raises(ValueError):
        parse_amount_to_cents("0")
    with pytest.raises(ValueError):
        parse_amount_to_cents("-1.00")
