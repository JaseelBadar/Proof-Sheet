import { remainingAt } from "./countdown.mjs";

function startClock() {
  const clock = document.getElementById("clock");
  const accessible = document.getElementById("clock-accessible");
  const status = document.getElementById("clock-status");
  const units = ["days", "hours", "minutes", "seconds"];
  let tick;

  function sync() {
    window.clearTimeout(tick);
    if (document.hidden) return;
    const remaining = remainingAt(Date.now());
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

const editions = {
  "01": { name: "One-day", weekday: "Monday", date: "23 November", action: "Submit the entry by 18:00 IST.", tabs: "One tab remains for November 23." },
  "05": { name: "Five-day", weekday: "Thursday", date: "19 November", action: "Test on iPhone by November 20.", tabs: "Five tabs remain, dated November 19 to 23." },
};
const platforms = {
  iphone: { name: "iPhone 15 Pro", width: 1179, height: 2556 },
  android: { name: "Android 20:9", width: 1080, height: 2400 },
};

function startPreview() {
  const controls = document.getElementById("proof-controls");
  const device = document.getElementById("device");
  const image = document.getElementById("proof-image");
  const status = document.getElementById("preview-status");
  const applied = { edition: "01", palette: "day", platform: "iphone" };
  let requested = { ...applied };
  let requestNumber = 0;
  const buttons = [...controls.querySelectorAll("fieldset button")];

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
      return;
    }
    if (number !== requestNumber) return;
    Object.assign(applied, next);
    const edition = editions[next.edition];
    const platform = platforms[next.platform];
    image.width = platform.width;
    image.height = platform.height;
    image.src = source;
    image.alt = `${edition.name} print. ${edition.tabs} Entry closes November 24 at 13:29 IST. ${edition.action}`;
    device.dataset.platform = next.platform;
    device.dataset.stock = next.palette;
    device.querySelector(".system-date").textContent = `${edition.weekday}, ${edition.date}`;
    document.getElementById("proof-caption").textContent = `${platform.name} · simulated lock screen`;
    document.getElementById("edition-date").textContent = `${edition.date} 2026`;
    document.getElementById("edition-action").textContent = edition.action;
    document.getElementById("download").href = `assets/last-stub/exports/${stem}.png`;
    document.getElementById("file-info").textContent = `PNG · ${platform.width} × ${platform.height} px`;
    for (const button of buttons) {
      const [setting] = Object.keys(button.dataset);
      button.setAttribute("aria-pressed", String(next[setting] === button.dataset[setting]));
    }
    status.classList.add("sr-only");
    status.textContent = `${edition.name} print, ${next.palette} stock, ${platform.name}. ${edition.action}`;
  }

  for (const button of buttons) {
    const [key] = Object.keys(button.dataset);
    button.addEventListener("click", () => select(key, button.dataset[key]));
  }
  const editionPicker = document.getElementById("edition-picker");
  const mobileEditions = document.getElementById("mobile-editions");
  const narrow = window.matchMedia("(max-width: 47rem)");
  function positionEditions() {
    if (narrow.matches) mobileEditions.append(editionPicker);
    else controls.prepend(editionPicker);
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
}

startClock();
startPreview();
