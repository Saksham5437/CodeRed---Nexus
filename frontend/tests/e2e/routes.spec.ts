import { expect, test } from '@playwright/test';

test.describe('Application Route Boundaries & Auth Protection', () => {
  test('serves landing and auth routes, and protects app/admin routes when unauthenticated', async ({
    page,
  }) => {
    await page.goto('/');
    await expect(page.getByText('Complex systems. Connected intelligence.')).toBeAttached();

    await page.goto('/login');
    await expect(page.getByRole('heading', { name: 'Welcome back.' })).toBeVisible();

    await page.goto('/register');
    await expect(
      page.getByRole('heading', { name: 'Create your workspace access.' }),
    ).toBeVisible();

    await page.goto('/forgot-password');
    await expect(page.getByRole('heading', { name: 'Recover access.' })).toBeVisible();

    await page.goto('/reset-password');
    await expect(page.getByTestId('reset-missing-token')).toBeVisible();

    await page.goto('/verify-email');
    await expect(page.getByRole('heading', { name: 'Verify your address.' })).toBeVisible();

    await page.goto('/app/explorer');
    await expect(page).toHaveURL(/\/login$/);

    await page.goto('/admin/monitoring');
    await expect(page).toHaveURL(/\/login$/);
  });
});
