import { printAt, remainingAt } from "./countdown.mjs";
import schedule from "./assets/last-stub/editions.mjs";

function startClock(syncPrint) {
  const clock = document.getElementById("clock");
  const accessible = document.getElementById("clock-accessible");
  const status = document.getElementById("clock-status");
  const units = ["days", "hours", "minutes", "seconds"];
  let tick;

  function sync() {
    window.clearTimeout(tick);
    if (document.hidden) return;
    const now = Date.now();
    const remaining = remainingAt(now);
    syncPrint(now);
    const description = units.map(unit => {
      const value = remaining[unit];
      const field = document.getElementById(unit);
      const text = String(value).padStart(2, "0");
      if (field.textContent !== text) field.textContent = text;
      return `${value} ${value === 1 ? unit.slice(0, -1) : unit}`;
    }).join(", ");
    if (accessible.textContent !== description) accessible.textContent = description;
    const message = remaining.expired ? "Entry closed" : "";
    if (status.textContent !== message) status.textContent = message;
    if (!remaining.expired) tick = window.setTimeout(sync, Math.max(16, remaining.milliseconds % 1000 || 1000));
  }

  sync();
  clock.hidden = false;
  document.getElementById("clock-fallback").hidden = true;
  document.addEventListener("visibilitychange", sync);
  window.addEventListener("focus", sync);
  window.addEventListener("pageshow", sync);
  window.addEventListener("pagehide", () => window.clearTimeout(tick));
}

const dates = new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Kolkata", day: "numeric", month: "long", year: "numeric" });
const systemDates = new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Kolkata", weekday: "long", day: "numeric", month: "long" });
const periodLabel = { current: "Current print", upcoming: "First print", archive: "Archived print" };
const platforms = {
  iphone: { name: "iPhone 15 Pro", width: 1179, height: 2556 },
  android: { name: "Android 20:9", width: 1080, height: 2400 },
};

function startPreview() {
  const controls = document.getElementById("proof-controls");
  const device = document.getElementById("device");
  const image = document.getElementById("proof-image");
  const status = document.getElementById("preview-status");
  const applied = { edition: "05", palette: "day", platform: "iphone" };
  let requested = { ...applied };
  let requestNumber = 0;
  const buttons = [...controls.querySelectorAll(".edition, .pair button")];
  const followButton = document.getElementById("follow-print");
  let live;
  let following = true;

  function showSeriesState() {
    const onLive = applied.edition === live.edition;
    document.getElementById("edition-state").textContent = onLive ? periodLabel[live.period] : "Previewing";
    const returningWithFocus = document.activeElement === followButton;
    followButton.hidden = onLive && following;
    const returnLabel = { current: "Show current print", archive: "Show final print", upcoming: "Show first print" };
    followButton.textContent = onLive && !following ? "Follow countdown" : returnLabel[live.period];
    for (const button of buttons) {
      if (button.dataset.edition === live.edition && live.period === "current") button.setAttribute("aria-current", "date");
      else button.removeAttribute("aria-current");
    }
    if (returningWithFocus && followButton.hidden) {
      buttons.find(button => button.dataset.edition === live.edition).focus({ preventScroll: true });
    }
  }

  async function select(key, value) {
    requested = { ...requested, [key]: value };
    const next = requested;
    const number = ++requestNumber;
    const stem = `last-stub-${next.edition}-${next.palette}-${next.platform}`;
    const source = `assets/last-stub/previews/${stem}.webp`;
    const preload = new Image();
    preload.src = source;
    try {
      await preload.decode();
    } catch {
      if (number !== requestNumber) return;
      requested = { ...applied };
      status.classList.remove("sr-only");
      status.textContent = "The new print could not load. Select it again to retry.";
      showSeriesState();
      return;
    }
    if (number !== requestNumber) return;
    Object.assign(applied, next);
    const edition = schedule.find(item => item.days === Number(next.edition));
    const platform = platforms[next.platform];
    const snapshot = new Date(edition.snapshot);
    const action = `${edition.action} · ${edition.action_date.replace("NOV", "Nov")}`;
    image.width = platform.width;
    image.height = platform.height;
    image.src = source;
    image.alt = `${edition.days}-day print. ${edition.days} dated ${edition.days === 1 ? "tab remains" : "tabs remain"}, including the orange Submit tab. Entry closes November 24 at 13:29 IST. ${action}.`;
    device.dataset.platform = next.platform;
    device.dataset.stock = next.palette;
    device.querySelector(".system-date").textContent = systemDates.format(snapshot);
    document.getElementById("proof-caption").textContent = `${platform.name} · simulated lock screen`;
    document.getElementById("edition-date").textContent = dates.format(snapshot);
    document.getElementById("edition-action").textContent = action;
    document.getElementById("download").href = `assets/last-stub/exports/${stem}.png`;
    document.getElementById("file-info").textContent = `PNG · ${platform.width} × ${platform.height} px`;
    for (const button of buttons) {
      const [setting] = Object.keys(button.dataset);
      button.setAttribute("aria-pressed", String(next[setting] === button.dataset[setting]));
    }
    status.classList.add("sr-only");
    status.textContent = `${edition.days}-day print, ${next.palette} stock, ${platform.name}. ${action}.`;
    showSeriesState();
  }

  for (const button of buttons) {
    const [key] = Object.keys(button.dataset);
    button.addEventListener("click", () => {
      if (key === "edition") following = button.dataset.edition === live.edition;
      select(key, button.dataset[key]);
    });
  }
  followButton.addEventListener("click", () => {
    following = true;
    select("edition", live.edition);
  });
  const editionPicker = document.getElementById("edition-picker");
  const mobileEditions = document.getElementById("mobile-editions");
  const narrow = window.matchMedia("(max-width: 47rem)");
  function positionEditions() {
    const destination = narrow.matches ? mobileEditions : controls;
    if (editionPicker.parentElement === destination) return;
    const focused = document.activeElement;
    destination.prepend(editionPicker);
    if (editionPicker.contains(focused)) focused.focus();
  }
  positionEditions();
  narrow.addEventListener("change", positionEditions);
  const notifications = document.getElementById("notifications");
  notifications.addEventListener("click", () => {
    const on = device.dataset.notifications !== "on";
    device.dataset.notifications = on ? "on" : "off";
    notifications.setAttribute("aria-pressed", String(on));
  });
  controls.hidden = false;
  function syncPrint(now) {
    const next = printAt(now);
    if (live?.edition === next.edition && live.period === next.period) return;
    live = next;
    showSeriesState();
    if (following && requested.edition !== live.edition) select("edition", live.edition);
  }
  syncPrint(Date.now());
  return syncPrint;
}

startClock(startPreview());
