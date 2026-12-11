/* ── Views: one per nav tab, picked by the URL hash ─────── */
const VIEWS = ['home', 'projects', 'open-source', 'wins'];
const navLinks = document.querySelectorAll('nav a[data-view]');

function currentView() {
  const h = location.hash.slice(1);
  return VIEWS.includes(h) ? h : 'home';
}

function showView(view, scroll) {
  VIEWS.forEach(v => {
    document.getElementById('view-' + v).classList.toggle('active', v === view);
  });
  navLinks.forEach(a => {
    const on = a.dataset.view === view;
    a.classList.toggle('active', on);
    if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  });
  if (scroll) window.scrollTo({ top: 0, behavior: 'smooth' });
  setTimeout(triggerFades, 50);
}

window.addEventListener('hashchange', () => showView(currentView(), true));

/* ── Fade-in on scroll ──────────────────────────────────── */
const io = 'IntersectionObserver' in window
  ? new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 })
  : null;

function triggerFades() {
  document.querySelectorAll('.view.active .fade:not(.in)').forEach(el => {
    if (io) io.observe(el); else el.classList.add('in');
  });
}

showView(currentView(), false);

/* ── Theme switch ───────────────────────────────────────── */
const toggle = document.querySelector('.theme-toggle');
const root = document.documentElement;
const systemDark = window.matchMedia('(prefers-color-scheme: dark)');

function updateToggle() {
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : systemDark.matches;
  toggle.setAttribute('aria-checked', String(dark));
}

toggle.addEventListener('click', () => {
  const theme = toggle.getAttribute('aria-checked') === 'true' ? 'light' : 'dark';
  root.dataset.theme = theme;
  updateToggle();
  try { localStorage.setItem('theme', theme); } catch {}
});

systemDark.addEventListener('change', updateToggle);
updateToggle();
toggle.hidden = false;
