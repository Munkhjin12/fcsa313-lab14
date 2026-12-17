"""Түүхий утгаар профайл гаргана. CSV доторх таслалтай утгыг нэг нүдээр уншина."""
from collections import Counter
import csv
import unicodedata


def profile(filename):
    with open(filename, encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    print("Багана            Мөр   Ялгаатай   Хоосон   Дан зай")
    for key in rows[0]:
        values = Counter(row[key] for row in rows)
        spaces = sum(n for s, n in values.items() if s.isspace())
        print(f"{key:16} {len(rows):4} {len(values):10} {values['']:8} {spaces:9}")
    for key in ("education", "job_title"):
        print(f"\n{key}")
        for value, count in Counter(r[key] for r in rows).most_common():
            print(f"{count:3} {value!r}")
    print("\nОвог, нэр, өрөөн дэх латин үсэг")
    for number, row in enumerate(rows, 2):
        for key in ("lastname", "firstname", "room"):
            for letter in row[key]:
                if "LATIN" in unicodedata.name(letter, ""):
                    print(number, key, repr(row[key]), letter, f"U+{ord(letter):04X}")


if __name__ == "__main__":
    profile("staff.csv")
