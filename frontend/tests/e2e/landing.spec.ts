import { expect, test } from '@playwright/test';

test.describe('Phase 02 — Public Landing Page E2E Verification', () => {
  test('desktop: scroll portal, wordmark split, card deck drag/keyboard, graph preview, links, and zero console errors', async ({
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
    await page.goto('/');

    // 1. Initial closed portal state at y = 0
    const leftPanel = page.getByTestId('portal-panel-left');
    const rightPanel = page.getByTestId('portal-panel-right');
    await expect(leftPanel).toBeVisible();
    await expect(rightPanel).toBeVisible();

    const initialMetrics = await page.evaluate(() => {
      const lp = document.querySelector('[data-testid="portal-panel-left"]')!;
      const rp = document.querySelector('[data-testid="portal-panel-right"]')!;
      const wm = document.querySelector('[data-testid="portal-wordmark"]')!;
      const wml = document.querySelector('[data-testid="portal-wordmark-left"]')!;
      const wmr = document.querySelector('[data-testid="portal-wordmark-right"]')!;
      return {
        leftX: lp.getBoundingClientRect().x,
        rightX: rp.getBoundingClientRect().x,
        wmTransform: getComputedStyle(wm).transform,
        wmlX: wml.getBoundingClientRect().x,
        wmrX: wmr.getBoundingClientRect().x,
        overflow: document.documentElement.scrollWidth > window.innerWidth,
      };
    });

    expect(initialMetrics.overflow).toBe(false);
    expect(Math.abs(initialMetrics.leftX)).toBeLessThan(2);
    expect(initialMetrics.rightX).toBeGreaterThan(700);

    // 2. Scroll down through the portal hero -> panels open, wordmark scales & splits, hero copy reveals
    await page.evaluate(() => window.scrollTo(0, 1250));
    await page.waitForTimeout(250);

    const openMetrics = await page.evaluate(() => {
      const lp = document.querySelector('[data-testid="portal-panel-left"]')!;
      const rp = document.querySelector('[data-testid="portal-panel-right"]')!;
      const wm = document.querySelector('[data-testid="portal-wordmark"]')!;
      const wml = document.querySelector('[data-testid="portal-wordmark-left"]')!;
      const wmr = document.querySelector('[data-testid="portal-wordmark-right"]')!;
      const copy = document.querySelector('[data-testid="portal-hero-copy"]')!;
      return {
        leftX: lp.getBoundingClientRect().x,
        rightX: rp.getBoundingClientRect().x,
        wmTransform: getComputedStyle(wm).transform,
        wmlX: wml.getBoundingClientRect().x,
        wmrX: wmr.getBoundingClientRect().x,
        copyOpacity: Number(getComputedStyle(copy).opacity),
      };
    });

    expect(openMetrics.leftX).toBeLessThan(-400);
    expect(openMetrics.rightX).toBeGreaterThan(1100);
    expect(openMetrics.wmlX).toBeLessThan(initialMetrics.wmlX);
    expect(openMetrics.wmrX).toBeGreaterThan(initialMetrics.wmrX);
    expect(openMetrics.wmTransform).not.toBe(initialMetrics.wmTransform);
    expect(openMetrics.copyOpacity).toBeGreaterThan(0.9);

    // 3. Scroll back up -> portal naturally reverses to closed state
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(250);

    const reversedLeftX = await leftPanel.evaluate((el) => el.getBoundingClientRect().x);
    expect(Math.abs(reversedLeftX)).toBeLessThan(5);

    // 4. Verify images loaded properly
    const brokenImages = await page.evaluate(() =>
      Array.from(document.querySelectorAll('img')).filter(
        (img) => !img.complete || img.naturalWidth === 0,
      ).length,
    );
    expect(brokenImages).toBe(0);

    // 5. Verify navbar links and anchor navigation to Capabilities
    const nav = page.getByRole('navigation', { name: 'Primary landing navigation' });
    await expect(nav.getByRole('link', { name: 'Platform' })).toHaveAttribute('href', '#platform');
    await expect(nav.getByRole('link', { name: 'Capabilities' })).toHaveAttribute(
      'href',
      '#capabilities',
    );
    await expect(nav.getByRole('link', { name: 'Architecture' })).toHaveAttribute(
      'href',
      '#architecture',
    );
    await expect(nav.getByRole('link', { name: 'About' })).toHaveAttribute('href', '#about');
    await expect(nav.getByRole('link', { name: 'Get Started' })).toHaveAttribute(
      'href',
      '/register',
    );

    await nav.getByRole('link', { name: 'Capabilities' }).click();
    await page.waitForTimeout(450);

    // 6. Verify ThrowableDeck pointer drag throw & keyboard navigation
    const deckCounter = page.getByTestId('deck-counter');
    await expect(deckCounter).toHaveText('01 / 04');

    const topCard = page.getByTestId('deck-card-01');
    const cardBox = await topCard.boundingBox();
    expect(cardBox).not.toBeNull();

    const startX = cardBox!.x + cardBox!.width / 2;
    const startY = cardBox!.y + cardBox!.height / 2;
    await page.mouse.move(startX, startY);
    await page.mouse.down();
    await page.mouse.move(startX + 160, startY, { steps: 10 });
    await page.mouse.up();
    await page.waitForTimeout(350);

    await expect(deckCounter).toHaveText('02 / 04');

    const deckRegion = page.getByTestId('throwable-deck');
    await deckRegion.focus();
    await page.keyboard.press('ArrowLeft');
    await expect(deckCounter).toHaveText('01 / 04');
    await page.keyboard.press('ArrowRight');
    await page.waitForTimeout(300);
    await expect(deckCounter).toHaveText('02 / 04');

    // 7. Verify KnowledgeGraphPreview interaction
    await page.getByRole('button', { name: 'Inspect PAYMENT_MODULE (Service)' }).click();
    await expect(page.getByTestId('graph-node-inspector')).toContainText('PAYMENT_MODULE');
    await page.getByRole('button', { name: 'Upstream' }).click();

    // 8. Verify CTA destination (/app/explorer is RBAC-protected and redirects unauthenticated users to /login)
    await page.getByRole('link', { name: 'Explore Full Knowledge Graph' }).click();
    await expect(page).toHaveURL(/\/login$/);
    await expect(page.getByRole('heading', { name: 'Welcome back.' })).toBeVisible();

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });

  test('respects prefers-reduced-motion with finished hero state immediately visible', async ({
    page,
  }) => {
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto('/');

    await expect(page.getByTestId('portal-panels')).toHaveCount(0);
    await expect(page.getByTestId('portal-hero-copy')).toBeVisible();
    const copyOpacity = await page
      .getByTestId('portal-hero-copy')
      .evaluate((el) => Number(getComputedStyle(el).opacity));
    expect(copyOpacity).toBe(1);
  });

  test('tablet and mobile viewports: zero horizontal overflow, mobile menu, and touch deck', async ({
    browser,
  }) => {
    // Tablet check
    const tabletContext = await browser.newContext({
      viewport: { width: 768, height: 1024 },
    });
    const tabletPage = await tabletContext.newPage();
    await tabletPage.goto('/');
    const tabletOverflow = await tabletPage.evaluate(
      () => document.documentElement.scrollWidth > window.innerWidth,
    );
    expect(tabletOverflow).toBe(false);
    await tabletContext.close();

    // Mobile touch check
    const mobileContext = await browser.newContext({
      viewport: { width: 390, height: 844 },
      hasTouch: true,
    });
    const mobilePage = await mobileContext.newPage();
    await mobilePage.goto('/');

    const mobileOverflow = await mobilePage.evaluate(
      () => document.documentElement.scrollWidth > window.innerWidth,
    );
    expect(mobileOverflow).toBe(false);

    // Open and verify mobile menu
    await mobilePage.getByRole('button', { name: 'Open navigation menu' }).click();
    const mobileMenu = mobilePage.locator('#landing-mobile-menu');
    await expect(mobileMenu).toBeVisible();
    await expect(mobileMenu.getByRole('link', { name: 'Capabilities' })).toBeVisible();
    await mobileMenu.getByRole('link', { name: 'Capabilities' }).click();
    await expect(mobileMenu).toHaveCount(0);

    // Verify touch-action: pan-y on top deck card and tap/next button interactivity
    const touchAction = await mobilePage
      .getByTestId('deck-card-01')
      .evaluate((el) => getComputedStyle(el).touchAction);
    expect(touchAction).toBe('pan-y');

    await mobilePage.getByTestId('deck-next').click();
    await mobilePage.waitForTimeout(300);
    await expect(mobilePage.getByTestId('deck-counter')).toHaveText('02 / 04');

    const overflowAfterScroll = await mobilePage.evaluate(
      () => document.documentElement.scrollWidth > window.innerWidth,
    );
    expect(overflowAfterScroll).toBe(false);

    await mobileContext.close();
  });
});
