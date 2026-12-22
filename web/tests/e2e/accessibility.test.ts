import { test, expect } from '@playwright/test';

test.describe('Accessibility and Responsive Design', () => {
  test.beforeEach(async ({ page }) => {
    page.on('console', msg => {
      if (msg.type() === 'error') {
        console.log(`Console Error: ${msg.text()}`);
      }
    });
    page.on('pageerror', exception => {
      console.log(`Uncaught Exception: ${exception.message}`);
    });
    page.on('requestfailed', request => {
      console.log(`Request Failed: ${request.url()} - ${request.failure()?.errorText}`);
    });
  });

  test('keyboard navigation and visible focus', async ({ page }) => {
    const pName = `Focus Test - ${Date.now()}`;
    await page.goto('/');

    // Check visible focus on project creation input
    const input = page.getByLabel('Project Name');
    await input.focus();

    await input.fill(pName);
    await page.keyboard.press('Tab');

    const submitBtn = page.getByRole('button', { name: 'Create Project' });
    await expect(submitBtn).toBeFocused();

    await submitBtn.click();

    await page.keyboard.press('Tab');
    const projectBtn = page.getByRole('button', { name: pName });
    await projectBtn.focus();
    await expect(projectBtn).toBeFocused();

    await page.keyboard.press('Enter');
    await expect(page.getByText('No actions yet for this project.')).toBeVisible();

    // Take screenshot for focus visibility review
    await page.screenshot({ path: 'test-results/focus-visibility.png' });
  });

  test('mobile responsiveness and horizontal overflow at 320px', async ({ page }) => {
    const pName = `Mobile - ${Date.now()}`;
    await page.setViewportSize({ width: 320, height: 600 });
    await page.goto('/');

    await page.getByLabel('Project Name').fill(pName);
    await page.getByRole('button', { name: 'Create Project' }).click();
    await page.getByRole('button', { name: pName }).click();

    // Create an action to see full content
    await page.getByLabel('Action Title').fill('Mobile Action with long title that should not cause overflow');
    await page.getByRole('button', { name: 'Save Action' }).click();

    // Check for horizontal overflow
    const overflow = await page.evaluate(() => {
      return document.documentElement.scrollWidth > document.documentElement.clientWidth;
    });
    expect(overflow).toBe(false);

    // Take screenshot for mobile UI review
    await page.screenshot({ path: 'test-results/mobile-320px.png', fullPage: true });
  });

  test('desktop UI review', async ({ page }) => {
    const pName = `Desktop - ${Date.now()}`;
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto('/');

    // Setup some data
    await page.getByLabel('Project Name').fill(pName);
    await page.getByRole('button', { name: 'Create Project' }).click();
    await page.getByRole('button', { name: pName }).click();
    await page.getByLabel('Action Title').fill('Action 1');
    await page.getByRole('button', { name: 'Save Action' }).click();

    await page.screenshot({ path: 'test-results/desktop-1280px.png', fullPage: true });
  });
});
