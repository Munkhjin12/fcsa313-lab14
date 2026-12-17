"""CSV-ийн мөрийн тоо, хаягийн бичлэг, хоосон утга, заагийн тестүүд."""

import csv
import io
from collections import Counter
from pathlib import Path

import pytest

from check_data import FIELDS, audit

ROOT = Path(__file__).resolve().parent


def dataset(*, count=20, **changes):
    rows = [[f"Sola {i}", f"s{i}@example.org", "30", "MN", "reader"] for i in range(count)]
    for field, value in changes.items():
        rows[0][FIELDS.index(field)] = value
    return rows


def run(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream).writerows([FIELDS, *rows])
    stream.seek(0)
    return audit(stream)[1]


@pytest.mark.parametrize("count", [0, 19, 21])
def test_wrong_number_of_records(count):
    assert run(dataset(count=count)) == [f"COUNT — {count} мөр, хүлээсэн 20"]


@pytest.mark.parametrize("age", ["1", "119", "30", "001"])
def test_valid_age(age):
    assert run(dataset(age=age)) == []


@pytest.mark.parametrize(("age", "code"), [
    ("0", "RANGE"), ("-5", "RANGE"), ("120", "RANGE"), ("199", "RANGE"),
    ("19.5", "TYPE"), ("twenty", "TYPE"), ("1_1", "TYPE"),
])
def test_invalid_age(age, code):
    issues = run(dataset(age=age))
    assert len(issues) == 1 and issues[0].startswith(f"{code} мөр 2 ")


@pytest.mark.parametrize("field", FIELDS)
def test_space_only_is_one_missing_value(field):
    assert run(dataset(**{field: " \t "})) == [f"EMPTY мөр 2 — {field} хоосон"]


@pytest.mark.parametrize("email", [
    "q.a+3@example.org", "x@lab.example.org", "g12@unit-1.mn",
])
def test_valid_email(email):
    assert run(dataset(email=email)) == []


@pytest.mark.parametrize("email", [
    "no.example.org", "a@@b.mn", "a@b", "a@.com", "a..b@unit.org", "ab@-x.mn",
])
def test_csv_email_must_be_structured(email):
    assert run(dataset(email=email)) == [f"FORMAT мөр 2 — email={email!r}"]


def test_identical_spelling_only():
    rows = dataset(email="Dana@example.org")
    rows[1][1] = "dana@example.org"
    assert run(rows) == []
    rows[2][1] = rows[3][1] = rows[0][1]
    assert run(rows) == ["DUP мөр 2, 4, 5 — 'Dana@example.org' давхардсан"]


def test_physical_line_after_quoted_newline():
    rows = dataset(name="Sol, Lake\nEast")
    rows[1][2] = "0"
    assert run(rows)[0].startswith("RANGE мөр 4 ")


def test_bad_width_does_not_hide_age_problem():
    rows = dataset(age="200")
    rows[0].append("extra")
    assert [i.split()[0] for i in run(rows)] == ["WIDTH", "RANGE"]


def test_supplied_bad_file_exercises_all_required_checks():
    with (ROOT / "users-bad.csv").open(encoding="utf-8", newline="") as f:
        count, issues = audit(f)
    assert count == 14
    assert Counter(i.split()[0] for i in issues) == {
        "COUNT": 1, "RANGE": 2, "TYPE": 1, "FORMAT": 3, "EMPTY": 5, "DUP": 1
    }
    assert issues[-1] == "DUP мөр 2, 10 — 'dana@example.org' давхардсан"


def test_v1_errors():
    with (ROOT / "prompts/users-first.csv").open(encoding="utf-8", newline="") as f:
        count, issues = audit(f)
    assert count == 24
    assert issues[0].startswith("COUNT ")
    assert [int(issue.split()[2]) for issue in issues[1:]] == list(range(14, 26))


def test_short_records_are_not_misread_as_email_or_age():
    with (ROOT / "prompts/users-second.csv").open(encoding="utf-8", newline="") as f:
        count, issues = audit(f)
    assert count == 21
    assert Counter(i.split()[0] for i in issues) == {
        "COUNT": 1, "WIDTH": 20, "FORMAT": 1, "TYPE": 1
    }


def test_regenerated_data_matches_the_request():
    with (ROOT / "users.csv").open(encoding="utf-8", newline="") as f:
        assert audit(f) == (20, [])
        f.seek(0)
        rows = list(csv.DictReader(f))
    assert [int(r["age"]) for r in rows] == [
        32, 46, 20, 83, 19, 34, 51, 24, 35, 60, 45, 55, 39, 29, 21, 40, 43, 48, 72, 26
    ]
    for number, row in enumerate(rows, start=1):
        assert row["email"] == f"m{number:02d}@example.org"
        assert len(row["name"].split()) == 2 and "@" not in row["name"]
        assert len(row["country"]) == 2 and row["country"].isupper()
        assert row["role"] in {"reader", "editor", "reviewer"}
