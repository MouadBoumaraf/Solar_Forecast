// The website is served by FastAPI, so use same-origin API paths.
// This also works after deployment; do not use localhost URLs here.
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
  const date = new Date();
  date.setDate(date.getDate() + offsetDays);
  const pad = (n) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

function selectedDay() {
  return forecast.days[selectedIndex];
}

function firstLabel() {
  if (!isLive) return "Sample";
  const first = forecast.days[0].date;
  return first === isoDate(1) ? "Tomorrow" : formatShort(first);
}

function toDay(entry) {
  return {
    date: entry.date,
    predicted_energy_kwh: entry.predicted_energy_kwh,
    forecast_solar_energy_kwh: entry.forecast_solar_energy_kwh ?? null,
  };
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function fetchForecasts() {
  const response = await fetch("/forecasts?days=7");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  const days = (data.forecasts || []).map(toDay);
  if (days.length === 0 || days.some((day) => typeof day.predicted_energy_kwh !== "number")) {
    throw new Error("Unexpected forecast response");
  }
  return days;
}

async function loadForecast() {
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      forecast.days = await fetchForecasts();
      selectedIndex = 0;
      isLive = true;
      return true;
    } catch (error) {
      console.warn("Forecast request failed:", error.message);
      if (attempt < 2) await wait(800 * (attempt + 1));
    }
  }
  return false;
}

async function checkAssistant() {
  try {
    const response = await fetch("/assistant/health");
    statusPill.textContent = response.ok ? "Connected" : "Not connected";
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
    if (label === "Location") row.className = "key";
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
    const response = await fetch("/assistant/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: cleaned,
        selected_date: isLive ? selectedDay().date : null,
        days: isLive
          ? forecast.days.map((day) => ({
              date: day.date,
              kwh: day.predicted_energy_kwh,
            }))
          : [],
      }),
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    pending.text = data.answer;
    statusPill.textContent = "Connected";
  } catch (error) {
    pending.text = "I can't reach the assistant right now. Check that the assistant and its LLM service are available.";
    statusPill.textContent = "Not connected";
    console.error("Assistant request failed:", error);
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
  renderForecast();
  checkAssistant();
  if (await loadForecast()) renderForecast();
}

init();
