// Real-time Drilling Telemetry Multi-Track Chart (Chart.js)

let telemetryChart = null;
const MAX_DATA_POINTS = 30;

const chartData = {
  labels: [],
  datasets: [
    {
      label: 'ROP (m/hr)',
      borderColor: '#38bdf8',
      backgroundColor: 'rgba(56, 189, 248, 0.1)',
      data: [],
      yAxisID: 'yROP',
      borderWidth: 2,
      pointRadius: 0,
      tension: 0.3
    },
    {
      label: 'SPP (psi)',
      borderColor: '#f59e0b',
      backgroundColor: 'transparent',
      data: [],
      yAxisID: 'ySPP',
      borderWidth: 2,
      pointRadius: 0,
      tension: 0.3
    },
    {
      label: 'Flow Delta (gpm)',
      borderColor: '#ef4444',
      backgroundColor: 'transparent',
      data: [],
      yAxisID: 'yFlow',
      borderWidth: 2,
      borderDash: [4, 4],
      pointRadius: 0,
      tension: 0.2
    },
    {
      label: 'ECD (ppg)',
      borderColor: '#10b981',
      backgroundColor: 'transparent',
      data: [],
      yAxisID: 'yECD',
      borderWidth: 2,
      pointRadius: 0,
      tension: 0.3
    }
  ]
};

function initTelemetryChart() {
  const ctx = document.getElementById('telemetry-chart');
  if (!ctx) return;

  telemetryChart = new Chart(ctx, {
    type: 'line',
    data: chartData,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      interaction: {
        mode: 'index',
        intersect: false
      },
      plugins: {
        legend: {
          labels: {
            color: '#94a3b8',
            font: { size: 10, family: 'Inter' },
            boxWidth: 10,
            boxHeight: 10
          }
        },
        tooltip: {
          backgroundColor: '#0f172a',
          titleColor: '#38bdf8',
          bodyColor: '#f1f5f9',
          borderColor: '#334155',
          borderWidth: 1
        }
      },
      scales: {
        x: {
          ticks: { color: '#64748b', font: { size: 9, family: 'JetBrains Mono' }, maxTicksLimit: 6 },
          grid: { color: '#1e293b' }
        },
        yROP: {
          type: 'linear',
          position: 'left',
          min: 0,
          max: 50,
          ticks: { color: '#38bdf8', font: { size: 9 } },
          grid: { color: '#1e293b' },
          title: { display: false, text: 'ROP (m/hr)' }
        },
        ySPP: {
          type: 'linear',
          position: 'right',
          min: 2500,
          max: 4000,
          ticks: { color: '#f59e0b', font: { size: 9 } },
          grid: { drawOnChartArea: false }
        },
        yFlow: {
          type: 'linear',
          position: 'right',
          min: -60,
          max: 80,
          ticks: { color: '#ef4444', font: { size: 9 } },
          grid: { drawOnChartArea: false }
        },
        yECD: {
          type: 'linear',
          position: 'left',
          min: 10.0,
          max: 13.0,
          display: false
        }
      }
    }
  });
}

function updateTelemetryChart(t) {
  if (!telemetryChart) return;

  if (chartData.labels.length >= MAX_DATA_POINTS) {
    chartData.labels.shift();
    chartData.datasets.forEach(ds => ds.data.shift());
  }

  chartData.labels.push(t.time_str);
  chartData.datasets[0].data.push(t.rop_mhr);
  chartData.datasets[1].data.push(t.spp_psi);
  chartData.datasets[2].data.push(t.flow_delta_gpm);
  chartData.datasets[3].data.push(t.ecd_ppg);

  telemetryChart.update('none');
}
