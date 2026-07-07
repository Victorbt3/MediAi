/* =========================================================
   MediAI – Chart.js Configurations
   ========================================================= */

const COLORS = {
  primary:   '#0066CC',
  secondary: '#00A86B',
  accent:    '#FF6B35',
  warning:   '#FFC107',
  danger:    '#DC3545',
  info:      '#17A2B8',
  light:     'rgba(0,102,204,0.1)',
  grid:      'rgba(0,0,0,0.06)',
};

// Shared chart defaults
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.font.size   = 12;
Chart.defaults.color       = '#718096';
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.legend.labels.padding = 16;

// ── Appointments Overview (Bar) ───────────────────────────
function initAppointmentsChart(canvasId, labels, data) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Appointments',
        data,
        backgroundColor: `rgba(0,102,204,0.75)`,
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#1A202C',
          padding: 12,
          cornerRadius: 8,
          callbacks: {
            label: ctx => ` ${ctx.parsed.y} appointments`
          }
        }
      },
      scales: {
        x: { grid: { display: false }, border: { display: false } },
        y: {
          grid: { color: COLORS.grid, drawBorder: false },
          border: { display: false },
          ticks: { precision: 0 }
        }
      }
    }
  });
}

// ── Status Doughnut ───────────────────────────────────────
function initStatusChart(canvasId, completed, pending, cancelled) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Completed', 'Pending', 'Cancelled'],
      datasets: [{
        data: [completed, pending, cancelled],
        backgroundColor: [COLORS.secondary, COLORS.warning, COLORS.danger],
        borderWidth: 0,
        hoverOffset: 8,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '72%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: { padding: 16, boxWidth: 10 }
        },
        tooltip: {
          backgroundColor: '#1A202C',
          padding: 12,
          cornerRadius: 8,
        }
      }
    }
  });
}

// ── Patients Growth Line ──────────────────────────────────
function initPatientsLineChart(canvasId, labels, data) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  const gradient = ctx.getContext('2d').createLinearGradient(0, 0, 0, 200);
  gradient.addColorStop(0, 'rgba(0,168,107,0.25)');
  gradient.addColorStop(1, 'rgba(0,168,107,0)');

  return new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Patients',
        data,
        fill: true,
        backgroundColor: gradient,
        borderColor: COLORS.secondary,
        borderWidth: 2.5,
        pointBackgroundColor: COLORS.secondary,
        pointRadius: 4,
        pointHoverRadius: 7,
        tension: 0.4,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#1A202C',
          padding: 12,
          cornerRadius: 8,
        }
      },
      scales: {
        x: { grid: { display: false }, border: { display: false } },
        y: {
          grid: { color: COLORS.grid },
          border: { display: false },
          ticks: { precision: 0 }
        }
      }
    }
  });
}

// ── Specialization Breakdown ──────────────────────────────
function initSpecChart(canvasId, labels, data) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  const palette = [
    COLORS.primary, COLORS.secondary, COLORS.accent,
    COLORS.warning, COLORS.info, '#9B59B6', '#E74C3C'
  ];
  return new Chart(ctx, {
    type: 'polarArea',
    data: {
      labels,
      datasets: [{
        data,
        backgroundColor: palette.map(c => c + 'CC'),
        borderColor: palette,
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'right' },
        tooltip: {
          backgroundColor: '#1A202C',
          padding: 12,
          cornerRadius: 8,
        }
      },
      scales: {
        r: { grid: { color: COLORS.grid }, ticks: { display: false } }
      }
    }
  });
}

// ── Doctor analytics – Appointment type breakdown ─────────
function initApptTypeChart(canvasId) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['General', 'Follow-up', 'Specialist', 'Emergency'],
      datasets: [{
        data: [45, 25, 20, 10],
        backgroundColor: [COLORS.primary, COLORS.secondary, COLORS.warning, COLORS.danger],
        borderWidth: 0,
        hoverOffset: 8,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '65%',
      plugins: {
        legend: { position: 'bottom' },
        tooltip: { backgroundColor: '#1A202C', padding: 12, cornerRadius: 8 }
      }
    }
  });
}
