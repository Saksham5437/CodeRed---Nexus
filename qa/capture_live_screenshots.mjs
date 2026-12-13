import { chromium } from 'file:///D:/new_ps/frontend/node_modules/@playwright/test/index.mjs';
import { mkdirSync } from 'node:fs';
import { resolve } from 'node:path';

const FRONTEND_URL = process.env.FRONTEND_URL || 'http://127.0.0.1:5174';
const QA_EMAIL = process.env.QA_EMAIL;
const QA_PASS = process.env.QA_PASS;
const OUT_DIR = resolve('d:/new_ps/qa/screenshots');
mkdirSync(OUT_DIR, { recursive: true });

if (!QA_EMAIL || !QA_PASS) {
  throw new Error('QA_EMAIL and QA_PASS must be provided');
}

const consoleErrors = [];
const pageErrors = [];

const browser = await chromium.launch({ channel: 'chrome', headless: true });
const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const page = await context.newPage();

page.on('console', (msg) => {
  if (msg.type() === 'error') consoleErrors.push(msg.text());
});
page.on('pageerror', (err) => pageErrors.push(err.message));

// 1. Landing page
await page.goto(`${FRONTEND_URL}/`, { waitUntil: 'networkidle' });
await page.screenshot({ path: resolve(OUT_DIR, '01_landing.png') });

// 2. Real Login via UI
await page.goto(`${FRONTEND_URL}/login`, { waitUntil: 'networkidle' });
await page.getByLabel(/email/i).fill(QA_EMAIL);
await page.locator('input[type="password"]').fill(QA_PASS);
await page.getByRole('button', { name: /sign in/i }).click();
await page.waitForURL('**/app', { timeout: 15000 });
await page.waitForTimeout(800);
await page.screenshot({ path: resolve(OUT_DIR, '02_dashboard.png') });

// 3. Knowledge Graph Explorer (live Neo4j Retail Commerce graph)
await page.goto(`${FRONTEND_URL}/app/explorer`, { waitUntil: 'networkidle' });
await page.waitForSelector('[data-testid="cytoscape-canvas"]', { timeout: 15000 });
await page.waitForTimeout(1500);
await page.screenshot({ path: resolve(OUT_DIR, '03_explorer_retail.png') });

// 4. Data Ingestion workspace
await page.goto(`${FRONTEND_URL}/app/ingestion`, { waitUntil: 'networkidle' });
await page.waitForTimeout(800);
await page.screenshot({ path: resolve(OUT_DIR, '04_ingestion.png') });

// 5. Impact Analysis workspace
await page.goto(`${FRONTEND_URL}/app/impact-analysis`, { waitUntil: 'networkidle' });
await page.waitForTimeout(800);
await page.screenshot({ path: resolve(OUT_DIR, '05_impact_analysis.png') });

// 6. AI Assistant workspace
await page.goto(`${FRONTEND_URL}/app/assistant`, { waitUntil: 'networkidle' });
await page.waitForTimeout(800);
await page.screenshot({ path: resolve(OUT_DIR, '06_assistant.png') });

// 7. Mobile viewport (390x844) Explorer overflow check
await page.setViewportSize({ width: 390, height: 844 });
await page.goto(`${FRONTEND_URL}/app/explorer`, { waitUntil: 'networkidle' });
await page.waitForTimeout(1000);
const mobileOverflow = await page.evaluate(
  () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
);
await page.screenshot({ path: resolve(OUT_DIR, '07_mobile_explorer.png') });

await browser.close();
console.log(JSON.stringify({ mobileOverflow, consoleErrors, pageErrors }, null, 2));
