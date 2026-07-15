document.addEventListener("DOMContentLoaded", () => {
  loadTrend();
  loadSeasonal();
  loadPredVsActual();
  loadCorrelation();
  loadHeatmap();
});

async function loadTrend() {
  const res = await fetch("/api/analytics/consumption-trend");
  const data = await res.json();
  new Chart(document.getElementById("trendChart"), {
    type: "line",
    data: {
      labels: data.labels,
      datasets: [{ label: "Predicted kWh", data: data.values, borderColor: "#7EC8FF", backgroundColor: "rgba(126,200,255,0.15)", fill: true, tension: 0.4 }]
    },
    options: { plugins: { legend: { display: false } }, scales: { y: { grid: { color: "#EAF6FF" } } } }
  });
}

async function loadSeasonal() {
  const res = await fetch("/api/analytics/seasonal");
  const data = await res.json();
  new Chart(document.getElementById("seasonalChart"), {
    type: "bar",
    data: { labels: data.labels, datasets: [{ label: "Avg kWh", data: data.values, backgroundColor: "#7EC8FF", borderRadius: 8 }] },
    options: { plugins: { legend: { display: false } }, scales: { y: { grid: { color: "#EAF6FF" } } } }
  });
}

async function loadPredVsActual() {
  const res = await fetch("/api/analytics/prediction-vs-actual");
  const data = await res.json();
  new Chart(document.getElementById("predVsActualChart"), {
    type: "line",
    data: {
      labels: data.labels,
      datasets: [
        { label: "Predicted", data: data.predicted, borderColor: "#0F172A", tension: 0.3 },
        { label: "Actual (input)", data: data.actual, borderColor: "#7EC8FF", tension: 0.3 }
      ]
    },
    options: { scales: { y: { grid: { color: "#EAF6FF" } } } }
  });
}

async function loadCorrelation() {
  const res = await fetch("/api/analytics/correlation");
  const data = await res.json();
  new Chart(document.getElementById("correlationChart"), {
    type: "scatter",
    data: {
      datasets: [{
        label: "Temp vs kWh",
        data: data.map(p => ({ x: p.temperature, y: p.predicted_kwh })),
        backgroundColor: "#7EC8FF",
      }]
    },
    options: {
      scales: {
        x: { title: { display: true, text: "Temperature (°C)" }, grid: { color: "#EAF6FF" } },
        y: { title: { display: true, text: "Predicted kWh" }, grid: { color: "#EAF6FF" } }
      }
    }
  });
}

async function loadHeatmap() {
  const res = await fetch("/api/analytics/heatmap");
  const cells = await res.json();
  const grid = document.getElementById("heatmapGrid");
  if (!grid) return;

  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  const maxVal = Math.max(1, ...cells.map(c => c.avg_kwh));

  grid.innerHTML = "";
  days.forEach(day => {
    const label = document.createElement("div");
    label.className = "heatmap-label";
    label.textContent = day;
    grid.appendChild(label);

    for (let hour = 0; hour < 24; hour++) {
      const match = cells.find(c => c.day === day && c.hour === hour);
      const cell = document.createElement("div");
      cell.className = "heatmap-cell";
      if (match) {
        const intensity = match.avg_kwh / maxVal;
        cell.style.background = `rgba(126, 200, 255, ${0.15 + intensity * 0.85})`;
        cell.title = `${day} ${hour}:00 — ${match.avg_kwh} kWh avg`;
      } else {
        cell.title = `${day} ${hour}:00 — no data`;
      }
      grid.appendChild(cell);
    }
  });
}
