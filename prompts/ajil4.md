# 4. Зохиомол өгөгдлийн гурван хувилбар

2026-12-17. Эхний хоёр оролдлогод Qwen2.5-0.5B-Instruct загварыг локал орчинд ашиглав.
Хариултын CSV блокийн доторх мөрүүдийг хэвээр нь хадгалсан. Гурав дахь хувилбарыг OpenAI Codex (GPT-6) үүсгэв.

## 1. Qwen2.5-0.5B-Instruct

```text
Output just a CSV with exactly 20 synthetic users, without Markdown. First line must be name,email,age,country,role. Each invented record must have a plausible fictional name, a different example.org email, integer age between 1 and 119, a country, and a role (reader, reviewer or editor). Use no actual personal data or real contact details. Use letters and digits only in email local parts. Do not include commentary.
```

[CSV гаралт](users-first.csv) · [Шалгалт](../results/check-v1.txt)

Загвар 24 бичлэг үүсгэв. Сүүлийн 12 нас зөвшөөрсөн мужаас хэтэрсэн. Нэрийн талбарт хаяг орсон.

## 2. Qwen2.5-0.5B-Instruct

```text
The first CSV contained 24 records and 12 ages outside 1..119. Regenerate from scratch.
Return exactly 20 rows following this literal header:
name,email,age,country,role
Never put @ in the name field. Use made-up two-word names and no personal data. Each email must use example.org. Pick reader, editor or reviewer for role. Use the following twenty (email, age) pairs, one pair per row, without changing their numbers. Stop at m20. Output CSV only.
m01@example.org,32
m02@example.org,46
m03@example.org,20
m04@example.org,83
m05@example.org,19
m06@example.org,34
m07@example.org,51
m08@example.org,24
m09@example.org,35
m10@example.org,60
m11@example.org,45
m12@example.org,55
m13@example.org,39
m14@example.org,29
m15@example.org,21
m16@example.org,40
m17@example.org,43
m18@example.org,48
m19@example.org,72
m20@example.org,26
```

[CSV гаралт](users-second.csv) · [Шалгалт](../results/check-v2.txt)

Загвар хүсэлтийн хэсгийг CSV-д оруулж, үлдсэн 20 мөрд зөвхөн хаяг, насыг буцаав.

## 3. OpenAI Codex (GPT-6)

```text
Qwen-ийн эхний гаралт 24 мөртэй, хоёр дахь нь хаяг, нас хоёрыг л агуулжээ.
Яг 20 мөр бүхий CSV өг. Эхний мөр name,email,age,country,role.
Хэрэглэгч бүр таван утгатай. Жишээ нь "Leni Pavo,m01@example.org,32,IT,reader".
Нэр бүр хоёр үгтэй, бүх өгөгдөл зохиомол, бодит PII агуулаагүй байна.
Хаяг m01@example.org-оос m20@example.org хүртэл дараалсан байна.
Хаяг тус бүрд доорх насыг дарааллаар нь ашигла.
32,46,20,83,19,34,51,24,35,60,45,55,39,29,21,40,43,48,72,26
Улсыг хоёр том үсгээр илэрхийл. Үүрэг нь reader, editor, reviewer гуравт багтана.
Оршил, тайлбар, Markdown тэмдэглэгээ оруулахгүй.
```

[CSV гаралт](../users.csv) · [Шалгалт](../results/check-v3.txt)

Загварт таван талбартай жишээ өгч, хаяг, насыг тусад нь тогтоов. 20 мөр шалгалт давсан.
