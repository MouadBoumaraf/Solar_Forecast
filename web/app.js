const FORECAST_API = "http://localhost:8000";
const ASSISTANT_API = "http://localhost:8001";

// Shown only while the forecast API is unreachable.
const sampleDays = [
  { date: "2026-11-09", predicted_energy_kwh: 8.4, forecast_solar_energy_kwh: 7.9 },
  { date: "2026-11-10", predicted_energy_kwh: 11.2, forecast_solar_energy_kwh: 10.6 },
  { date: "2026-11-11", predicted_energy_kwh: 3.1, forecast_solar_energy_kwh: 3.6 },
  { date: "2026-11-12", predicted_energy_kwh: 6.8, forecast_solar_energy_kwh: 6.2 },
  { date: "2026-11-13", predicted_energy_kwh: 12.6, forecast_solar_energy_kwh: 11.8 },
  { date: "2026-11-14", predicted_energy_kwh: 9.4, forecast_solar_energy_kwh: 9.9 },
  { date: "2026-11-15", predicted_energy_kwh: 2.4, forecast_solar_energy_kwh: 2.8 },
];

const forecast = {
  location: "FH Hagenberg",
  coordinates: "48.368° N, 14.512° E",
  model: "HistGradientBoosting",
  unit: "kWh/day",
  validationMae: 2.51,
  system: {
    capacity: "5 kWp",
    tilt: "35°",
    azimuth: "South",
    losses: "14%",
  },
  days: sampleDays,
};

const suggestions = [
  "Which day is best this week?",
  "What does the model use?",
  "How good is this forecast?",
];

const messages = [
  {
    role: "assistant",
    text: "Ask about a day on the chart, for example tomorrow's forecast, or how the model works.",
  },
];

let selectedIndex = 0;
let isLive = false;
let busy = false;

const siteLabel = document.querySelector("#site-label");
const heroKicker = document.querySelector("#hero-kicker");
const heroKwh = document.querySelector("#hero-kwh");
const heroCompare = document.querySelector("#hero-compare");
const chart = document.querySelector("#chart");
const settings = document.querySelector("#settings");
const suggestionRow = document.querySelector("#suggestions");
const transcript = document.querySelector("#transcript");
const composer = document.querySelector("#composer");
const messageInput = document.querySelector("#message");
const samplePill = document.querySelector(".sample");
const statusPill = document.querySelector(".status");

function parseDay(iso) {
  return new Date(`${iso}T12:00:00`);
}

function formatLong(iso) {
  return new Intl.DateTimeFormat("en-GB", {
    weekday: "long",
    day: "numeric",
    month: "long",
  }).format(parseDay(iso));
}

function formatShort(iso) {
  const date = parseDay(iso);
  const weekday = new Intl.DateTimeFormat("en-GB", { weekday: "short" }).format(date);
  return `${weekday} ${date.getDate()}`;
}

function formatKwh(value) {
  return value.toFixed(1);
}

function isoDate(offsetDays) {
  const d = new Date();
  d.setDate(d.getDate() + offsetDays);
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

function selectedDay() {
  return forecast.days[selectedIndex];
}

function firstLabel() {
  // The API only forecasts from tomorrow onwards.
  return isLive ? "Tomorrow" : "Today";
}

// If your API returns different field names, change them here (one place).
function toDay(date, data) {
  return {
    date,
    predicted_energy_kwh: data.predicted_energy_kwh,
    forecast_solar_energy_kwh: data.forecast_solar_energy_kwh ?? null,
  };
}

async function fetchDay(date) {
  const res = await fetch(`${FORECAST_API}/forecast?date=${date}`);
  if (!res.ok) throw new Error(`${date}: HTTP ${res.status}`);
  const day = toDay(date, await res.json());
  if (typeof day.predicted_energy_kwh !== "number") throw new Error(`${date}: no predicted value`);
  return day;
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function loadForecast() {
  const dates = Array.from({ length: 7 }, (_, i) => isoDate(i + 1));
  const byDate = {};

  // First try all days at once, then retry any that failed, one at a time.
  const first = await Promise.allSettled(dates.map(fetchDay));
  first.forEach((r, i) => {
    if (r.status === "fulfilled") byDate[dates[i]] = r.value;
    else console.warn("Forecast request failed:", r.reason.message);
  });
  for (const date of dates) {
    for (let attempt = 0; attempt < 2 && !byDate[date]; attempt++) {
      await wait(800);
      try {
        byDate[date] = await fetchDay(date);
      } catch (err) {
        console.warn("Retry failed:", err.message);
      }
    }
  }

  const days = dates.map((d) => byDate[d]).filter(Boolean);
  if (days.length === 0) return false;
  forecast.days = days;
  selectedIndex = 0;
  isLive = true;
  return true;
}

async function checkAssistant() {
  try {
    const res = await fetch(`${ASSISTANT_API}/health`);
    statusPill.textContent = res.ok ? "Connected" : "Not connected";
  } catch {
    statusPill.textContent = "Not connected";
  }
}

function renderHero() {
  const day = selectedDay();
  const when = selectedIndex === 0 ? firstLabel() : formatLong(day.date);
  const hasCompare = typeof day.forecast_solar_energy_kwh === "number";

  siteLabel.textContent = `${forecast.location} · ${forecast.system.capacity}`;
  heroKicker.textContent = selectedIndex === 0
    ? `${firstLabel()} · ${formatLong(day.date)}`
    : formatLong(day.date);
  heroKwh.textContent = formatKwh(day.predicted_energy_kwh);

  if (hasCompare) {
    const difference = day.predicted_energy_kwh - day.forecast_solar_energy_kwh;
    const sign = difference > 0 ? "+" : "";
    heroCompare.textContent = `${when} compared with Forecast.Solar: ${formatKwh(day.forecast_solar_energy_kwh)} kWh (${sign}${formatKwh(difference)} kWh). That is another forecast, not a measured result.`;
  } else {
    heroCompare.textContent = `${when}: no Forecast.Solar comparison available for this day.`;
  }
}

function renderChart() {
  const peak = Math.max(...forecast.days.map((day) => day.predicted_energy_kwh));
  chart.replaceChildren();

  forecast.days.forEach((day, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "day";
    button.setAttribute("aria-pressed", String(index === selectedIndex));
    button.setAttribute("aria-label", `${formatLong(day.date)}, ${formatKwh(day.predicted_energy_kwh)} kilowatt hours`);

    const track = document.createElement("span");
    track.className = "bar-track";
    const bar = document.createElement("span");
    bar.className = "bar";
    bar.style.height = `${Math.max(8, (day.predicted_energy_kwh / peak) * 100)}%`;
    track.append(bar);

    const label = document.createElement("strong");
    label.textContent = index === 0 ? firstLabel() : formatShort(day.date);
    const value = document.createElement("small");
    value.textContent = formatKwh(day.predicted_energy_kwh);

    button.append(track, label, value);
    button.addEventListener("click", () => {
      selectedIndex = index;
      renderHero();
      renderChart();
    });
    chart.append(button);
  });
}

function renderForecast() {
  samplePill.textContent = isLive ? "Live forecast" : "Sample data";
  renderHero();
  renderChart();
}

function renderSettings() {
  const rows = [
    ["Location", forecast.location],
    ["Coordinates", forecast.coordinates],
    ["Capacity", forecast.system.capacity],
    ["Tilt", forecast.system.tilt],
    ["Azimuth", forecast.system.azimuth],
    ["Losses", forecast.system.losses],
    ["Model", forecast.model],
    ["2022 MAE", `${forecast.validationMae.toFixed(2)} kWh/day`],
  ];

  settings.replaceChildren();
  rows.forEach(([label, value]) => {
    const row = document.createElement("div");
    const term = document.createElement("dt");
    const detail = document.createElement("dd");
    term.textContent = label;
    detail.textContent = value;
    row.append(term, detail);
    settings.append(row);
  });
}

function renderSuggestions() {
  suggestionRow.replaceChildren();
  suggestions.forEach((text) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = text;
    button.addEventListener("click", () => sendMessage(text));
    suggestionRow.append(button);
  });
}

function renderTranscript() {
  transcript.replaceChildren();
  messages.forEach((message) => {
    const bubble = document.createElement("p");
    bubble.className = `bubble ${message.role}`;
    bubble.textContent = message.text;
    transcript.append(bubble);
  });
  transcript.scrollTop = transcript.scrollHeight;
}

async function sendMessage(text) {
  const cleaned = text.trim();
  if (!cleaned || busy) return;

  busy = true;
  messages.push({ role: "user", text: cleaned });
  const pending = { role: "assistant", text: "Thinking…" };
  messages.push(pending);
  messageInput.value = "";
  renderTranscript();

  try {
    const res = await fetch(`${ASSISTANT_API}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: cleaned,
        selected_date: isLive ? selectedDay().date : null,
        days: isLive
          ? forecast.days.map((d) => ({ date: d.date, kwh: d.predicted_energy_kwh }))
          : [],
      }),
    });
    if (!res.ok) throw new Error(String(res.status));
    const data = await res.json();
    pending.text = data.answer;
    statusPill.textContent = "Connected";
  } catch {
    pending.text = "I can't reach the assistant right now. Check that it is running on port 8001.";
    statusPill.textContent = "Not connected";
  }

  busy = false;
  renderTranscript();
}

composer.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(messageInput.value);
});

async function init() {
  renderSettings();
  renderSuggestions();
  renderTranscript();
  renderForecast(); // sample data first, so the page is never empty
  checkAssistant();
  if (await loadForecast()) renderForecast();
}

init();