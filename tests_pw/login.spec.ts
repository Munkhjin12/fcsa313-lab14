import { expect, test, type Locator, type Page } from '@playwright/test';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const v1 = 'demo-v1.html';
const v2 = 'demo-v2.html';
const chosenDemo = process.env.DEMO;
const demos = chosenDemo ? [chosenDemo] : [v1, v2];
const replacement = 'form.auth-form > button[type="submit"]';

async function openDemo(page: Page, file: string) {
  if (file !== v1 && file !== v2) throw new Error(`Unknown DEMO: ${file}`);
  const html = path.resolve(__dirname, '..', file);
  await page.goto(pathToFileURL(html).href);
}

// Check the browser's native submit event. The local demos have no backend.
async function checkSubmission(page: Page, submit: Locator) {
  await expect(submit).toHaveCount(1);
  await expect(submit).toHaveAccessibleName('Нэвтрэх');
  await expect(submit).toHaveAttribute('type', 'submit');

  // Store the submitter on the form, keeping the test on the same local file.
  const loginForm = page.locator('form').filter({ has: page.locator('input[type=password]') });
  await loginForm.evaluate(form => {
    form.addEventListener('submit', event => {
      event.preventDefault();
      const target = (event as SubmitEvent).submitter;
      form.setAttribute('data-clicked', target?.textContent?.trim() ?? '');
    }, { once: true });
  });
  await submit.click();
  await expect(loginForm).toHaveAttribute('data-clicked', 'Нэвтрэх');
}

for (const file of demos) {
  test.describe(file, () => {
    test.beforeEach(async ({ page }) => openDemo(page, file));

    if (file === v1) {
      test('анхны id локатор', async ({ page }) => {
        await checkSubmission(page, page.locator('#loginBtn'));
      });
    }

    if (file === v2) {
      test('self-healing — маягтын илгээх товч', async ({ page }) => {
        await expect(page.locator('#loginBtn, #submitBtn')).toHaveCount(0);
        await checkSubmission(page, page.locator(replacement));
      });
    }

    test('семантик — үүрэг ба хүртээмжийн нэр', async ({ page }) => {
      await checkSubmission(page, page.getByRole('button', { name: 'Нэвтрэх' }));
    });
  });
}

// The original failing click can be replayed without checking out an old commit.
if (process.env.REPLAY_BROKEN === '1') {
  test('хуучин id-г v2 дээр давтах', async ({ page }) => {
    await openDemo(page, v2);
    await page.locator('#loginBtn').click();
  });
}
