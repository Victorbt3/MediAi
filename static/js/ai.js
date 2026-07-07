/* =========================================================
   MediAI – AI Feature JavaScript
   ========================================================= */

// ── Health Risk Assessment ────────────────────────────────
const healthRiskForm = document.getElementById('healthRiskForm');
if (healthRiskForm) {
  healthRiskForm.addEventListener('submit', async e => {
    e.preventDefault();
    const btn = healthRiskForm.querySelector('[type=submit]');
    const resultsDiv = document.getElementById('healthRiskResults');
    const loadingDiv = document.getElementById('healthRiskLoading');

    btn.disabled = true;
    btn.innerHTML = '<i class="fa fa-spinner fa-spin me-2"></i>Analyzing...';
    if (loadingDiv) loadingDiv.style.display = 'flex';
    if (resultsDiv) resultsDiv.style.display = 'none';

    const data = {
      age:               parseInt(document.getElementById('age').value) || 30,
      weight_kg:         parseFloat(document.getElementById('weight').value) || 70,
      height_cm:         parseFloat(document.getElementById('height').value) || 170,
      systolic_bp:       parseInt(document.getElementById('systolic').value) || 120,
      diastolic_bp:      parseInt(document.getElementById('diastolic').value) || 80,
      fasting_glucose:   parseFloat(document.getElementById('glucose').value) || 95,
      smoker:            document.getElementById('smoker').value === 'true',
      physical_activity: document.getElementById('activity').value || 'moderate',
      family_history:    document.getElementById('family_history').value === 'true',
      stress_level:      parseInt(document.getElementById('stress').value) || 2,
      alcohol:           document.getElementById('alcohol').value || 'none',
    };

    try {
      const res = await fetch('/ai/health-risk', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      });
      const result = await res.json();
      renderHealthRiskResults(result);
    } catch (err) {
      showToast('Error analyzing health risk. Please try again.', 'danger');
    } finally {
      btn.disabled = false;
      btn.innerHTML = '<i class="fa fa-brain me-2"></i>Analyze My Health Risk';
      if (loadingDiv) loadingDiv.style.display = 'none';
    }
  });
}

function renderHealthRiskResults(data) {
  const resultsDiv = document.getElementById('healthRiskResults');
  if (!resultsDiv) return;

  const riskColors = { Low: 'success', Medium: 'warning', High: 'danger' };
  const riskIcons  = { Low: 'fa-check-circle', Medium: 'fa-exclamation-circle', High: 'fa-exclamation-triangle' };

  const bmiBadge = getBMIBadge(data.bmi, data.bmi_category);

  let risksHtml = '';
  Object.entries(data.risks).forEach(([key, risk]) => {
    const color = riskColors[risk.level] || 'secondary';
    risksHtml += `
      <div class="col-md-6">
        <div class="risk-bar-container">
          <div class="risk-bar-label">
            <span class="fw-600"><i class="fa ${risk.icon} me-1 text-${color}"></i> ${risk.label} Risk</span>
            <span class="badge bg-${color}">${risk.level}</span>
          </div>
          <div class="progress" style="height:10px;">
            <div class="progress-bar bg-${color}" data-width="${Math.round(risk.probability)}"
                 style="width:0%;border-radius:999px;transition:width 1.5s ease;">
            </div>
          </div>
          <small class="text-muted mt-1 d-block">${risk.probability}% probability</small>
        </div>
      </div>`;
  });

  resultsDiv.innerHTML = `
    <div class="fade-in">
      <div class="d-flex align-items-center justify-content-between mb-3">
        <h5 class="fw-700 mb-0"><i class="fa fa-chart-bar me-2 text-primary"></i>AI Health Assessment Results</h5>
        <span class="badge bg-primary px-3 py-2">Overall Risk: ${Math.round(data.overall_risk_score)}%</span>
      </div>

      <div class="row g-3 mb-3">
        <div class="col-6">
          <div class="p-3 rounded-3" style="background:var(--bg);">
            <div class="text-muted small mb-1">Your BMI</div>
            <div class="fw-800 fs-4">${data.bmi}</div>
            <span class="badge ${bmiBadge.class}">${data.bmi_category}</span>
          </div>
        </div>
        <div class="col-6">
          <div class="p-3 rounded-3" style="background:var(--bg);">
            <div class="text-muted small mb-1">Overall Risk Score</div>
            <div class="fw-800 fs-4">${Math.round(data.overall_risk_score)}%</div>
            <div class="progress mt-2" style="height:6px;">
              <div class="progress-bar ${data.overall_risk_score < 35 ? 'bg-success' : data.overall_risk_score < 65 ? 'bg-warning' : 'bg-danger'}"
                   style="width:${data.overall_risk_score}%;border-radius:999px;transition:width 1.5s ease 0.3s;"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="row g-3 mb-4">
        ${risksHtml}
      </div>

      <div class="alert alert-warning mb-0" role="alert">
        <i class="fa fa-shield-alt me-2"></i>
        <strong>Medical Disclaimer:</strong> This AI prediction is for informational assistance only and does
        not replace professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider.
      </div>
    </div>`;

  resultsDiv.style.display = 'block';
  // Animate progress bars
  setTimeout(() => {
    resultsDiv.querySelectorAll('.progress-bar[data-width]').forEach(bar => {
      bar.style.width = bar.dataset.width + '%';
    });
  }, 100);
}

function getBMIBadge(bmi, category) {
  const map = {
    'Underweight': { class: 'bg-info' },
    'Normal':      { class: 'bg-success' },
    'Overweight':  { class: 'bg-warning' },
    'Obese':       { class: 'bg-danger' },
  };
  return map[category] || { class: 'bg-secondary' };
}

// ── Appointment AI Recommendation ────────────────────────
const bookingForm = document.getElementById('appointmentBookingForm');
if (bookingForm) {
  const docSelect   = document.getElementById('doctorSelect');
  const typeSelect  = document.getElementById('appointmentType');
  const urgSelect   = document.getElementById('urgencyLevel');
  const dateInput   = document.getElementById('requestedDate');
  const aiResultDiv = document.getElementById('aiRecommendation');

  async function fetchAIRecommendation() {
    if (!docSelect || !docSelect.value) return;
    const dayOfWeek = dateInput && dateInput.value
      ? new Date(dateInput.value).getDay()
      : new Date().getDay();

    try {
      const res = await fetch('/ai/recommend-appointment', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          doctor_load: 3,
          urgency: urgSelect ? urgSelect.value : 'normal',
          appointment_type: typeSelect ? typeSelect.value : 'general',
          day_of_week: Math.max(0, Math.min(4, dayOfWeek - 1)),
          patient_preference_morning: 1,
          doctor_available_slots: 8,
          wait_days: 2,
        })
      });
      const data = await res.json();
      if (aiResultDiv) {
        aiResultDiv.style.display = 'block';
        aiResultDiv.innerHTML = `
          <div class="ai-card p-3">
            <div class="ai-badge mb-2"><i class="fa fa-robot me-1"></i>AI Recommendation</div>
            <h6 class="text-white fw-700 mb-1">
              <i class="fa fa-clock me-1"></i>${data.recommended_slot}
            </h6>
            <p class="text-white-50 mb-0" style="font-size:0.8rem;">${data.reason}</p>
            <div class="mt-2">
              <small class="text-white-50">Confidence: <strong class="text-white">${data.confidence}%</strong></small>
            </div>
          </div>`;
      }
    } catch (err) { /* silent fail */ }
  }

  [docSelect, typeSelect, urgSelect, dateInput].forEach(el => {
    if (el) el.addEventListener('change', fetchAIRecommendation);
  });
}
