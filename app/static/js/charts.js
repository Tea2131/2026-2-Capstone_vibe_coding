// Chart.js 기반 차트 렌더링 모듈

const PALETTE = [
  "#0f9d8a", "#2f6fdb", "#e2574c", "#f0a020", "#8a5cd6",
  "#1fa36b", "#d6487e", "#5a6b85", "#c58b2b", "#3bb3c9",
];

let categoryChart = null;
let dailyChart = null;

const won = (v) => `${Number(v).toLocaleString("ko-KR")}원`;

export function renderCategoryChart(canvas, byCategory) {
  const data = byCategory.filter((c) => c.total > 0);
  if (categoryChart) categoryChart.destroy();
  categoryChart = new Chart(canvas, {
    type: "doughnut",
    data: {
      labels: data.map((c) => c.category),
      datasets: [{ data: data.map((c) => c.total), backgroundColor: PALETTE, borderWidth: 2, borderColor: "#fff" }],
    },
    options: {
      maintainAspectRatio: false,
      cutout: "58%",
      plugins: {
        legend: { position: window.innerWidth < 600 ? "bottom" : "right", labels: { boxWidth: 12, font: { family: "Pretendard" } } },
        tooltip: { callbacks: { label: (ctx) => ` ${ctx.label}: ${won(ctx.raw)}` } },
      },
    },
  });
}

export function renderDailyChart(canvas, daily) {
  if (dailyChart) dailyChart.destroy();
  dailyChart = new Chart(canvas, {
    type: "bar",
    data: {
      labels: daily.map((d) => `${d.day}일`),
      datasets: [{ label: "지출", data: daily.map((d) => d.total), backgroundColor: "#e2574c", borderRadius: 4 }],
    },
    options: {
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: (ctx) => ` ${won(ctx.raw)}` } },
      },
      scales: {
        x: { grid: { display: false }, ticks: { maxTicksLimit: 10 } },
        y: { ticks: { callback: (v) => `${(v / 10000).toLocaleString()}만` } },
      },
    },
  });
}
