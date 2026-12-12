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
  days: [
    { date: "2026-11-09", predicted_energy_kwh: 8.4, forecast_solar_energy_kwh: 7.9 },
    { date: "2026-11-10", predicted_energy_kwh: 11.2, forecast_solar_energy_kwh: 10.6 },
    { date: "2026-11-11", predicted_energy_kwh: 3.1, forecast_solar_energy_kwh: 3.6 },
    { date: "2026-11-12", predicted_energy_kwh: 6.8, forecast_solar_energy_kwh: 6.2 },
    { date: "2026-11-13", predicted_energy_kwh: 12.6, forecast_solar_energy_kwh: 11.8 },
    { date: "2026-11-14", predicted_energy_kwh: 9.4, forecast_solar_energy_kwh: 9.9 },
    { date: "2026-11-15", predicted_energy_kwh: 2.4, forecast_solar_energy_kwh: 2.8 },
  ],
};

const suggestions = [
  "Why is the lowest day so small?",
  "What does the model use?",
  "How good is this forecast?",
];

const messages = [
  {
    role: "assistant",
    text: "Ask about a day on the chart. I am not connected to the model yet, so I can only repeat the sample numbers on the left.",
  },
];

let selectedIndex = 0;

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

function selectedDay() {
  return forecast.days[selectedIndex];
}

function renderHero() {
  const day = selectedDay();
  const difference = day.predicted_energy_kwh - day.forecast_solar_energy_kwh;
  const sign = difference > 0 ? "+" : "";
  const when = selectedIndex === 0 ? "Today" : formatLong(day.date);

  siteLabel.textContent = `${forecast.location} · ${forecast.system.capacity}`;
  heroKicker.textContent = selectedIndex === 0
    ? `Today · ${formatLong(day.date)}`
    : formatLong(day.date);
  heroKwh.textContent = formatKwh(day.predicted_energy_kwh);
  heroCompare.textContent = `${when} compared with Forecast.Solar: ${formatKwh(day.forecast_solar_energy_kwh)} kWh (${sign}${formatKwh(difference)} kWh). That is another forecast, not a measured result.`;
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
    label.textContent = index === 0 ? "Today" : formatShort(day.date);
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

function assistantReply() {
  const day = selectedDay();
  return `The assistant is not connected yet. ${formatLong(day.date)} on the left is ${formatKwh(day.predicted_energy_kwh)} kWh. Forecast.Solar shows ${formatKwh(day.forecast_solar_energy_kwh)} kWh for that day.`;
}

function sendMessage(text) {
  const cleaned = text.trim();
  if (!cleaned) return;
  messages.push({ role: "user", text: cleaned });
  messages.push({ role: "assistant", text: assistantReply() });
  messageInput.value = "";
  renderTranscript();
}

composer.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(messageInput.value);
});

renderHero();
renderChart();
renderSettings();
renderSuggestions();
renderTranscript();
