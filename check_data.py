"""Лаб 14. Зохиомол хэрэглэгчдийн CSV файлыг шалгана."""

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

FIELDS = ("name", "email", "age", "country", "role")
SIZE = 20
# Зохиомол өгөгдөлд хэрэглэдэг хаяг. Орон нутгийн хэсэгт хоосон бүлэг үүсгэхгүй.
ATOM = r"[A-Za-z0-9_+%-]+"
LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
ADDRESS = re.compile(rf"{ATOM}(?:[.]{ATOM})*@(?:{LABEL}[.])+[A-Za-z]{{2,}}")


def audit(stream):
    """Алдааг бүртгэсэн дарааллаар нь буцаана. CSV-ийн толгой нь 1 дүгээр мөр."""
    issues = []
    seen = defaultdict(list)
    reader = csv.reader(stream)
    header = next(reader, [])
    if tuple(header) != FIELDS:
        return 0, [f"HEADER мөр 1 — баганын дараалал буруу {header!r}"]

    count = 0
    while True:
        line = reader.line_num + 1
        cells = next(reader, None)
        if cells is None:
            break
        count += 1
        if len(cells) != len(FIELDS):
            issues.append(f"WIDTH мөр {line} — {len(cells)} багана, хүлээсэн {len(FIELDS)}")

            if len(cells) < len(FIELDS):
                # Аль багана орхигдсоныг баттай тогтоох боломжгүй.
                continue
        # Илүү багана байвал эхний таван утгыг шалгана.
        row = dict(zip(FIELDS, cells))
        for key in FIELDS:
            if not row.get(key, "").strip():
                issues.append(f"EMPTY мөр {line} — {key} хоосон")

        address = row.get("email", "")
        if address.strip():
            if not ADDRESS.fullmatch(address):
                issues.append(f"FORMAT мөр {line} — email={address!r}")
            # Оюутны сонголт. Эх бичлэгийг том жижиг үсэг, зайтай нь харьцуулна.
            seen[address].append(line)

        age = row.get("age", "").strip()
        if age:
            if not re.fullmatch(r"-?[0-9]+", age):
                issues.append(f"TYPE мөр {line} — age={age!r} бүхэл тоо биш")
            else:
                digits = age.lstrip("0") or "0"
                if age.startswith("-") or len(digits) > 3 or not 0 < int(digits) < 120:
                    issues.append(f"RANGE мөр {line} — age={age} зөвшөөрсөн муж 1–119")

    if count != SIZE:
        issues.insert(0, f"COUNT — {count} мөр, хүлээсэн {SIZE}")
    for address, lines in seen.items():
        if len(lines) > 1:
            numbers = ", ".join(map(str, lines))
            issues.append(f"DUP мөр {numbers} — {address!r} давхардсан")
    return count, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    source = parser.parse_args().csv_file
    try:
        with source.open("r", encoding="utf-8-sig", newline="") as stream:
            count, issues = audit(stream)
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"Өгөгдлийн мөр = {count}")
    for issue in issues:
        print(issue)
    print(f"Нийт асуудал = {len(issues)}")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
