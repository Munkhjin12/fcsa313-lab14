"""Тайлбаргүй кодыг уншаад гаргасан хүлээлтүүд. Анхны хувилбарын туршилт."""
import pytest
from validators import is_valid_email, password_strength


@pytest.mark.parametrize(("address", "result"), [
    ("", False),
    ("plain", False),
    ("@example.org", True),
    ("@", True),
    ("user@campus", True),
    ("u.ser@campus", True),
    ("a@b@c.mn", True),
    ("mail@unit.mn", True),
    ("a@test.com", False),
    ("A@TEST.COM", True),
    ("a@mytest.com", True),
])
def test_address_as_implemented(address, result):
    assert is_valid_email(address) is result


@pytest.mark.parametrize(("text", "result"), [
    ("12ab!xy", "weak"),
    ("mondays!", "medium"),
    ("89898989", "medium"),
    ("abcd1234", "strong"),
    ("!8!!!!!!", "medium"),
    ("өнөөдөр1", "strong"),
])
def test_password_as_implemented(text, result):
    assert password_strength(text) == result
