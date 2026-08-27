// Real-time Drilling Telemetry Multi-Track Chart (Chart.js) with Dynamic Theme Support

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
      pointRadius: 1.5,
      pointHoverRadius: 4,
      tension: 0.35,
      fill: true
    },
    {
      label: 'SPP (psi)',
      borderColor: '#f59e0b',
      backgroundColor: 'transparent',
      data: [],
      yAxisID: 'ySPP',
      borderWidth: 2,
      pointRadius: 1,
      tension: 0.35
    },
    {
      label: 'Flow Delta (gpm)',
      borderColor: '#ef4444',
      backgroundColor: 'transparent',
      data: [],
      yAxisID: 'yFlow',
      borderWidth: 2,
      borderDash: [4, 4],
      pointRadius: 1,
      tension: 0.25
    },
    {
      label: 'ECD (ppg)',
      borderColor: '#10b981',
      backgroundColor: 'transparent',
      data: [],
      yAxisID: 'yECD',
      borderWidth: 1.5,
      pointRadius: 0,
      tension: 0.35
    }
  ]
};

function seedInitialTelemetry() {
  const now = new Date();
  for (let i = 15; i >= 0; i--) {
    const t = new Date(now.getTime() - i * 1000);
    const timeStr = t.toTimeString().split(' ')[0];
    chartData.labels.push(timeStr);
    
    // Seed realistic baseline values
    chartData.datasets[0].data.push(18.5 + Math.sin(i * 0.5) * 3.5); // ROP ~ 18-22 m/hr
    chartData.datasets[1].data.push(3100 + Math.cos(i * 0.4) * 80);   // SPP ~ 3100 psi
    chartData.datasets[2].data.push(-25 - Math.sin(i * 0.6) * 15);    // Flow Delta ~ -35 gpm
    chartData.datasets[3].data.push(11.58 + (i * 0.01));             // ECD ~ 11.6 ppg
  }
}

function initTelemetryChart() {
  const ctx = document.getElementById('telemetry-chart');
  if (!ctx) return;

  if (chartData.labels.length === 0) {
    seedInitialTelemetry();
  }

  if (telemetryChart) {
    telemetryChart.destroy();
  }

  const isLight = document.body.classList.contains('light-theme');
  const gridColor = isLight ? 'rgba(203, 213, 225, 0.6)' : 'rgba(30, 41, 59, 0.4)';
  const labelColor = isLight ? '#475569' : '#94a3b8';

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
          display: true,
          position: 'top',
          labels: {
            color: labelColor,
            font: { size: 10, family: 'Inter' },
            boxWidth: 10,
            boxHeight: 10
          }
        },
        tooltip: {
          backgroundColor: isLight ? '#FFFFFF' : '#0B1322',
          titleColor: '#38bdf8',
          bodyColor: isLight ? '#0F172A' : '#f1f5f9',
          borderColor: isLight ? '#CBD5E1' : '#1E293B',
          borderWidth: 1
        }
      },
      scales: {
        x: {
          ticks: { color: labelColor, font: { size: 9, family: 'JetBrains Mono' }, maxTicksLimit: 6 },
          grid: { color: gridColor }
        },
        yROP: {
          type: 'linear',
          position: 'left',
          min: 0,
          max: 45,
          ticks: { color: '#38bdf8', font: { size: 9 } },
          grid: { color: gridColor },
          title: { display: false }
        },
        ySPP: {
          type: 'linear',
          position: 'right',
          min: 2500,
          max: 3800,
          ticks: { color: '#f59e0b', font: { size: 9 } },
          grid: { drawOnChartArea: false }
        },
        yFlow: {
          type: 'linear',
          position: 'right',
          min: -80,
          max: 60,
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

function updateChartTheme(theme) {
  if (!telemetryChart) return;
  const isLight = theme === 'light';
  const gridColor = isLight ? 'rgba(203, 213, 225, 0.6)' : 'rgba(30, 41, 59, 0.4)';
  const labelColor = isLight ? '#475569' : '#94a3b8';

  telemetryChart.options.plugins.legend.labels.color = labelColor;
  telemetryChart.options.plugins.tooltip.backgroundColor = isLight ? '#FFFFFF' : '#0B1322';
  telemetryChart.options.plugins.tooltip.bodyColor = isLight ? '#0F172A' : '#f1f5f9';
  telemetryChart.options.plugins.tooltip.borderColor = isLight ? '#CBD5E1' : '#1E293B';

  telemetryChart.options.scales.x.ticks.color = labelColor;
  telemetryChart.options.scales.x.grid.color = gridColor;
  telemetryChart.options.scales.yROP.grid.color = gridColor;

  telemetryChart.update('none');
}
window.updateChartTheme = updateChartTheme;

function updateTelemetryChart(t) {
  if (!telemetryChart) {
    initTelemetryChart();
    if (!telemetryChart) return;
  }

  if (chartData.labels.length >= MAX_DATA_POINTS) {
    chartData.labels.shift();
    chartData.datasets.forEach(ds => ds.data.shift());
  }

  const timeLabel = t.time_str || new Date().toTimeString().split(' ')[0];
  chartData.labels.push(timeLabel);
  chartData.datasets[0].data.push(t.rop_mhr !== undefined ? t.rop_mhr : 22.4);
  chartData.datasets[1].data.push(t.spp_psi !== undefined ? t.spp_psi : 3120);
  chartData.datasets[2].data.push(t.flow_delta_gpm !== undefined ? t.flow_delta_gpm : -35);
  chartData.datasets[3].data.push(t.ecd_ppg !== undefined ? t.ecd_ppg : 11.58);

  telemetryChart.update('none');
}
