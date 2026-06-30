/* ── Date helpers ──────────────────────────────────── */
function formatDate(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (isNaN(d)) return iso;
  return d.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: '2-digit' });
}

function formatDateTime(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (isNaN(d)) return iso;
  return d.toLocaleString('en-US', {
    year: 'numeric', month: 'short', day: '2-digit',
    hour: '2-digit', minute: '2-digit'
  });
}

function daysUntil(isoDate) {
  if (!isoDate) return null;
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const due = new Date(isoDate);
  due.setHours(0, 0, 0, 0);
  return Math.round((due - today) / (1000 * 60 * 60 * 24));
}

function daysOverdue(isoDate) {
  const d = daysUntil(isoDate);
  return d !== null && d < 0 ? Math.abs(d) : 0;
}

function todayISO() {
  return new Date().toISOString().split('T')[0];
}

/* ── Number helpers ────────────────────────────────── */
function fmtNum(n, decimals = 2) {
  if (n === null || n === undefined) return '—';
  return Number(n).toFixed(decimals);
}

function fmtPct(n) {
  if (n === null || n === undefined) return '—';
  return Number(n).toFixed(1) + '%';
}

/* ── Badge helpers ─────────────────────────────────── */
function calStatusBadge(status) {
  const map = {
    'Active':        'badge-active',
    'Overdue':       'badge-overdue',
    'OOT':           'badge-oot',
    'Inactive':      'badge-inactive',
    'Not Scheduled': 'badge-not-scheduled',
    'Retired':       'badge-retired',
  };
  const cls = map[status] || 'badge-inactive';
  return `<span class="badge ${cls}">${escHtml(status || '—')}</span>`;
}

function approvalBadge(status) {
  const map = {
    'Pending':  'badge-pending',
    'Approved': 'badge-approved',
    'Rejected': 'badge-rejected',
  };
  const cls = map[status] || 'badge-inactive';
  return `<span class="badge ${cls}">${escHtml(status || '—')}</span>`;
}

function resultBadge(result) {
  const map = {
    'PASS':         'badge-pass',
    'FAIL-OOT':     'badge-fail-oot',
    'FAIL-UNABLE':  'badge-fail-unable',
    'VOID':         'badge-void',
    'N/A':          'badge-inactive',
  };
  const cls = map[result] || 'badge-inactive';
  return `<span class="badge ${cls}">${escHtml(result || '—')}</span>`;
}

function classificationBadge(name) {
  const map = {
    'Product Critical': 'chip-product-critical',
    'Safety / EHS':     'chip-safety-ehs',
    'Process Support':  'chip-process-support',
    'Non-Critical':     'chip-non-critical',
  };
  const cls = map[name] || '';
  return `<span class="badge ${cls}">${escHtml(name || '—')}</span>`;
}

/* ── Escape HTML ───────────────────────────────────── */
function escHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/* ── Toast notifications ───────────────────────────── */
function showToast(msg, type = 'info', duration = 4000) {
  const icons = { success: '✓', error: '✕', warning: '⚠', info: 'ℹ' };
  const container = document.getElementById('toast-container');
  if (!container) return;

  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.innerHTML = `
    <span class="toast-icon">${icons[type] || 'ℹ'}</span>
    <span class="toast-msg">${escHtml(msg)}</span>
  `;
  container.appendChild(el);

  setTimeout(() => {
    el.classList.add('removing');
    el.addEventListener('animationend', () => el.remove());
  }, duration);
}

/* ── Simple query-string helper ────────────────────── */
function buildQueryString(params) {
  const q = Object.entries(params)
    .filter(([, v]) => v !== null && v !== undefined && v !== '')
    .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
    .join('&');
  return q ? '?' + q : '';
}

/* ── Debounce ──────────────────────────────────────── */
function debounce(fn, ms = 300) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}

/* ── Confirm dialog (simple browser native for now) ── */
function confirmAction(msg) {
  return window.confirm(msg);
}
