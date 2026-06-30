const DashboardPage = {
  async render(container) {
    let summary = {};
    try { summary = await API.schedule.summary(); } catch {}

    const total   = (summary.total_instruments || 0) + (summary.total_loops || 0);
    const overdue = (summary.overdue_loops || 0) + (summary.overdue_instruments || 0);

    container.innerHTML = `
      <div class="page-header">
        <div>
          <div class="page-title">◈ Dashboard</div>
          <div class="page-subtitle">Calibration management overview</div>
        </div>
      </div>

      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-card-label">Total Instruments</div>
          <div class="kpi-card-value">${summary.total_instruments || 0}</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-card-label">Total Loops</div>
          <div class="kpi-card-value">${summary.total_loops || 0}</div>
        </div>
        <div class="kpi-card danger">
          <div class="kpi-card-label">Overdue</div>
          <div class="kpi-card-value">${overdue}</div>
        </div>
        <div class="kpi-card warn">
          <div class="kpi-card-label">Due 30 Days</div>
          <div class="kpi-card-value">${summary.due_30_days || 0}</div>
        </div>
        <div class="kpi-card info">
          <div class="kpi-card-label">Pending Approval</div>
          <div class="kpi-card-value">${summary.pending_approval || 0}</div>
        </div>
        <div class="kpi-card teal">
          <div class="kpi-card-label">Compliance</div>
          <div class="kpi-card-value">${fmtPct(summary.compliance_rate_pct)}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-title">System Status</div>
        <p class="text-muted" style="font-size:13px;">
          More dashboard charts and activity feed will be available once asset data is loaded (Phase 3).
        </p>
      </div>
    `;
  }
};
