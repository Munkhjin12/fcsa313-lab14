#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
import unicodedata
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


MANDATORY = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name",
    "job_title", "education", "email", "hire_date", "updated_at",
)
ALLOWED = {
    "education": {"Бакалавр", "Магистр", "Доктор"},
    "job_title": {
        "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
        "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
        "Инженер", "Менежер",
    },
}
CUTOFF = AS_OF.replace(year=AS_OF.year - 2)
EMAIL = re.compile(r"[^@.,;\s]+(?:\.[^@.,;\s]+)*@[^@.,;\s]+(?:\.[^@.,;\s]+)+")
MARKER_MAP = str.maketrans({"v": "ү", "a": "а", "x": "х", "e": "е"})


def missing(value):
    """Зөвхөн орлуулагчийг танихдаа үсэг, зайг жигдэлнэ."""
    normalized = " ".join((value or "").casefold().split()).translate(MARKER_MAP)
    return normalized in {"", "0", "-", "мэдээлэл байхгүй"}


def cyrillic(letter):
    return letter.isalpha() and "CYRILLIC" in unicodedata.name(letter, "")


def valid_room(value):
    prefix, suffix = value[:3], value[3:]
    if not re.fullmatch(r"[0-9]{3}", prefix):
        return False
    return not suffix or (len(suffix) == 1 and cyrillic(suffix) and suffix.islower())


def calendar_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value or ""):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def check_uniqueness(rows):
    """Бүтэн хуулбарыг эхэлж ялгаад үлдсэн мөрд ID ба эзэмшигчийг тулгана."""
    errors, copies, owners = [], {}, {}
    for n, rec in rows:
        record = frozenset(rec.items())
        if record in copies:
            errors.append((n, f"U1 {copies[record]} дугаар мөрийн хуулбар"))
            continue
        copies[record] = n
        sid = rec["staff_id"]
        name = (rec["lastname"], rec["firstname"])
        if missing(sid) or any(missing(part) for part in name):
            continue
        identity = tuple(part.strip() for part in name)
        owner_line, owner = owners.setdefault(sid, (n, identity))
        if owner != identity:
            errors.append((n, f"U2 {sid} нь {owner_line} дугаар мөрд өөр эзэмшигчтэй"))
    return errors


def check_completeness(rows):
    errors = []
    for n, rec in rows:
        for key in MANDATORY:
            if missing(rec.get(key)):
                errors.append((n, f"C1 {key} утга дутуу {rec.get(key)!r}"))
        for key in ("room", "ext_phone"):
            if rec.get(key) and missing(rec[key]):
                errors.append((n, f"C2 {key} орлуулагч {rec[key]!r}"))
    return errors


def format_errors(rec):
    """Нэг нүдний хэлбэр ба мужийн алдааг дараалж шалгана."""
    for key, rule, valid in (
        ("staff_id", "V1", re.compile(r"S[0-9]{5}").fullmatch),
        ("ext_phone", "V4", re.compile(r"[0-9]{4}").fullmatch),
        ("room", "V5", valid_room),
    ):
        value = rec.get(key)
        if not missing(value) and not valid(value):
            yield f"{rule} {key} хэлбэр буруу {value!r}"

    address = rec.get("email")
    if not missing(address):
        parts = re.split(r"[\s;,]+", address)
        if sum("@" in part for part in parts) > 1:
            yield f"V2 нэг нүдэнд олон хаяг {address!r}"
        elif not EMAIL.fullmatch(address):
            yield f"V3 хаягийн бүтэц буруу {address!r}"

    for key, rule in (("hire_date", "V6"), ("updated_at", "V8")):
        raw = rec.get(key)
        if missing(raw):
            continue
        parsed = calendar_date(raw)
        if parsed is None:
            yield f"{rule} {key} буруу огноо {raw!r}"
        elif key == "hire_date" and parsed > AS_OF:
            yield f"V7 {parsed} нь {AS_OF}-оос хойш"


def check_validity(rows):
    return [(n, reason) for n, rec in rows for reason in format_errors(rec)]


def check_consistency(rows):
    errors = []
    for n, rec in rows:
        for key in ("firstname", "lastname"):
            value = rec.get(key)
            if missing(value):
                continue
            if any(ch.isspace() for ch in value):
                errors.append((n, f"CS2 {key} илүү зай {value!r}"))
            letters = [ch for ch in value if not ch.isspace() and ch != "-"]
            if not letters or not all(cyrillic(ch) for ch in letters):
                errors.append((n, f"CS1 {key} кирилл бичлэг зөрсөн {value!r}"))
        for key, rule in (("education", "CS3"), ("job_title", "CS4")):
            value = rec.get(key)
            if not missing(value) and value not in ALLOWED[key]:
                errors.append((n, f"{rule} {key} жагсаалтад байхгүй {value!r}"))
    return errors


def check_accuracy(rows, units):
    errors = []
    for n, rec in rows:
        code, label = rec.get("unit_id"), rec.get("unit_name")
        if missing(code):
            continue
        if code not in units:
            errors.append((n, f"A1 {code} лавлахад байхгүй"))
        elif not missing(label) and label != units[code]:
            errors.append((n, f"A2 {code} {label!r} лавлахад {units[code]!r}"))
    return errors


def check_timeliness(rows):
    errors = []
    for n, rec in rows:
        updated = calendar_date(rec.get("updated_at"))
        if updated and updated < CUTOFF:
            errors.append((n, f"T1 {updated} огнооноос хойш хоёр жил өнгөрсөн"))
    return errors


def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Өгсөн талбарын хослолоор ганц тохиолдсон бичлэгийн эх мөрийг олно."""
    keys = [(n, tuple(rec[field] for field in qi)) for n, rec in rows]
    sizes = Counter(key for _, key in keys)
    return [n for n, key in keys if sizes[key] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        score = f"{(total - b) / total:.1%}" if total else "—"
        print(f"{dim:<14}{b:>15}{score:>9}")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
