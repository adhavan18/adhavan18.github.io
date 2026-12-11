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
  countUp();
  document.querySelectorAll('.view.active .graph-scroll').forEach(g => { g.scrollLeft = g.scrollWidth; });
}

/* ── Stat numbers count up once per view ────────────────── */
function countUp() {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('.view.active .stat b:not([data-done])').forEach(el => {
    const text = el.textContent;
    const m = text.match(/^([^\d]*)([\d,.]+)(.*)$/);
    if (!m) return;
    el.dataset.done = '1';
    const target = parseFloat(m[2].replace(/,/g, ''));
    const decimals = (m[2].split('.')[1] || '').length;
    const comma = m[2].includes(',');
    const start = performance.now(), dur = 900;
    const fmt = v => {
      let s = v.toFixed(decimals);
      if (comma) s = Number(s).toLocaleString('en-IN');
      return m[1] + s + m[3];
    };
    const tick = now => {
      const t = Math.min(1, (now - start) / dur);
      el.textContent = fmt(target * (1 - Math.pow(1 - t, 3)));
      if (t < 1) requestAnimationFrame(tick); else el.textContent = text;
    };
    requestAnimationFrame(tick);
  });
}

window.addEventListener('hashchange', () => showView(currentView(), true));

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
