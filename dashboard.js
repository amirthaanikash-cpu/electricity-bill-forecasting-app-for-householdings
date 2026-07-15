document.addEventListener("DOMContentLoaded", () => {
  loadTrendChart();
  loadSeasonalChart();
});

async function loadTrendChart() {
  try {
    const res = await fetch("/api/analytics/consumption-trend");
    const data = await res.json();
    const ctx = document.getElementById("trendChart");
    if (!ctx) return;

    new Chart(ctx, {
      type: "line",
      data: {
        labels: data.labels,
        datasets: [{
          label: "Predicted kWh",
          data: data.values,
          borderColor: "#7EC8FF",
          backgroundColor: "rgba(126,200,255,0.15)",
          fill: true,
          tension: 0.4,
          pointRadius: 4,
          pointBackgroundColor: "#0F172A",
        }]
      },
      options: {
        responsive: true,
        plugins: { legend: { display: false } },
        scales: {
          y: { grid: { color: "#EAF6FF" } },
          x: { grid: { display: false } }
        }
      }
    });
  } catch (e) {
    console.error("Failed to load trend chart", e);
  }
}

async function loadSeasonalChart() {
  try {
    const res = await fetch("/api/analytics/seasonal");
    const data = await res.json();
    const ctx = document.getElementById("seasonalMiniChart");
    if (!ctx) return;

    new Chart(ctx, {
      type: "doughnut",
      data: {
        labels: data.labels,
        datasets: [{
          data: data.values,
          backgroundColor: ["#7EC8FF", "#FFF8D6", "#D9F4FF", "#A6DBFF"],
          borderWidth: 0,
        }]
      },
      options: {
        responsive: true,
        plugins: { legend: { position: "bottom", labels: { boxWidth: 10, font: { size: 11 } } } }
      }
    });
  } catch (e) {
    console.error("Failed to load seasonal chart", e);
  }
}
