import { remainingAt } from "./countdown.mjs";

const clock = document.querySelector(".clock");
const readout = document.querySelector("#countdown");

function showRemaining() {
  const { expired, days, hours, minutes, seconds } = remainingAt(Date.now());
  if (expired) {
    readout.textContent = "Entries closed";
    return;
  }
  const [hh, mm, ss] = [hours, minutes, seconds].map((part) => String(part).padStart(2, "0"));
  readout.textContent = `${days}d ${hh}h ${mm}m ${ss}s`;
}

showRemaining();
clock.hidden = false;
setInterval(showRemaining, 250);
document.addEventListener("visibilitychange", showRemaining);
