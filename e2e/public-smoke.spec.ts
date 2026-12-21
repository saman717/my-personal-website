import { test, expect } from '@playwright/test';

test.describe('Public Pages Smoke & Regression', () => {
  test('Persian about page loads without hardcoded +15', async ({ page }) => {
    const res = await page.goto('/fa/about');
    expect(res?.status()).toBe(200);
    await expect(page.locator('body')).not.toContainText('+۱۵');
    await expect(page.locator('body')).not.toContainText('+15');
  });

  test('English about page loads without hardcoded +15', async ({ page }) => {
    const res = await page.goto('/en/about');
    expect(res?.status()).toBe(200);
    await expect(page.locator('body')).not.toContainText('+15');
  });

  test('Portfolio page renders successfully', async ({ page }) => {
    const res = await page.goto('/en/portfolio');
    expect(res?.status()).toBe(200);
  });
});