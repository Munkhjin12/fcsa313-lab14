"""Тайлбарт заасан дөрвөн дүрэм ба нууц үгийн гурван ангилал."""

import pytest

from validators import is_valid_email, password_strength


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("n@unit.mn", id="one-character-local"),
        pytest.param("dept.qa@unit.example.edu", id="multiple-dots"),
        pytest.param("a@.com", id="leading-dot-allowed-by-rule-2"),
        pytest.param("A@TEST.COM", id="exact-case-policy"),
        pytest.param("qa@Test.com", id="mixed-case-policy"),
        pytest.param("qa@sub.test.com", id="subdomain-not-blocked"),
        pytest.param("qa@contest.com", id="similar-domain"),
        pytest.param("test.com@unit.mn", id="blocked-name-in-local"),
    ],
)
def test_accept_when_all_four_hold(email):
    assert is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("", id="empty"),
        pytest.param("institute.mn", id="missing-sign"),
        pytest.param("u@@unit.mn", id="adjacent-signs"),
        pytest.param("u@v@unit.mn", id="separated-signs"),
        pytest.param("u@v@w@unit.mn", id="three-signs"),
    ],
)
def test_rule_1_exactly_one_at(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("qa@localhost", id="no-dot"),
        pytest.param("q.a@unit", id="dot-on-left"),
        pytest.param("qa@", id="empty-domain"),
    ],
)
def test_rule_2_domain_needs_dot(email):
    assert is_valid_email(email) is False


def test_rule_3_local_part_required():
    assert is_valid_email("@unit.mn") is False


def test_rule_4_reserved_domain():
    assert is_valid_email("n@test.com") is False


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("", "weak", id="length-0"),
        pytest.param("abc123!", "weak", id="length-7-both"),
        pytest.param("0000000", "weak", id="length-7-numeric"),
        pytest.param("abcdefgh", "medium", id="letters-only"),
        pytest.param("12345678", "medium", id="digits-only"),
        pytest.param("!-.!-.!?", "medium", id="neither"),
        pytest.param("abcd!@#$", "medium", id="no-digit"),
        pytest.param("1234!@#$", "medium", id="no-letter"),
        pytest.param("7abcdefg", "strong", id="first-digit"),
        pytest.param("abcdefg7", "strong", id="last-digit"),
        pytest.param("1234567Z", "strong", id="one-letter"),
        pytest.param("1......a", "strong", id="both-with-symbols"),
        pytest.param("Өнөөдөр1", "strong", id="mongolian"),
        pytest.param("room-1234-entry", "strong", id="length-above-8"),
    ],
)
def test_strength_by_length_and_character_classes(text, expected):
    assert password_strength(text) == expected
