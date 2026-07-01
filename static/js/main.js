/* NeighbourHelp – main.js */

document.addEventListener('DOMContentLoaded', function () {

  // ── Auto-dismiss flash messages after 5 seconds ──────────────────────
  const messages = document.querySelectorAll('.message');
  messages.forEach((msg, i) => {
    setTimeout(() => {
      msg.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
      msg.style.opacity = '0';
      msg.style.transform = 'translateX(20px)';
      setTimeout(() => msg.remove(), 500);
    }, 4000 + i * 300);
  });

  // ── Password show/hide toggle ──────────────────────────────────────────
  document.querySelectorAll('.toggle-password').forEach(btn => {
    btn.addEventListener('click', function () {
      const targetId = this.dataset.target;
      const input = document.getElementById(targetId);
      if (!input) return;
      if (input.type === 'password') {
        input.type = 'text';
        this.textContent = '🙈';
      } else {
        input.type = 'password';
        this.textContent = '👁️';
      }
    });
  });

  // ── Form submit loading state ──────────────────────────────────────────
  document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', function () {
      const btn = this.querySelector('button[type="submit"]');
      if (btn) {
        const textEl = btn.querySelector('.btn-text');
        if (textEl) textEl.textContent = 'Please wait...';
        btn.disabled = true;
        btn.style.opacity = '0.7';
      }
    });
  });

  // ── Add focus animation class to inputs ───────────────────────────────
  document.querySelectorAll('.form-input').forEach(input => {
    input.addEventListener('focus', function () {
      this.closest('.form-group')?.classList.add('focused');
    });
    input.addEventListener('blur', function () {
      this.closest('.form-group')?.classList.remove('focused');
    });
  });

  // ── Animate nav links on scroll ───────────────────────────────────────
  const navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      if (window.scrollY > 10) {
        navbar.style.background = 'rgba(13, 13, 26, 0.97)';
      } else {
        navbar.style.background = 'rgba(13, 13, 26, 0.85)';
      }
    });
  }

});
