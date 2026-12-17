"""Нийтлэх хувилбар бүрийн бүлгийн хэмжээ болон ганц мөрүүдийг харьцуулна."""
from collections import Counter

from check_staff import k_anonymity, load


def main():
    units = {u["unit_id"]: u["type"] for _, u in load("units.csv")}
    rows = [(line, {**rec, "unit_type": units[rec["unit_id"]]}) for line, rec in load("staff.csv")]
    print("Нийт мөр =", len(rows))
    for fields in [
        ("unit_id", "job_title", "education"),
        ("unit_type", "job_title", "education"),
        ("unit_type", "job_title"),
    ]:
        keys = Counter(tuple(rec[key] for key in fields) for _, rec in rows)
        lines = k_anonymity(rows, fields)
        print("\n" + ", ".join(fields))
        print(f"Бүлгийн тоо = {len(keys)}, хамгийн бага бүлгийн хэмжээ = {min(keys.values())}")
        print(f"k=1 мөр = {len(lines)} ({len(lines)/len(rows):.1%})")
        if lines:
            print("Ганц мөрүүд =", ", ".join(map(str, lines)))


if __name__ == "__main__":
    main()
