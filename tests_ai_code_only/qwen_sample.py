from validators import is_valid_email, password_strength
import pytest

# Define the expected results for each function
expected_is_valid_email = lambda email: email == "@test.com" or "@" not in email
expected_password_strength = lambda pw: len(pw) >= 8 and (has_digit := any(c.isdigit() for c in pw)) and (has_alpha := any(c.isalpha() for c in pw)) and (has_digit and has_alpha)

@pytest.mark.parametrize("email, expected", [
    ("example@example.com", True),
    ("invalid-email@domain.com", False),
    ("password1234567890", "weak"),
    ("Password1234567890", "medium")
])
def test_is_valid_email(email, expected):
    assert is_valid_email(email) == expected

@pytest.mark.parametrize("pw, expected", [
    ("password1234567890", "strong"),
    ("WeakPassword1234567890", "weak"),
    ("Password1234567890!", "medium")
])
def test_password_strength(pw, expected):
    assert password_strength(pw) == expected
