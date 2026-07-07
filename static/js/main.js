/* =========================================================
   MediAI – Global JavaScript
   ========================================================= */

document.addEventListener('DOMContentLoaded', () => {
  // ── Flash messages auto-dismiss ──────────────────────────
  document.querySelectorAll('.flash-msg').forEach(el => {
    setTimeout(() => {
      el.style.animation = 'slideInRight 0.3s ease reverse';
      setTimeout(() => el.remove(), 300);
    }, 5000);
  });

  // ── Sidebar toggle (mobile) ───────────────────────────────
  const toggleBtn = document.getElementById('sidebarToggle');
  const sidebar   = document.getElementById('sidebar');
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('open');
      toggleBtn.innerHTML = sidebar.classList.contains('open')
        ? '<i class="fa fa-times"></i>'
        : '<i class="fa fa-bars"></i>';
    });
    // Close on outside click
    document.addEventListener('click', e => {
      if (sidebar.classList.contains('open') &&
          !sidebar.contains(e.target) &&
          e.target !== toggleBtn) {
        sidebar.classList.remove('open');
        toggleBtn.innerHTML = '<i class="fa fa-bars"></i>';
      }
    });
  }

  // ── Animate stats on scroll ───────────────────────────────
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('fade-in');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.stat-card, .card, .feature-card').forEach(el => {
    observer.observe(el);
  });

  // ── Counter animation for stats ───────────────────────────
  function animateCounter(el) {
    const target = parseInt(el.dataset.target || el.textContent, 10);
    if (isNaN(target)) return;
    let current = 0;
    const step = Math.ceil(target / 40);
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current.toLocaleString();
      if (current >= target) clearInterval(timer);
    }, 30);
  }

  const counterObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        animateCounter(entry.target);
        counterObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  document.querySelectorAll('[data-counter]').forEach(el => {
    counterObserver.observe(el);
  });

  // ── Role selector (register page) ────────────────────────
  document.querySelectorAll('.role-option').forEach(option => {
    option.addEventListener('click', () => {
      document.querySelectorAll('.role-option').forEach(o => o.classList.remove('selected'));
      option.classList.add('selected');
      const roleInput = document.getElementById('roleInput');
      if (roleInput) roleInput.value = option.dataset.role;
      // Show/hide extra fields
      const doctorFields = document.getElementById('doctorFields');
      const patientFields = document.getElementById('patientFields');
      if (doctorFields) doctorFields.style.display = option.dataset.role === 'doctor' ? 'block' : 'none';
      if (patientFields) patientFields.style.display = option.dataset.role === 'patient' ? 'block' : 'none';
    });
  });

  // ── Progress bars animation ───────────────────────────────
  document.querySelectorAll('.progress-bar[data-width]').forEach(bar => {
    const width = bar.dataset.width;
    setTimeout(() => { bar.style.width = width + '%'; }, 300);
  });

  // ── Tooltip init (Bootstrap) ─────────────────────────────
  const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  if (typeof bootstrap !== 'undefined') {
    tooltipEls.forEach(el => new bootstrap.Tooltip(el));
  }

  // ── Active nav detection ──────────────────────────────────
  const currentPath = window.location.pathname;
  document.querySelectorAll('.nav-item').forEach(item => {
    if (item.getAttribute('href') === currentPath) {
      item.classList.add('active');
    }
  });

  // ── Medicine fields (add more) ────────────────────────────
  const addMedBtn = document.getElementById('addMedBtn');
  const medContainer = document.getElementById('medicinesContainer');
  if (addMedBtn && medContainer) {
    addMedBtn.addEventListener('click', () => {
      const template = document.getElementById('medicineTemplate');
      if (template) {
        const clone = template.content.cloneNode(true);
        medContainer.appendChild(clone);
        attachRemoveMed();
      }
    });
    attachRemoveMed();
  }

  function attachRemoveMed() {
    document.querySelectorAll('.remove-med-btn').forEach(btn => {
      btn.onclick = () => {
        const row = btn.closest('.medicine-row');
        if (document.querySelectorAll('.medicine-row').length > 1) row.remove();
      };
    });
  }
});

// ── Utility: show toast ───────────────────────────────────
function showToast(message, type = 'info') {
  const container = document.querySelector('.flash-container');
  if (!container) return;
  const colors = { success: '#00A86B', danger: '#DC3545', warning: '#FFC107', info: '#17A2B8' };
  const icons  = { success: 'fa-check-circle', danger: 'fa-exclamation-circle',
                   warning: 'fa-exclamation-triangle', info: 'fa-info-circle' };
  const toast  = document.createElement('div');
  toast.className = 'flash-msg';
  toast.style.cssText = `background:${colors[type]||colors.info};color:#fff;`;
  toast.innerHTML = `<i class="fa ${icons[type]||icons.info}"></i><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideInRight 0.3s ease reverse';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}
