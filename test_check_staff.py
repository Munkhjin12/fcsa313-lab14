"""Ажилтны дүрмийг цэвэр, алдаатай болон заагийн мөрөөр шалгана."""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def codes(findings):
    return [(line, reason.split()[0]) for line, reason in findings]


def test_same_id_different_owner_marks_only_later_row():
    data = rows_of(row(), row(staff_id="S10002"), row(firstname="Туяа"))
    assert codes(check_uniqueness(data)) == [(4, "U2")]


def test_changed_room_alone_is_not_a_new_owner():
    assert check_uniqueness(rows_of(row(), row(room="012"))) == []


def test_non_adjacent_copy_has_priority_over_conflict():
    data = rows_of(row(), row(lastname="Баяр"), row(staff_id="S10007"), row(lastname="Баяр"))
    assert codes(check_uniqueness(data)) == [(3, "U2"), (5, "U1")]


@pytest.mark.parametrize("value", ["", " ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_required_missing_is_not_format_error(value):
    data = rows_of(row(email=value))
    assert codes(check_completeness(data)) == [(2, "C1")]
    assert check_validity(data) == []


def test_optional_fields_can_be_absent():
    assert check_completeness(rows_of(row(ext_phone="", room=""), row(ext_phone="0000"))) == []


@pytest.mark.parametrize("placeholder", ["мэдээлэл байхгvй", "  ", "-", "0"])
def test_optional_marker(placeholder):
    data = rows_of(row(room=placeholder))
    assert codes(check_completeness(data)) == [(2, "C2")]
    assert check_validity(data) == []


@pytest.mark.parametrize(("field", "bad", "rule"), [
    ("staff_id", "S1234", "V1"), ("staff_id", "X12345", "V1"),
    ("email", "a@b.mn; b@c.mn", "V2"), ("email", "a@b.mn,b@c.mn", "V2"),
    ("email", "a@b.mn b@c.mn", "V2"), ("email", "a@@b.mn", "V3"),
    ("email", "a@b.", "V3"), ("email", "no.domain@lab", "V3"),
    ("email", "a@.com", "V3"), ("email", "a b@unit.mn", "V3"),
    ("ext_phone", "123", "V4"), ("ext_phone", "12A4", "V4"),
    ("room", "321a", "V5"), ("room", "321А", "V5"), ("room", "1234", "V5"),
    ("hire_date", "2025-02-29", "V6"), ("hire_date", "2026/01/01", "V6"),
    ("hire_date", "2026-09-02", "V7"), ("updated_at", "20240711", "V8"),
    ("updated_at", "2025-13-01", "V8"),
])
def test_bad_value(field, bad, rule):
    assert codes(check_validity(rows_of(row(**{field: bad})))) == [(2, rule)]


def test_valid_dates_digits_and_cyrillic_suffix():
    data = rows_of(row(hire_date="2026-09-01", ext_phone="0025", room="301а"),
                   row(room="321ү", hire_date="2024-02-29"),
                   row(room="002ө", email="qa+team@other.mn"), row(room="", ext_phone=""))
    assert check_validity(data) == []


@pytest.mark.parametrize(("changes", "rule"), [
    ({"firstname": "Бoлд"}, "CS1"), ({"lastname": "Бат1"}, "CS1"),
    ({"lastname": " Бат"}, "CS2"), ({"firstname": "Ба т"}, "CS2"),
    ({"firstname": "Болд "}, "CS2"), ({"education": "Магистр "}, "CS3"),
    ({"education": "доктор"}, "CS3"), ({"job_title": "багш"}, "CS4"),
])
def test_inconsistent_values(changes, rule):
    data = rows_of(row(**changes))
    assert codes(check_consistency(data)) == [(2, rule)]
    assert check_validity(data) == []


def test_cyrillic_hyphen_and_listed_values():
    data = rows_of(row(firstname="Өлзий-Үжин"), row(education="Бакалавр", job_title="Профессор"))
    assert check_consistency(data) == []


def test_unknown_code_and_incorrect_unit_name_are_separate():
    data = rows_of(row(unit_id="U09"), row(unit_id="U02"))
    assert codes(check_accuracy(data, UNITS)) == [(2, "A1"), (3, "A2")]


def test_matching_unit():
    assert check_accuracy(rows_of(row()), UNITS) == []


def test_missing_unit_value_only_counts_as_missing():
    data = rows_of(row(unit_id=""), row(unit_name="0"))
    assert check_accuracy(data, UNITS) == []
    assert codes(check_completeness(data)) == [(2, "C1"), (3, "C1")]


def test_stale_by_one_day():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_two_year_boundary_is_still_current():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"), row())) == []


def test_bad_date_has_no_age():
    data = rows_of(row(updated_at="2023-02-29"))
    assert check_timeliness(data) == []
    assert codes(check_validity(data)) == [(2, "V8")]


def test_k_uses_original_line_numbers():
    data = [(10, row()), (38, row(staff_id="S10020")), (51, row(education="Доктор"))]
    assert k_anonymity(data) == [51]
    assert k_anonymity(data, qi=("unit_id",)) == []
    assert k_anonymity([]) == []
