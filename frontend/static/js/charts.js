/* GlobalHire — homepage dashboard charts (canvas, no external libs) */

document.addEventListener("DOMContentLoaded", initHomeCharts);

function initHomeCharts() {
  const raw = document.getElementById("homeChartData");
  if (!raw) return;

  let data;
  try {
    data = JSON.parse(raw.textContent);
  } catch {
    return;
  }

  drawBarChart(document.getElementById("barChart"), data.bars || []);
  drawDonutChart(document.getElementById("donutChart"), data.donut || []);
  buildDonutLegend(document.getElementById("donutLegend"), data.donut || []);
  drawLineChart(document.getElementById("lineChart"), data.line || []);
}

function setupCanvas(canvas) {
  if (!canvas) return null;
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.parentElement.getBoundingClientRect();
  const w = Math.max(rect.width, 280);
  const h = canvas.parentElement.classList.contains("chart-wrap-donut") ? 220 : 260;
  canvas.width = w * dpr;
  canvas.height = h * dpr;
  canvas.style.width = w + "px";
  canvas.style.height = h + "px";
  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);
  return { ctx, w, h };
}

function drawBarChart(canvas, bars) {
  const setup = setupCanvas(canvas);
  if (!setup || !bars.length) return;
  const { ctx, w, h } = setup;
  const pad = { t: 20, r: 16, b: 44, l: 16 };
  const chartW = w - pad.l - pad.r;
  const chartH = h - pad.t - pad.b;
  const maxVal = Math.max(...bars.map((b) => b.value), 1);
  const gap = 14;
  const barW = (chartW - gap * (bars.length - 1)) / bars.length;

  ctx.clearRect(0, 0, w, h);

  bars.forEach((bar, i) => {
    const barH = (bar.value / maxVal) * chartH;
    const x = pad.l + i * (barW + gap);
    const y = pad.t + chartH - barH;

    const grad = ctx.createLinearGradient(0, y, 0, y + barH);
    grad.addColorStop(0, "#6ffcae");
    grad.addColorStop(1, "#23e577");

    ctx.fillStyle = "rgba(255,255,255,0.06)";
    ctx.beginPath();
    ctx.roundRect(x, pad.t, barW, chartH, 6);
    ctx.fill();

    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.roundRect(x, y, barW, barH, 6);
    ctx.fill();

    ctx.fillStyle = "#f3f6f4";
    ctx.font = "600 13px Inter, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(String(bar.value), x + barW / 2, y - 8);

    ctx.fillStyle = "#9aa79f";
    ctx.font = "500 11px Inter, sans-serif";
    ctx.fillText(bar.label, x + barW / 2, h - 14);
  });
}

function drawDonutChart(canvas, segments) {
  const setup = setupCanvas(canvas);
  if (!setup) return;
  const { ctx, w, h } = setup;
  const cx = w / 2;
  const cy = h / 2;
  const outer = Math.min(w, h) * 0.38;
  const inner = outer * 0.62;
  const total = segments.reduce((s, seg) => s + seg.value, 0) || 1;
  let angle = -Math.PI / 2;

  ctx.clearRect(0, 0, w, h);

  if (total === 0) {
    ctx.strokeStyle = "rgba(255,255,255,0.08)";
    ctx.lineWidth = outer - inner;
    ctx.beginPath();
    ctx.arc(cx, cy, (outer + inner) / 2, 0, Math.PI * 2);
    ctx.stroke();
    return;
  }

  segments.forEach((seg) => {
    const slice = (seg.value / total) * Math.PI * 2;
    if (slice <= 0) return;
    ctx.beginPath();
    ctx.arc(cx, cy, outer, angle, angle + slice);
    ctx.arc(cx, cy, inner, angle + slice, angle, true);
    ctx.closePath();
    ctx.fillStyle = seg.color || "#23e577";
    ctx.fill();
    angle += slice;
  });
}

function buildDonutLegend(list, segments) {
  if (!list) return;
  list.innerHTML = "";
  segments.forEach((seg) => {
    const li = document.createElement("li");
    li.innerHTML =
      '<span class="legend-dot" style="background:' +
      (seg.color || "#23e577") +
      '"></span><span>' +
      seg.label +
      '</span><strong>' +
      seg.value +
      "</strong>";
    list.appendChild(li);
  });
}

function drawLineChart(canvas, values) {
  const setup = setupCanvas(canvas);
  if (!setup || !values.length) return;
  const { ctx, w, h } = setup;
  const pad = { t: 24, r: 20, b: 36, l: 20 };
  const chartW = w - pad.l - pad.r;
  const chartH = h - pad.t - pad.b;
  const labels = ["Companies", "Members", "Jobs", "Apps", "Roles", "Users"];
  const maxVal = Math.max(...values, 1);

  ctx.clearRect(0, 0, w, h);

  ctx.strokeStyle = "rgba(255,255,255,0.06)";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const y = pad.t + (chartH / 4) * i;
    ctx.beginPath();
    ctx.moveTo(pad.l, y);
    ctx.lineTo(w - pad.r, y);
    ctx.stroke();
  }

  const points = values.map((val, i) => ({
    x: pad.l + (chartW / (values.length - 1 || 1)) * i,
    y: pad.t + chartH - (val / maxVal) * chartH,
  }));

  const grad = ctx.createLinearGradient(0, pad.t, 0, pad.t + chartH);
  grad.addColorStop(0, "rgba(35, 229, 119, 0.35)");
  grad.addColorStop(1, "rgba(35, 229, 119, 0)");

  ctx.beginPath();
  ctx.moveTo(points[0].x, pad.t + chartH);
  points.forEach((p) => ctx.lineTo(p.x, p.y));
  ctx.lineTo(points[points.length - 1].x, pad.t + chartH);
  ctx.closePath();
  ctx.fillStyle = grad;
  ctx.fill();

  ctx.beginPath();
  points.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
  ctx.strokeStyle = "#23e577";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  points.forEach((p, i) => {
    ctx.beginPath();
    ctx.arc(p.x, p.y, 5, 0, Math.PI * 2);
    ctx.fillStyle = "#23e577";
    ctx.fill();
    ctx.strokeStyle = "#08090a";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = "#9aa79f";
    ctx.font = "500 10px Inter, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(labels[i] || "", p.x, h - 12);
  });
}

window.addEventListener("resize", () => {
  clearTimeout(window._chartResizeTimer);
  window._chartResizeTimer = setTimeout(initHomeCharts, 180);
});
