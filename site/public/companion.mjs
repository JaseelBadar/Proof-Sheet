import { remainingAt } from "./countdown.mjs";

function startClock() {
  const clock = document.getElementById("clock");
  const fallback = document.getElementById("clock-fallback");
  const clockStatus = document.getElementById("clock-status");
  const accessible = document.getElementById("clock-accessible");
  const band = document.getElementById("live-ink");
  const fill = document.getElementById("ink-fill");
  const units = ["days", "hours", "minutes", "seconds"];
  const fields = units.map((unit) => document.getElementById(unit));
  let tick;

  function render(animate) {
    const remaining = remainingAt(Date.now());
    units.forEach((unit, index) => {
      const value = String(remaining[unit]).padStart(2, "0");
      if (fields[index].textContent !== value) fields[index].textContent = value;
    });

    const clockText = units.map((unit) => {
      const value = remaining[unit];
      return `${value} ${value === 1 ? unit.slice(0, -1) : unit}`;
    }).join(", ");
    if (accessible.textContent !== clockText) accessible.textContent = clockText;

    band.classList.toggle("is-live", animate);
    band.classList.toggle("is-closed", remaining.expired);
    fill.style.transform = `scaleX(${remaining.ink})`;
    const status = remaining.expired ? "Entry closed" : "";
    if (clockStatus.textContent !== status) clockStatus.textContent = status;

    if (document.hidden) return;
    const toBoundary = remaining.milliseconds % 1000 || 1000;
    const delay = remaining.expired ? 15_000 : Math.max(16, toBoundary);
    tick = window.setTimeout(() => render(true), delay);
  }

  function sync() {
    window.clearTimeout(tick);
    if (!document.hidden) render(false);
  }

  render(false);
  clock.hidden = false;
  band.hidden = false;
  fallback.hidden = true;
  document.addEventListener("visibilitychange", sync);
  window.addEventListener("focus", sync);
  window.addEventListener("pageshow", sync);
  window.addEventListener("pagehide", () => window.clearTimeout(tick));
}

function startPreview() {
  const controls = document.getElementById("proof-controls");
  const image = document.getElementById("proof-image");
  const caption = document.getElementById("proof-caption");
  const status = document.getElementById("preview-status");
  const buttons = [...controls.querySelectorAll("[data-edition]")];

  const editions = {
    five: {
      file: "Proof_Sheet_05_Days_iPhone_Preview.png",
      label: "Five-day edition",
      alt: "Five-day Proof Sheet lock screen. The red ink fills all five divisions. Next action is to test on iPhone by November 20.",
    },
    one: {
      file: "Proof_Sheet_01_Day_iPhone_Preview.png",
      label: "One-day edition",
      alt: "One-day Proof Sheet lock screen. One of five ink divisions is red. Next action is to submit the entry by 18:00 IST.",
    },
  };

  let selected = "five";
  let request = 0;
  buttons.forEach((button) => button.addEventListener("click", () => {
    const key = button.dataset.edition;
    const edition = editions[key];
    const token = ++request;

    if (key === selected) {
      status.textContent = "";
      return;
    }

    const source = `assets/previews/${edition.file}`;
    const nextImage = new Image();
    nextImage.onload = () => {
      if (token !== request) return;
      image.src = source;
      image.alt = edition.alt;
      caption.textContent = `iPhone 15 Pro simulation · ${edition.label}`;
      buttons.forEach((control) => control.setAttribute("aria-pressed", String(control === button)));
      selected = key;
      status.textContent = `${edition.label} preview displayed.`;
    };
    nextImage.onerror = () => {
      if (token === request) status.textContent = "The preview could not load. The original PNG is still available below.";
    };
    nextImage.src = source;
  }));

  controls.hidden = false;
}

startClock();
startPreview();
