/**
 * SPA router and app shell initialization.
 */
(async () => {
  // Auth check
  const user = await Auth.requireAuth();
  if (!user) return;

  // Populate topbar user info
  const userName = document.getElementById('user-name');
  const userRole = document.getElementById('user-role');
  const userAvatar = document.getElementById('user-avatar');
  if (userName) userName.textContent = user.full_name || user.username;
  if (userRole) userRole.textContent = user.role_display || user.role;
  if (userAvatar) userAvatar.textContent = (user.full_name || user.username || '?')[0].toUpperCase();

  // Hide admin-only nav items based on role
  if (!Auth.isAdmin()) {
    document.querySelectorAll('.nav-admin-only').forEach(el => el.style.display = 'none');
  }
  if (!Auth.isQuality() && !Auth.isAdmin()) {
    document.querySelectorAll('.nav-quality-only').forEach(el => el.style.display = 'none');
  }

  // Logout
  document.getElementById('btn-logout')?.addEventListener('click', () => {
    if (confirmAction('Sign out of CalTrack?')) Auth.logout();
  });

  // Sidebar toggle
  const sidebar = document.getElementById('sidebar');
  const mainContent = document.querySelector('.main-content');
  document.getElementById('sidebar-toggle')?.addEventListener('click', () => {
    sidebar.classList.toggle('collapsed');
    mainContent.classList.toggle('full-width');
  });

  // ── Router ──────────────────────────────────────────
  const pageRegistry = {
    'dashboard':        typeof DashboardPage !== 'undefined' ? DashboardPage : null,
    'alerts':           null, // TODO: Phase 3
    'pending-approval': null, // TODO: Phase 3
    'hierarchy':        typeof HierarchyPage !== 'undefined' ? HierarchyPage : null,
    'equipment':        typeof EquipmentPage !== 'undefined' ? EquipmentPage : null,
    'loops':            typeof LoopsPage !== 'undefined' ? LoopsPage : null,
    'instruments':      typeof InstrumentsPage !== 'undefined' ? InstrumentsPage : null,
    'test-instruments': typeof TestInstrumentsPage !== 'undefined' ? TestInstrumentsPage : null,
    'schedule':         typeof SchedulePage !== 'undefined' ? SchedulePage : null,
    'calibrations':     typeof CalibrationsPage !== 'undefined' ? CalibrationsPage : null,
    'cra':              null, // TODO: Phase 5
    'reports':          typeof ReportsPage !== 'undefined' ? ReportsPage : null,
    'traceability':     null, // TODO: Phase 5
    'admin-users':      typeof AdminUsersPage !== 'undefined' ? AdminUsersPage : null,
    'audit-log':        typeof AuditLogPage !== 'undefined' ? AuditLogPage : null,
    'admin-config':     typeof AdminConfigPage !== 'undefined' ? AdminConfigPage : null,
  };

  const container = document.getElementById('page-container');

  async function loadPage(pageId) {
    // Update nav active state
    document.querySelectorAll('.nav-link').forEach(a => {
      a.classList.toggle('active', a.dataset.page === pageId);
    });

    const PageModule = pageRegistry[pageId];
    if (!PageModule || !PageModule.render) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-state-icon">🚧</div>
          <div class="empty-state-msg">Page coming soon</div>
          <div class="empty-state-sub">This page will be available in a future phase.</div>
        </div>`;
      return;
    }

    container.innerHTML = `<div class="loading-placeholder"><div class="spinner"></div><p>Loading...</p></div>`;
    try {
      await PageModule.render(container);
    } catch (err) {
      console.error('Page render error:', err);
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-state-icon">⚠</div>
          <div class="empty-state-msg">Error loading page</div>
          <div class="empty-state-sub">${escHtml(err.message)}</div>
        </div>`;
    }
  }

  function getPageFromHash() {
    const hash = window.location.hash.replace('#', '').trim();
    return hash || 'dashboard';
  }

  function navigate(pageId) {
    window.location.hash = pageId;
  }

  // Handle hash changes
  window.addEventListener('hashchange', () => {
    loadPage(getPageFromHash());
  });

  // Nav link clicks
  document.querySelectorAll('.nav-link[data-page]').forEach(a => {
    a.addEventListener('click', (e) => {
      e.preventDefault();
      navigate(a.dataset.page);
    });
  });

  // ── Initial KPI load ─────────────────────────────────
  async function refreshKPIs() {
    try {
      const summary = await API.schedule.summary();
      const total   = document.getElementById('kpi-total');
      const overdue = document.getElementById('kpi-overdue');
      const due30   = document.getElementById('kpi-due30');
      const badgeOv = document.getElementById('badge-overdue');
      const badgePd = document.getElementById('badge-pending');

      const totalCount = (summary.total_instruments || 0) + (summary.total_loops || 0);
      const overdueCount = (summary.overdue_loops || 0) + (summary.overdue_instruments || 0);

      if (total)   total.textContent   = totalCount;
      if (overdue) overdue.textContent = overdueCount;
      if (due30)   due30.textContent   = summary.due_30_days || 0;

      if (badgeOv) {
        badgeOv.textContent = overdueCount;
        badgeOv.style.display = overdueCount > 0 ? '' : 'none';
      }
      if (badgePd) {
        badgePd.textContent = summary.pending_approval || 0;
        badgePd.style.display = summary.pending_approval > 0 ? '' : 'none';
      }
    } catch (err) {
      console.warn('KPI refresh failed:', err.message);
    }
  }

  refreshKPIs();

  // ── Initial page load ────────────────────────────────
  loadPage(getPageFromHash());
})();
