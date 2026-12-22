"use strict";

const theme = document.querySelector("#theme");
const themes = ["system", "light", "dark"];
try {
  const previous = localStorage.getItem("ai-engineering-activity-theme");
  if (themes.includes(previous)) theme.value = previous;
} catch { /* Storage can be unavailable; the current setting still works. */ }
document.documentElement.dataset.theme = theme.value;
theme.addEventListener("change", () => {
  document.documentElement.dataset.theme = theme.value;
  try {
    localStorage.setItem("ai-engineering-activity-theme", theme.value);
  } catch { /* The setting applies for this visit. */ }
});

const dayMs = 86_400_000;
const shortDate = new Intl.DateTimeFormat("en", {dateStyle: "medium", timeZone: "UTC"});
const fullDate = new Intl.DateTimeFormat("en", {dateStyle: "full", timeZone: "UTC"});
const shortMonth = new Intl.DateTimeFormat("en", {month: "short", timeZone: "UTC"});
const number = new Intl.NumberFormat("en");
const count = value => Number.isSafeInteger(value) && value >= 0;

function dateOf(value) {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return NaN;
  const date = Date.parse(value + "T00:00:00Z");
  if (!Number.isFinite(date) || new Date(date).toISOString().slice(0, 10) !== value) return NaN;
  return date;
}

function validate(data) {
  if (data?.schema_version !== 1 || data.timezone !== "Asia/Dhaka" ||
      (typeof data.sharing_enabled !== "boolean") || !Array.isArray(data.days) ||
      data.days.length !== 365 || !Array.isArray(data.modules)) throw new Error("Invalid dashboard data");
  const first = dateOf(data.days[0]?.date);
  const final = dateOf(data.as_of);
  if (!Number.isFinite(first) || final !== first + 364 * dayMs ||
      !data.days.every((entry, index) => dateOf(entry?.date) === first + index * dayMs &&
        (count(entry.count) || (!data.sharing_enabled && entry.count === null))) ||
      !data.modules.every(module => typeof module?.id === "string" &&
        typeof module.title === "string" && count(module.total) &&
        (module.completed === null || (count(module.completed) && module.completed <= module.total)))) {
    throw new Error("Invalid dashboard entries");
  }
  return data;
}

function draw(data) {
  const setText = (id, value) => { document.querySelector("#" + id).textContent = value; };
  const sharing = data.sharing_enabled;
  setText("status", sharing
    ? "Showing approved GitHub learning commits. Not all learning is recorded here."
    : "Learning activity hasn’t been published. Blank cells don’t mean no learning took place.");
  const chart = document.querySelector(".chart");
  const grid = document.querySelector("#heatmap");
  const months = document.querySelector("#months");
  const detail = document.querySelector("#date-detail");
  const firstDate = dateOf(data.days[0].date);
  const offset = new Date(firstDate).getUTCDay();
  chart.style.setProperty("--weeks", Math.ceil((offset + 365) / 7));
  setText("date-range",
    shortDate.format(firstDate) + " to " + shortDate.format(dateOf(data.as_of)) + " · Asia/Dhaka");
  if (sharing) {
    setText("activity-total", number.format(data.days.reduce((sum, entry) => sum + entry.count, 0)));
    setText("active-days", number.format(data.days.filter(entry => entry.count > 0).length));
  }

  const cells = [];
  let selected = -1;
  let lastMonth = null;
  let lastLabelColumn = -3;
  const lastColumn = Math.floor((offset + 364) / 7) + 1;
  function select(index, focus = false) {
    if (selected >= 0) {
      cells[selected].tabIndex = -1;
      cells[selected].setAttribute("aria-pressed", "false");
    }
    selected = index;
    const cell = cells[index];
    cell.tabIndex = 0;
    cell.setAttribute("aria-pressed", "true");
    detail.textContent = cell.getAttribute("aria-label");
    if (focus) cell.focus();
  }
  data.days.forEach((entry, index) => {
    const position = index + offset;
    const col = Math.floor(position / 7) + 1;
    const date = dateOf(entry.date);
    const month = entry.date.slice(0, 7);
    if (month !== lastMonth && col >= lastLabelColumn + 3 && col <= lastColumn - 1) {
      const label = document.createElement("span");
      label.style.gridColumn = col;
      label.textContent = shortMonth.format(date);
      months.append(label);
      lastLabelColumn = col;
      lastMonth = month;
    }
    const item = document.createElement("button");
    item.type = "button";
    item.className = "day";
    item.dataset.level = sharing ? Math.min(4, entry.count) : "hidden";
    item.style.gridColumn = col;
    item.style.gridRow = position % 7 + 1;
    const quantity = sharing ? number.format(entry.count) + (entry.count === 1 ? " activity" : " activities")
      : "Activity not published";
    const description = fullDate.format(date) + ": " + quantity;
    item.setAttribute("aria-label", description);
    item.setAttribute("aria-pressed", "false");
    item.title = description;
    item.tabIndex = -1;
    item.addEventListener("click", () => select(index));
    item.addEventListener("focus", () => select(index));
    item.addEventListener("keydown", event => {
      const step = {ArrowLeft: -7, ArrowRight: 7, ArrowUp: -1, ArrowDown: 1}[event.key];
      let next;
      if (step !== undefined) next = index + step;
      else if (event.key === "Home") next = 0;
      else if (event.key === "End") next = cells.length - 1;
      else return;
      event.preventDefault();
      select(Math.min(cells.length - 1, Math.max(0, next)), true);
    });
    grid.append(item);
    cells.push(item);
  });
  select(cells.length - 1);
  // Keep today in view on narrow screens without scrolling the whole page.
  const scroll = grid.closest(".heatmap-scroll");
  scroll.scrollLeft = scroll.scrollWidth;
  const modules = document.querySelector("#modules");
  if (data.modules.every(module => module.completed === null)) {
    setText("progress-description", "Module progress hasn’t been published.");
  } else if (data.modules.every(module => module.completed !== null)) {
    setText("topic-total", number.format(data.modules.reduce((sum, module) => sum + module.completed, 0)));
  }
  for (const module of data.modules) {
    const item = document.createElement("li");
    item.className = "module";
    const summary = document.createElement("div");
    summary.className = "module-summary";
    const title = document.createElement("span");
    title.className = "module-title";
    title.textContent = module.title;
    const label = document.createElement("span");
    label.className = "module-count";
    const publicCount = module.completed;
    label.textContent = publicCount === null ? "Progress not published" :
      number.format(publicCount) + " / " + number.format(module.total);
    summary.append(title, label);
    item.append(summary);
    if (publicCount !== null && module.total > 0) {
      const meter = document.createElement("progress");
      meter.max = module.total;
      meter.value = publicCount;
      meter.setAttribute("aria-label", module.title + " completed topics");
      item.append(meter);
    }
    modules.append(item);
  }
}

fetch("./activity.json", {cache: "no-cache"})
  .then(response => {
    if (!response.ok) throw new Error("Dashboard data is unavailable");
    return response.json();
  })
  .then(validate)
  .then(draw)
  .catch(() => {
    document.querySelector("#status").textContent =
      "Activity data is unavailable. Try again after the next dashboard update.";
    document.querySelector("#date-detail").textContent = "No day data to display.";
    document.querySelector("#progress-description").textContent = "No module data to display.";
  });
