const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const { readFile, readdir } = require('node:fs/promises');
const { createServer } = require('node:http');
const { extname, join, resolve } = require('node:path');
const { chromium, webkit } = require('playwright');
const { AxeBuilder } = require('@axe-core/playwright');

const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.jpg': 'image/jpeg',
  '.png': 'image/png',
  '.ttf': 'font/ttf',
  '.txt': 'text/plain; charset=utf-8',
};
const CLOSE = Date.parse('2026-11-24T07:59:00Z');
const TARGET = Date.parse('2026-11-23T12:30:00Z');
const PNG = 'overprint-iphone-15-pro.png';
const WALLPAPER_SHA = '7a6bd4ac24eb179c83f639bd4594d5dbc4b01d2a97c6478598e1b6c1792be5fe';

async function serve(folder) {
  const files = new Map();
  for (const filename of await readdir(folder)) {
    files.set('/' + filename, await readFile(join(folder, filename)));
  }
  const server = createServer((req, res) => {
    const path = req.url === '/' ? '/index.html' : req.url;
    if (!files.has(path)) { res.writeHead(404).end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[extname(path)] });
    res.end(files.get(path));
  });
  await new Promise((ready, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', ready);
  });
  return [server, 'http://127.0.0.1:' + server.address().port + '/'];
}

async function assertAssets(page, origin) {
  const file = await page.request.get(origin + PNG);
  assert.equal(file.status(), 200);
  assert.match(file.headers()['content-type'], /^image\/png/);
  const hash = createHash('sha256').update(await file.body()).digest('hex');
  assert.equal(hash, WALLPAPER_SHA, 'browser received the approved native PNG');
  const proof = await page.request.get(origin + 'overprint-iphone-simulations.jpg');
  assert.equal(proof.status(), 200);
}

async function runEngine(name, engine, origin, artifacts) {
  const browser = await engine.launch();
  const failures = [];
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
    const page = await context.newPage();
    page.setDefaultTimeout(12_000);
    page.on('pageerror', error => failures.push(error.message));
    page.on('response', res => { if (res.status() >= 400) failures.push(res.url() + ' ' + res.status()); });
    await page.clock.setFixedTime(new Date(TARGET));
    assert.equal((await page.goto(origin)).status(), 200);
    assert.equal(await page.locator('#countdown').textContent(), '0d 19h 29m 00s');
    assert.equal(await page.getByRole('heading', { level: 1 }).innerText(), 'Overprint');
    assert.equal(await page.locator('.deadlines time').count(), 2);
    assert.equal(await page.locator('.workback li').count(), 3);
    await page.locator('.artwork img').evaluate(img => img.decode());
    await page.evaluate(() => document.fonts.ready);
    assert.equal(await page.evaluate(() => document.fonts.check('750 2rem Syne')), true);
    await assertAssets(page, origin);

    const primary = page.getByRole('link', { name: 'Download wallpaper' });
    if (name === 'WebKit') {
      // Safari's Tab-to-links behavior depends on the host preference.
      await primary.focus();
    } else {
      await page.keyboard.press('Tab');
    }
    assert.equal(await page.evaluate(() => document.activeElement.textContent), 'Download wallpaper');
    const axe = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
    assert.deepEqual(axe.violations.map(issue => issue.id), [], name + ' WCAG axe audit');
    if (artifacts && name === 'Chromium') {
      await page.screenshot({ path: join(artifacts, 'entry-desktop.png'), fullPage: true });
    }

    for (const width of [393, 320]) {
      await page.setViewportSize({ width, height: 852 });
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'horizontal overflow');
    }
    await page.addStyleTag({ content: 'html { font-size: 200%; }' });
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), '200% text overflow');
    await page.locator('style').last().evaluate(node => node.remove());
    if (artifacts && name === 'WebKit') {
      await page.setViewportSize({ width: 393, height: 852 });
      await page.screenshot({ path: join(artifacts, 'entry-iphone-width.png'), fullPage: true });
    }

    const expiry = await browser.newPage();
    await expiry.clock.install({ time: new Date(CLOSE - 10_000) });
    await expiry.clock.pauseAt(new Date(CLOSE - 1000));
    await expiry.goto(origin);
    assert.equal(await expiry.locator('#countdown').textContent(), '0d 00h 00m 01s');
    await expiry.clock.runFor(1000);
    assert.equal(await expiry.locator('#countdown').textContent(), 'Entries closed');
    await expiry.clock.fastForward(60_000);
    assert.equal(await expiry.locator('#countdown').textContent(), 'Entries closed');
    assert.deepEqual(failures, []);

    const fallback = await browser.newPage({ javaScriptEnabled: false, viewport: { width: 393, height: 852 } });
    await fallback.goto(origin);
    assert.equal(await fallback.locator('.clock').isVisible(), false);
    assert.match(await fallback.locator('.deadlines').innerText(), /24 Nov 2026 · 13:29 IST/);
    assert.match(await fallback.locator('.deadlines').innerText(), /23 Nov 2026 · 18:00 IST/);
    const download = fallback.getByRole('link', { name: 'Download wallpaper' });
    assert.equal(await download.getAttribute('href'), PNG);
    await Promise.all([fallback.waitForURL(origin + PNG), download.press('Enter')]);
    console.log(name + ': download, 320/393/1440 px, 200% text, keyboard, axe, countdown and no-JS fallback passed.');
  } finally {
    await browser.close();
  }
}

async function main() {
  const [, , folder, artifacts] = process.argv;
  const [server, url] = await serve(resolve(folder));
  try {
    await runEngine('Chromium', chromium, url, artifacts);
    await runEngine('WebKit', webkit, url, artifacts);
  } finally {
    server.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
