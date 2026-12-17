import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

if (!process.env.DEMO || process.env.DEMO === 'demo-v2.html') {
  test('v2 дээр товчийг нэг div дотор шилжүүлэх туршилт', async ({ page }) => {
    await page.goto(pathToFileURL(path.resolve(__dirname, '..', 'demo-v2.html')).href);
    const css = page.locator('form.auth-form > button[type="submit"]');
    const named = page.getByRole('button', { name: 'Нэвтрэх' });
    await expect(css).toHaveCount(1);
    await expect(named).toHaveCount(1);
    // Only the browser's in-memory DOM changes. The original HTML stays intact.
    await css.evaluate(button => {
      const container = document.createElement('div');
      button.replaceWith(container);
      container.appendChild(button);
    });
    await expect(css).toHaveCount(0);
    await expect(named).toHaveCount(1);
    await named.click({ trial: true });
  });
}
