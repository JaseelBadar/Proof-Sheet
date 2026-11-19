import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdir, readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { DEADLINE } from "../public/countdown.mjs";

const require = createRequire(import.meta.url);
const { chromium, webkit } = require("playwright");
const { AxeBuilder } = require("@axe-core/playwright");
const url = process.env.PROOF_SHEET_URL ?? "http://127.0.0.1:4173";
const evidence = process.env.PROOF_SHEET_EVIDENCE ?? "site/test-evidence";
const day = 86_400_000;
const hashes = new Map((await readFile(new URL("../assets.sha256", import.meta.url), "utf8"))
  .trim().split("\n").map(line => line.trim().split(/\s+/).reverse()));
await mkdir(evidence, { recursive: true });

async function loaded(page) {
  assert.equal((await page.goto(url)).status(), 200);
  await page.locator("#proof-image").evaluate(image => image.decode());
  await page.evaluate(() => document.fonts.ready);
}

async function select(page, key, value) {
  const control = page.locator(`button[data-${key}="${value}"]`);
  await control.click();
  await page.waitForFunction(el => el.getAttribute("aria-pressed") === "true", await control.elementHandle());
}

async function checkDownload(page, link, width, height) {
  const path = await link.getAttribute("href");
  const [download] = await Promise.all([page.waitForEvent("download"), link.click()]);
  assert.equal(download.suggestedFilename(), path.split("/").at(-1));
  const file = await readFile(await download.path());
  assert.equal(createHash("sha256").update(file).digest("hex"), hashes.get(path));
  assert.equal(file.readUInt32BE(16), width);
  assert.equal(file.readUInt32BE(20), height);
}

async function checkLayout(page, width) {
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width, "page fits viewport");
  assert.ok(await page.locator("#proof-image").evaluate(el => el.getBoundingClientRect().width > 185));
  assert.ok(await page.evaluate(() => document.fonts.check('700 1em "Barlow Condensed"')));
  assert.ok(await page.locator("#clock").evaluate(clock => {
    const box = clock.getBoundingClientRect();
    return box.height > 0 && box.top >= 0 && box.bottom <= window.innerHeight;
  }), "live countdown is visible on the opening screen");
}

async function checkFit(page, platform) {
  // Fit the preview as a centered cover image at common device ratios and crop scales.
  const failures = await page.locator(".glass").evaluate((screen, platform) => {
    const image = screen.querySelector("img");
    const ratio = image.naturalHeight / image.naturalWidth;
    const android = platform === "android";
    const top = android ? 266 : 250;
    const base = android ? 2400 / 1080 : 2556 / 1179;
    const errors = [];
    for (const aspect of android ? [19.5 / 9, 20 / 9, 21 / 9] : [base]) {
      screen.style.height = `${screen.clientWidth * aspect}px`;
      image.style.height = "100%";
      image.style.objectFit = "cover";
      const frame = screen.getBoundingClientRect();
      const native = [...screen.querySelectorAll(".system-clock,.cutout,.notification,.shortcuts,.home-line")]
        .map(el => el.getBoundingClientRect()).filter(r => r.height > 0);
      for (const zoom of [1, 1.04]) {
        image.style.transform = `scale(${zoom})`;
        const drawnWidth = Math.max(frame.width, frame.height / ratio) * zoom;
        const x = unit => frame.left + frame.width / 2 + (unit / 393 - .5) * drawnWidth;
        const y = unit => frame.top + frame.height / 2 + (unit / 393 - base / 2) * drawnWidth;
        const clear = native.every(r => r.bottom <= y(top) || r.top >= y(top + 286));
        if (!clear || x(24) <= frame.left || x(371) >= frame.right) errors.push({ aspect, zoom });
      }
    }
    screen.style.removeProperty("height");
    for (const property of ["height", "object-fit", "transform"]) image.style.removeProperty(property);
    return errors;
  }, platform);
  assert.deepEqual(failures, [], `native overlays and crop clear the printed ticket on ${platform}`);
}

async function audit(page) {
  const { violations } = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa"]).analyze();
  assert.deepEqual(violations.map(v => [v.id, v.nodes.map(n => n.target)]), []);
}

async function checkPrints(page) {
  for (const platform of ["android", "iphone"]) {
    await select(page, "platform", platform);
    for (const edition of ["05", "04", "03", "02", "01"]) {
      await select(page, "edition", edition);
      for (const palette of ["night", "day"]) {
        await select(page, "palette", palette);
        const stem = `last-stub-${edition}-${palette}-${platform}`;
        assert.ok((await page.locator("#proof-image").getAttribute("src")).endsWith(stem + ".webp"));
        const link = page.locator("#download");
        assert.ok((await link.getAttribute("href")).endsWith(stem + ".png"));
        await checkFit(page, platform);
        await checkDownload(page, link, platform === "iphone" ? 1179 : 1080, platform === "iphone" ? 2556 : 2400);
      }
    }
  }
  for (const link of await page.locator("#originals a[download]").all()) await checkDownload(page, link, 1179, 2556);
}

const browser = await chromium.launch();
try {
  for (const [width, height] of [[320,700], [393,852], [768,1024], [1024,768], [1440,900], [1920,1080]]) {
    const context = await browser.newContext({ viewport: { width, height }, colorScheme: "light", timezoneId: "America/Los_Angeles" });
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
    page.on("response", res => { if (!res.ok() && res.status() !== 304) errors.push(res.url()); });
    await page.clock.setFixedTime(new Date(DEADLINE - 5 * day));
    await loaded(page);
    await checkLayout(page, width);
    await checkFit(page, "iphone");
    assert.equal(await page.locator("#days").textContent(), "05");
    if (width === 393 || width === 1440) {
      await page.screenshot({ path: `${evidence}/${width}-opening-print.png` });
      await page.keyboard.press("Tab");
      assert.equal(await page.evaluate(() => document.activeElement.textContent), "Skip to main content");
      // Reach the edition with keyboard navigation through the real document order.
      for (let i = 0; i < 10 && !(await page.locator("[data-edition='05']").evaluate(el => el === document.activeElement)); i++)
        await page.keyboard.press("Tab");
      assert.ok(await page.locator("[data-edition='05']").evaluate(el => el === document.activeElement && getComputedStyle(el).outlineStyle === "solid"));
      await page.keyboard.press("Enter");
      await page.waitForFunction(() => document.getElementById("download").href.includes("-05-"));
      await page.locator("#notifications").click();
      await checkFit(page, "iphone");
      await page.screenshot({ path: `${evidence}/${width}-five-days.png`, fullPage: true });
      await select(page, "edition", "01");
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({ path: `${evidence}/${width}-one-day.png` });
    }
    if (width === 393) {
      await checkPrints(page);
      await page.emulateMedia({ colorScheme: "dark", reducedMotion: "reduce" });
      await select(page, "platform", "android");
      await select(page, "palette", "night");
      await page.evaluate(() => window.scrollTo(0, 0));
      assert.equal(await page.locator(".toggle-track").evaluate(el => getComputedStyle(el, "::after").transitionDuration), "0s");
      await page.screenshot({ path: `${evidence}/393-android-night.png`, fullPage: true });
      await audit(page);
      await page.clock.setFixedTime(new Date(DEADLINE));
      await page.evaluate(() => window.dispatchEvent(new Event("pageshow")));
      assert.equal(await page.locator("#clock-status").textContent(), "Entry closed");
      assert.equal(await page.locator("#clock-accessible").textContent(), "0 days, 0 hours, 0 minutes, 0 seconds");
      await checkDownload(page, page.locator("#download"), 1080, 2400);
      await page.clock.setFixedTime(new Date(DEADLINE - 1000));
      await page.evaluate(() => window.dispatchEvent(new Event("focus")));
      assert.equal(await page.locator("#seconds").textContent(), "01");
      assert.equal(await page.locator("#clock-status").textContent(), "");
    }
    if (width === 1440) {
      await audit(page);
      const fresh = await browser.newPage();
      await loaded(fresh);
      const bytes = await fresh.evaluate(() => [...performance.getEntriesByType("navigation"), ...performance.getEntriesByType("resource")]
        .reduce((total, item) => total + item.encodedBodySize, 0));
      assert.ok(bytes > 0 && bytes < 550_000, `first load was ${bytes} bytes`);
      await fresh.close();
      console.log(`First load ${bytes} bytes. Desktop light and mobile dark axe audits passed.`);
    }
    assert.deepEqual(errors, []);
    await context.close();
    console.log(`Chromium ${width} × ${height} passed.`);
  }

  const noJs = await browser.newPage({ javaScriptEnabled: false, viewport: { width: 393, height: 852 } });
  await loaded(noJs);
  assert.ok(await noJs.locator("#clock-fallback").isVisible());
  assert.ok(await noJs.locator("#clock").isHidden());
  assert.ok(await noJs.locator("#proof-controls").isHidden());
  assert.ok(await noJs.getByText("24 Nov 2026 · 13:29 IST").isVisible());
  assert.ok(await noJs.getByText("23 Nov 2026 · 18:00 IST").isVisible());
  await checkDownload(noJs, noJs.locator("#download"), 1179, 2556);
  await noJs.close();

  const live = await browser.newPage();
  await live.clock.install({ time: new Date(DEADLINE - 15_000) });
  await live.clock.pauseAt(new Date(DEADLINE - 1900));
  await loaded(live);
  assert.equal(await live.locator("#seconds").textContent(), "02");
  await live.clock.runFor(1000);
  assert.equal(await live.locator("#seconds").textContent(), "01");
  await live.clock.runFor(1000);
  assert.equal(await live.locator("#clock-status").textContent(), "Entry closed");
  console.log("JavaScript-disabled and exact cutoff checks passed.");

  const daily = await browser.newPage({ timezoneId: "Pacific/Honolulu" });
  const boundary = DEADLINE - 4 * day;
  await daily.clock.install({ time: new Date(boundary - 20_000) });
  await daily.clock.pauseAt(new Date(boundary - 1000));
  await loaded(daily);
  await daily.clock.runFor(1000);
  await daily.waitForFunction(() => document.getElementById("download").href.includes("-04-"));
  assert.equal(await daily.locator("#edition-date").textContent(), "20 November 2026");
  await select(daily, "edition", "02");
  await daily.clock.fastForward(day);
  assert.ok((await daily.locator("#download").getAttribute("href")).includes("-02-"));
  assert.equal(await daily.locator("#edition-state").textContent(), "Previewing");
  await daily.locator("#follow-print").click();
  await daily.waitForFunction(() => document.getElementById("download").href.includes("-03-"));
  assert.equal(await daily.locator("#edition-action").textContent(), "Verify project link · 22 Nov");
  await daily.clock.fastForward(3 * day);
  await daily.waitForFunction(() => document.getElementById("edition-state").textContent === "Archived print");
  assert.ok((await daily.locator("#download").getAttribute("href")).includes("-01-"));
  console.log("Daily rollover, pinned selection, resuming the current print and archive passed.");

  const keyboard = await browser.newPage({ viewport: { width: 393, height: 852 } });
  await keyboard.clock.setFixedTime(new Date(DEADLINE - 5 * day));
  await loaded(keyboard);
  const earlier = keyboard.locator("[data-edition='05']");
  const later = keyboard.locator("[data-edition='01']");
  await later.focus();
  await keyboard.keyboard.press("Enter");
  const follow = keyboard.locator("#follow-print");
  await follow.waitFor();
  await follow.focus();
  await keyboard.keyboard.press("Enter");
  await follow.waitFor({ state: "hidden" });
  assert.ok(await earlier.evaluate(el => el === document.activeElement));
  await keyboard.setViewportSize({ width: 768, height: 852 });
  await keyboard.locator("#proof-controls #edition-picker").waitFor();
  assert.ok(await earlier.evaluate(el => el === document.activeElement));
  await keyboard.setViewportSize({ width: 320, height: 700 });
  await keyboard.locator("#mobile-editions #edition-picker").waitFor();
  assert.ok(await earlier.evaluate(el => el === document.activeElement));
  await keyboard.addStyleTag({ content: ":root { font-size: 32px; }" });
  assert.equal(await keyboard.evaluate(() => document.documentElement.scrollWidth), 320);
  await keyboard.close();
  console.log("Keyboard focus and narrow layout with enlarged text passed.");

  const race = await browser.newPage();
  await race.clock.setFixedTime(new Date(DEADLINE - 5 * day));
  await loaded(race);
  let release;
  const hold = new Promise(resolve => { release = resolve; });
  await race.route("**/last-stub-04-day-iphone.webp", async route => { await hold; await route.continue(); });
  await race.locator("[data-edition='04']").click();
  await select(race, "palette", "night");
  release();
  await race.waitForLoadState("networkidle");
  assert.ok((await race.locator("#download").getAttribute("href")).endsWith("04-night-iphone.png"));
  await race.route("**/last-stub-04-night-android.webp", route => route.abort());
  await race.locator("button[data-platform='android']").click();
  await race.getByText("The new print could not load.", { exact: false }).waitFor();
  assert.equal(await race.locator("#device").getAttribute("data-platform"), "iphone");
  await race.unroute("**/last-stub-04-night-android.webp");
  await select(race, "platform", "android");
  console.log("Concurrent selection, failed preview and retry passed.");
} finally {
  await browser.close();
}

const safari = await webkit.launch();
try {
  const page = await safari.newPage({ viewport: { width: 393, height: 852 }, timezoneId: "Asia/Kolkata" });
  await page.clock.setFixedTime(new Date(DEADLINE - day));
  await loaded(page);
  await checkLayout(page, 393);
  assert.equal(await page.locator("#days").textContent(), "01");
  await page.locator("#notifications").click();
  await checkPrints(page);
  console.log("WebKit at 393 × 852 passed every print and download.");
} finally {
  await safari.close();
}
