import assert from "node:assert/strict";
import { test } from "node:test";
import { DEADLINE, SUBMISSION_TARGET, printAt, remainingAt } from "../public/countdown.mjs";

const SECOND = 1_000;
const DAY = 86_400 * SECOND;

test("each dated print starts at 13:29 IST and remains available in the archive", () => {
  assert.deepEqual(printAt(DEADLINE - 5 * DAY - 1), { edition: "05", period: "upcoming" });
  for (let days = 5; days >= 1; days--) {
    const start = DEADLINE - days * DAY;
    const expected = { edition: String(days).padStart(2, "0"), period: "current" };
    assert.deepEqual(printAt(start), expected);
    assert.deepEqual(printAt(start + DAY - 1), expected);
  }
  assert.deepEqual(printAt(DEADLINE), { edition: "01", period: "archive" });
  assert.deepEqual(printAt(DEADLINE + 7 * DAY), { edition: "01", period: "archive" });
});

test("deadline and submission target are fixed UTC instants", () => {
  assert.equal(new Date(DEADLINE).toISOString(), "2026-11-24T07:59:00.000Z");
  assert.equal(new Date(SUBMISSION_TARGET).toISOString(), "2026-11-23T12:30:00.000Z");
  assert.equal(DEADLINE - SUBMISSION_TARGET, (19 * 3600 + 29 * 60) * SECOND);
});

test("seconds, minutes, hours and days roll over", () => {
  const partsAt = (ms) => {
    const { days, hours, minutes, seconds } = remainingAt(DEADLINE - ms);
    return [days, hours, minutes, seconds];
  };

  const cases = [
    [DAY + SECOND, [1, 0, 0, 1]],
    [DAY, [1, 0, 0, 0]],
    [DAY - SECOND, [0, 23, 59, 59]],
    [3600 * SECOND, [0, 1, 0, 0]],
    [3599 * SECOND, [0, 0, 59, 59]],
    [60 * SECOND, [0, 0, 1, 0]],
    [59 * SECOND, [0, 0, 0, 59]],
    [1, [0, 0, 0, 1]],
  ];
  for (const [remaining, expected] of cases) assert.deepEqual(partsAt(remaining), expected);
});

test("countdown expires at the exact instant and clamps after it", () => {
  assert.equal(remainingAt(DEADLINE - 1).expired, false);
  const closed = { milliseconds: 0, expired: true, days: 0, hours: 0, minutes: 0, seconds: 0, ink: 0 };
  assert.deepEqual(remainingAt(DEADLINE), closed);
  assert.deepEqual(remainingAt(DEADLINE + DAY), closed);
});

test("ink covers five equal divisions and stays within the band", () => {
  assert.equal(remainingAt(DEADLINE - 10 * DAY).ink, 1);
  assert.equal(remainingAt(DEADLINE - 5 * DAY).ink, 1);
  assert.equal(remainingAt(DEADLINE - DAY).ink, 0.2);
  assert.equal(remainingAt(DEADLINE - DAY / 2).ink, 0.1);
  assert.equal(remainingAt(DEADLINE).ink, 0);
});

test("recalculation handles elapsed time and a clock set backward", () => {
  const first = remainingAt(DEADLINE - DAY);
  assert.equal(remainingAt(DEADLINE - 500).seconds, 1);
  assert.deepEqual(remainingAt(DEADLINE - DAY), first);
});
