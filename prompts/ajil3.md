# 3. Алга болсон товчны локаторыг сэргээх туршилт

2026-12-17. Хүсэлт бүрийн төгсгөлд [demo-v2.html](../demo-v2.html)-ийн доорх эхийг бүтнээр нь залгасан.

```html
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
```

## Qwen2.5-0.5B-Instruct, эхний оролдлого

```text
A Playwright test uses page.locator('#loginBtn').click(). That id has disappeared. Given the following new HTML, output exactly one replacement Playwright CSS locator for the same submit button. Explain your confidence with two short reasons based solely on the HTML.
```

### Хариултын гол хэсэг

> This locator selects an element with the ID `loginBtn`. However, since the ID of the login button has changed from `loginBtn` to `submitBtn`, we need to use a different selector.
>
> The new HTML structure includes a form with a submit button inside it. To locate this submit button correctly, we should use the `:submit` pseudo-class and the corresponding selector:

260 токены хязгаарт загвар HTML-ийг давтан бичиж эхэлсэн тул хариулт тасарсан.
`submitBtn` гэсэн ID эхэд байхгүй.

## Qwen2.5-0.5B-Instruct, нөхцөлийг нарийвчилсан оролдлого

```text
The HTML below has no button ID. Choose a single CSS selector to replace #loginBtn. Only use the actual button tag and its type attribute. Output only ONE line of TypeScript with page.locator('...') followed by one sentence explaining why. Do not reproduce the HTML.
```

### Хариулт

`#loginBtn` is already selected because it's an `input` element with the `type="submit"` attribute. The selector `#loginBtn` will match any input element that contains the text "loginBtn". This ensures that the button with this ID is selected for styling purposes.

ID-гүй `button` элементийг хуучин ID-тай `input` гэж тайлбарласан.
[DOM шалгалтаар](../tests_pw/login.spec.ts) хоёр ID хоёулаа байхгүйг нягтална.

## OpenAI Codex (GPT-6)

```text
Энд өгсөн demo-v2.html-д #loginBtn ажиллахгүй байна. Шинэ CSS локатор санал болго.
Товчийг бусад үйлдлээс ямар шинжээр ялгаснаа тайлбарла. Зөвхөн харагдаж буй DOM-д үндэслэ.
```

### Санал

```ts
page.locator('form.auth-form > button[type="submit"]')
```

`auth-form` маягт доторх шууд хүүхэд элементүүдээс илгээх товчийг сонгоно.
Одоогийн DOM-д ийм товч ганц бөгөөд «Нэвтрэх» гэсэн нэртэй байна.
Хэрэв товчийг өөр саванд оруулбал шууд хүүхэд гэсэн нөхцөл хүчингүй болно.
Итгэлцлийг товчны тоо, үүрэг, илгээлтийг тестээр шалгаж үнэлнэ.
