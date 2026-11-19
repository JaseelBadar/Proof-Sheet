export const DEADLINE = Date.parse("2026-11-24T07:59:00Z");
export const SUBMISSION_TARGET = Date.parse("2026-11-23T12:30:00Z");

const SECOND = 1000;
const DAY = 86_400 * SECOND;

export function printAt(now) {
  const left = DEADLINE - now;
  const days = Math.max(1, Math.min(5, Math.ceil(left / DAY)));
  const period = left <= 0 ? "archive" : left > 5 * DAY ? "upcoming" : "current";
  return { edition: String(days).padStart(2, "0"), period };
}

export function remainingAt(now) {
  const milliseconds = Math.max(0, DEADLINE - now);
  const total = Math.ceil(milliseconds / SECOND);

  return {
    milliseconds,
    expired: milliseconds === 0,
    days: Math.floor(total / 86_400),
    hours: Math.floor(total / 3600) % 24,
    minutes: Math.floor(total / 60) % 60,
    seconds: total % 60,
    ink: Math.min(1, milliseconds / (5 * DAY)),
  };
}
