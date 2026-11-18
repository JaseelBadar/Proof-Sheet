import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdir, readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { DEADLINE } from "../public/countdown.mjs";

const require = createRequire(import.meta.url);
const { chromium, webkit } = require("playwright");
const { AxeBuilder } = require("@axe-core/playwright");

const url = new URL(process.env.PROOF_SHEET_URL ?? "http://127.0.0.1:4173");
const evidence = process.env.PROOF_SHEET_EVIDENCE ?? "site/test-evidence";
const day = 86_400_000;
const hashes = new Map(
  (await readFile(new URL("../assets.sha256", import.meta.url), "utf8"))
    .trim().split("\n").map((line) => line.split(/\s+/).reverse()),
);
const viewports = [
  [320, 700],
  [393, 852],
  [768, 1024],
  [1024, 768],
  [1440, 900],
  [1920, 1080],
];

await mkdir(evidence, { recursive: true });

async function loaded(page) {
  const response = await page.goto(url.href);
  assert.equal(response?.status(), 200);
  await page.locator("#proof-image").evaluate((image) => image.decode());
  await page.evaluate(() => document.fonts.ready);
}

function watchErrors(page) {
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (entry) => {
    if (entry.type() === "error") errors.push(entry.text());
  });
  page.on("response", (response) => {
    if (!response.ok() && response.status() !== 304) errors.push(`${response.status()} ${response.url()}`);
  });
  return errors;
}

async function checkWidths(page, viewport) {
  const layout = await page.evaluate(() => {
    const heading = document.querySelector("h1");
    const line = document.createRange();
    line.selectNodeContents(heading);

    return {
      documentWidth: document.documentElement.scrollWidth,
      headingLines: line.getClientRects().length,
      proofWidth: document.querySelector("#proof-image").getBoundingClientRect().width,
      fontLoaded: [...document.fonts].some((face) => face.family === "Newsreader" && face.status === "loaded"),
    };
  });

  assert.equal(layout.documentWidth, viewport.width, "page fits viewport width");
  assert.equal(layout.headingLines, 1, "title stays on one line");
  assert.ok(layout.proofWidth > 185, "phone proof remains prominent");
  assert.equal(layout.fontLoaded, true, "approved display font loaded");
}

async function checkDownloads(page) {
  for (const name of ["Proof_Sheet_05_Days.png", "Proof_Sheet_01_Day.png"]) {
    const path = `assets/wallpapers/${name}`;
    const [download] = await Promise.all([
      page.waitForEvent("download"),
      page.locator(`a[href="${path}"]`).click(),
    ]);

    assert.equal(download.suggestedFilename(), name);
    const result = await readFile(await download.path());
    assert.equal(createHash("sha256").update(result).digest("hex"), hashes.get(path));
    assert.equal(result.readUInt32BE(16), 1179);
    assert.equal(result.readUInt32BE(20), 2556);
  }
}

const chrome = await chromium.launch();
try {
  for (const [width, height] of viewports) {
    const viewport = { width, height };
    const context = await chrome.newContext({ viewport, timezoneId: "America/Los_Angeles" });
    const page = await context.newPage();
    const errors = watchErrors(page);
    await page.clock.setFixedTime(new Date(DEADLINE - 5 * day));
    await loaded(page);
    await checkWidths(page, viewport);
    assert.equal(await page.locator("#days").textContent(), "05");
    assert.equal(await page.locator("#ink-fill").evaluate((el) => el.style.transform), "scaleX(1)");

    if (width === 393 || width === 1440) {
      await page.screenshot({ path: `${evidence}/${width}-five-days.png`, fullPage: true });
    }

    if (width === 393) {
      await page.keyboard.press("Tab");
      assert.equal(await page.evaluate(() => document.activeElement.textContent), "Skip to main content");
      await page.keyboard.press("Tab");
      await page.keyboard.press("Tab");
      await page.keyboard.press("Tab");
      const one = page.getByRole("button", { name: "One day" });
      assert.equal(await one.evaluate((element) => element === document.activeElement), true);
      assert.equal(await one.evaluate((element) => getComputedStyle(element).outlineStyle), "solid");
      await page.keyboard.press("Enter");
      await page.waitForFunction(() => document.getElementById("proof-caption").textContent.includes("One-day"));
      assert.equal(await one.getAttribute("aria-pressed"), "true");
      await page.locator("#proof-image").evaluate((image) => image.decode());
      await page.clock.setFixedTime(new Date(DEADLINE - day));
      await page.evaluate(() => window.dispatchEvent(new Event("pageshow")));
      assert.equal(await page.locator("#days").textContent(), "01");
      assert.equal(await page.locator("#ink-fill").evaluate((el) => el.style.transform), "scaleX(0.2)");
      await page.screenshot({ path: `${evidence}/393-one-day.png`, fullPage: true });

      await page.emulateMedia({ reducedMotion: "reduce" });
      await page.waitForFunction(() => document.getElementById("live-ink").classList.contains("is-live"));
      assert.equal(await page.locator("#ink-fill").evaluate((fill) => getComputedStyle(fill).transitionDuration), "0s");
      await checkDownloads(page);

      await page.clock.setFixedTime(new Date(DEADLINE));
      await page.evaluate(() => document.dispatchEvent(new Event("visibilitychange")));
      assert.equal(await page.locator("#clock-status").textContent(), "Entry closed");
      assert.equal(await page.locator("#clock-accessible").textContent(), "0 days, 0 hours, 0 minutes, 0 seconds");
      assert.equal(await page.locator("#live-ink").evaluate((el) => el.classList.contains("is-closed")), true);
      await checkDownloads(page);
      await page.clock.setFixedTime(new Date(DEADLINE - 1000));
      await page.evaluate(() => window.dispatchEvent(new Event("focus")));
      assert.equal(await page.locator("#seconds").textContent(), "01");
      assert.equal(await page.locator("#clock-status").textContent(), "");
    }

    if (width === 1440) {
      const { violations } = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa"]).analyze();
      assert.deepEqual(violations.map(({ id, nodes }) => [id, nodes.map((node) => node.target)]), []);
      const weightPage = await chrome.newPage({ viewport });
      await loaded(weightPage);
      const weight = await weightPage.evaluate(() => performance.getEntriesByType("resource").reduce(
        (bytes, resource) => bytes + resource.encodedBodySize,
        performance.getEntriesByType("navigation")[0]?.encodedBodySize ?? 0,
      ));
      await weightPage.close();
      assert.ok(weight > 1_000_000 && weight < 1_850_000, `initial page resources weigh ${weight} bytes`);
      console.log(`Chromium first-load size: ${weight} bytes; no axe WCAG A/AA violations.`);
    }

    assert.deepEqual(errors, []);
    await context.close();
    console.log(`Chromium ${width} × ${height} passed.`);
  }

  const noJs = await chrome.newPage({ javaScriptEnabled: false, viewport: { width: 393, height: 852 } });
  await loaded(noJs);
  assert.equal(await noJs.locator("#clock").isVisible(), false);
  assert.equal(await noJs.locator("#clock-fallback").isVisible(), true);
  assert.equal(await noJs.getByText("24 Nov 2026 · 13:29 IST").isVisible(), true);
  assert.equal(await noJs.getByText("23 Nov 2026 · 18:00 IST").isVisible(), true);
  assert.equal(await noJs.locator('a[download]').count(), 2);
  await noJs.close();
  console.log("Chromium JavaScript-disabled fallback passed.");

  const live = await chrome.newPage({ timezoneId: "Asia/Kolkata" });
  await live.clock.install({ time: new Date(DEADLINE - 15_000) });
  await live.clock.pauseAt(new Date(DEADLINE - 1900));
  await loaded(live);
  assert.equal(await live.locator("#seconds").textContent(), "02");
  await live.clock.runFor(1000);
  assert.equal(await live.locator("#seconds").textContent(), "01");
  await live.clock.runFor(1000);
  assert.equal(await live.locator("#clock-status").textContent(), "Entry closed");
  console.log("Chromium active timer rollover and exact expiry passed.");
} finally {
  await chrome.close();
}

const safari = await webkit.launch();
try {
  const page = await safari.newPage({ viewport: { width: 393, height: 852 }, timezoneId: "Asia/Kolkata" });
  const errors = watchErrors(page);
  await page.clock.setFixedTime(new Date(DEADLINE - day));
  await loaded(page);
  await checkWidths(page, { width: 393 });
  assert.equal(await page.locator("#days").textContent(), "01");
  await page.getByRole("button", { name: "One day" }).click();
  await page.waitForFunction(() => document.getElementById("proof-caption").textContent.includes("One-day"));
  await checkDownloads(page);
  assert.deepEqual(errors, []);
  console.log("Playwright WebKit 393 × 852 layout, clock, preview and downloads passed.");
} finally {
  await safari.close();
}
