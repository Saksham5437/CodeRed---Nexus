import { expect, test } from '@playwright/test';

test.describe('Phase 03 — Authentication Pages E2E Verification', () => {
  test('renders login, register, forgot-password, reset-password, and verify-email cleanly with zero overflow or console errors', async ({
    page,
  }) => {
    const consoleErrors: string[] = [];
    const pageErrors: string[] = [];

    page.on('console', (msg) => {
      if (msg.type() === 'error') {
        consoleErrors.push(msg.text());
      }
    });
    page.on('pageerror', (err) => {
      pageErrors.push(err.message);
    });

    await page.setViewportSize({ width: 1440, height: 900 });

    // Login page interactions
    await page.goto('/login');
    await expect(page.getByRole('heading', { name: 'Welcome back.' })).toBeVisible();
    await page.getByRole('button', { name: 'Sign in' }).click();
    await expect(page.getByText('Enter a valid email address.')).toBeVisible();
    await page.getByRole('button', { name: 'Show password' }).click();
    await expect(page.getByLabel('Password', { exact: true })).toHaveAttribute('type', 'text');

    // Register page password strength & validation
    await page.getByRole('link', { name: 'Create an account' }).click();
    await expect(page).toHaveURL(/\/register$/);
    await page.getByLabel('Password', { exact: true }).fill('StrongPass!2026');
    await expect(page.getByTestId('password-strength-label')).toHaveText('Strong');

    // Forgot & Reset & Verify routes
    await page.goto('/forgot-password');
    await expect(page.getByRole('heading', { name: 'Recover access.' })).toBeVisible();

    await page.goto('/reset-password?token=demo-token-1234567890');
    await expect(page.getByRole('heading', { name: 'Reset password' })).toBeVisible();

    await page.goto('/verify-email');
    await expect(page.getByRole('heading', { name: 'Verify your address.' })).toBeVisible();

    // Mobile responsive overflow check on /login and /register
    await page.setViewportSize({ width: 390, height: 844 });
    for (const path of ['/login', '/register', '/forgot-password']) {
      await page.goto(path);
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth,
      );
      expect(overflow).toBe(false);
    }

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });
});
