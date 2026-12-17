# 2. Хэрэгжүүлэлтээс болон тайлбараас тест үүсгэсэн нь

2026-12-17. Доорх оролтууд бүгд багшийн анхны файлаас эхэлсэн.

## A. Qwen2.5-0.5B-Instruct, зөвхөн функцүүд

Локал загварын хувилбар `7ae557604adf67be50417f59c2c2f167def9a775`.
Transformers 4.56.2, PyTorch 2.8.0, CPU, greedy decoding, дээд хязгаар 850 шинэ токен.

```text
Create a pytest module covering the observed behavior of these Python functions. Import both from validators. Include valid and invalid email samples and password boundary values. Give the test code only, without implementing the functions.

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

### Загварын бүтэн хариулт

```python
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
```

This solution includes two tests:

1. `test_is_valid_email`: This test checks whether the `is_valid_email` function correctly identifies valid emails that end with `.com`.
2. `test_password_strength`: This test verifies the correctness of the `password_strength` function by ensuring it returns appropriate strength levels based on the length of the password and its presence of digits and letters.

Хариултын кодод хоёр функцийн импорт байгаагүй. [Ажиллуулсан файлд](../tests_ai_code_only/qwen_sample.py) зөвхөн импорт нэмэв. Хүлээлтийг тааруулж засаагүй.

## Б. OpenAI Codex (GPT-6), зөвхөн функцүүд

```text
Дараах Python кодын одоогийн үйлдлийг баримтжуулах pytest багц бич.
Оролтын жишээнд @ тэмдэг байхгүй, нэг, хэд хэдэн удаа орсон хаяг, цэггүй хаяг,
их ба бага үсэгтэй домэйн, урт 7 ба 8 нууц үг оруул. Гаднаас и-мэйлийн стандарт бүү нэм.
Хоёр функцийг validators модулиас импортло.

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

### Гаралт

[Анхны тестийн код](../tests_ai_code_only/test_observed.py). Энэ багц `@`, `u.ser@campus`, `a@b@c.mn` оролтуудад True хүлээж, анхны хэрэгжүүлэлтийг давтсан.

## В. OpenAI Codex (GPT-6), тайлбартай бүтэн файл

```text
Доорх файлын тайлбар нь шалгах ёстой гэрээ. pytest ашиглан validators.py дахь хоёр функцийг шалга.
Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич.
Дүрэм бүрийг дангаар нь зөрчих жишээ сонгож, нэг шалгалт нөгөөгөө халхлахгүйг анхаар.
Яг хоёр @, домэйнгүй, олон цэгтэй, зааг утга 7 ба 8, тоо үсгийн бүх хослолыг хамруул.
Тодруулсан хоёр шийдвэрийг мөрд. a@.com зөвшөөрөгдөнө. Зөвхөн яг test.com домэйн хориотой.
Функцийн нэр, тайлбар болон кейсийн ID-аас унасан шалтгаан нь харагдахаар бич.

"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

### Гаралт

[Шалгасан 32 тохиолдол](../tests_ai/test_validators.py). Эхний 18 нь и-мэйлийн дөрвөн дүрэм, үлдсэн 14 нь нууц үгийн урт болон тэмдэгтийн хослолыг хамарна.
Анхны ажиллуулалтад унасан 7 кейс бүрийн шийдвэрийг [тайланд](../README.md) оруулав.
