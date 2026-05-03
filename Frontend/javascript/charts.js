/**
 * VitalAI — Chart.js Wrappers
 */

const CHART_DEFAULTS = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false }, tooltip: { backgroundColor: 'rgba(15,22,41,0.95)', borderColor: 'rgba(99,179,237,0.3)', borderWidth: 1, titleColor: '#f0f4ff', bodyColor: '#a0aec0', padding: 10 } },
  scales: {
    x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#718096', font: { size: 11 } } },
    y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#718096', font: { size: 11 } } },
  },
};

const charts = {};

function makeLineChart(canvasId, label, color, data, labels) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  if (charts[canvasId]) charts[canvasId].destroy();
  charts[canvasId] = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label, data,
        borderColor: color,
        backgroundColor: color.replace(')', ', 0.08)').replace('rgb', 'rgba'),
        borderWidth: 2,
        pointRadius: 4,
        pointBackgroundColor: color,
        tension: 0.4,
        fill: true,
      }],
    },
    options: { ...CHART_DEFAULTS },
  });
}

function makeBarChart(canvasId, label, color, data, labels) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  if (charts[canvasId]) charts[canvasId].destroy();
  charts[canvasId] = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label, data,
        backgroundColor: color.replace(')', ', 0.6)').replace('rgb', 'rgba'),
        borderColor: color,
        borderWidth: 1,
        borderRadius: 6,
      }],
    },
    options: { ...CHART_DEFAULTS },
  });
}

function makeMultiLineChart(canvasId, datasets, labels) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  if (charts[canvasId]) charts[canvasId].destroy();
  charts[canvasId] = new Chart(ctx, {
    type: 'line',
    data: { labels, datasets },
    options: {
      ...CHART_DEFAULTS,
      plugins: {
        ...CHART_DEFAULTS.plugins,
        legend: { display: true, labels: { color: '#a0aec0', font: { size: 11 } } },
      },
    },
  });
}

function renderCharts(metrics) {
  if (!metrics || metrics.length === 0) return;

  const sorted = [...metrics].sort((a, b) => new Date(a.recorded_at) - new Date(b.recorded_at));
  const labels = sorted.map(m => {
    const d = new Date(m.recorded_at);
    return `${d.getMonth()+1}/${d.getDate()}`;
  });

  // Heart Rate
  makeLineChart('chart-hr', 'Heart Rate', 'rgb(252,129,129)',
    sorted.map(m => m.heart_rate), labels);

  // Blood Pressure (dual line)
  makeMultiLineChart('chart-bp', [
    { label: 'Systolic',  data: sorted.map(m => m.bp_systolic),  borderColor: 'rgb(252,129,129)', backgroundColor: 'rgba(252,129,129,0.05)', borderWidth: 2, pointRadius: 3, tension: 0.4 },
    { label: 'Diastolic', data: sorted.map(m => m.bp_diastolic), borderColor: 'rgb(99,179,237)',  backgroundColor: 'rgba(99,179,237,0.05)',  borderWidth: 2, pointRadius: 3, tension: 0.4 },
  ], labels);

  // Glucose
  makeLineChart('chart-gluc', 'Glucose', 'rgb(246,224,94)',
    sorted.map(m => m.blood_glucose), labels);

  // Steps (bar)
  makeBarChart('chart-steps', 'Steps', 'rgb(104,211,145)',
    sorted.map(m => m.steps), labels);
}
