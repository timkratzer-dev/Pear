/**
 * API wrapper — single source of truth for all fetch() calls.
 * All methods return parsed JSON or throw an Error with .message set.
 */
const API = (() => {
  const BASE = '/api';

  function getToken() {
    return sessionStorage.getItem('caltrack_token');
  }

  async function request(method, path, body = null) {
    const token = getToken();
    const headers = { 'Content-Type': 'application/json' };
    if (token) headers['X-Session-Token'] = token;

    const opts = { method, headers };
    if (body !== null) opts.body = JSON.stringify(body);

    const res = await fetch(BASE + path, opts);

    // Session expired
    if (res.status === 401) {
      sessionStorage.removeItem('caltrack_token');
      sessionStorage.removeItem('caltrack_user');
      window.location.href = '/login.html';
      throw new Error('Session expired');
    }

    let data;
    try { data = await res.json(); } catch { data = {}; }

    if (!res.ok) {
      throw Object.assign(new Error(data.error || `HTTP ${res.status}`), { code: data.code, status: res.status, data });
    }
    return data;
  }

  const get  = (path)        => request('GET',   path);
  const post = (path, body)  => request('POST',  path, body);
  const patch = (path, body) => request('PATCH', path, body);
  const del  = (path)        => request('DELETE', path);

  return {
    // Auth
    auth: {
      login:          (u, p)  => post('/auth/login', { username: u, password: p }),
      logout:         ()      => post('/auth/logout'),
      me:             ()      => get('/auth/me'),
      changePassword: (cur, nw) => post('/auth/change-password', { current_password: cur, new_password: nw }),
    },

    // Hierarchy
    hierarchy: {
      tree: () => get('/hierarchy'),
    },

    // Equipment
    equipment: {
      list:   (params = {}) => get('/equipment' + buildQueryString(params)),
      get:    (id)          => get(`/equipment/${id}`),
      create: (data)        => post('/equipment', data),
      update: (id, data)    => patch(`/equipment/${id}`, data),
    },

    // Loops
    loops: {
      list:    (params = {}) => get('/loops' + buildQueryString(params)),
      get:     (id)          => get(`/loops/${id}`),
      create:  (data)        => post('/loops', data),
      update:  (id, data)    => patch(`/loops/${id}`, data),
      approve: (id)          => post(`/loops/${id}/approve`),
      reject:  (id, reason)  => post(`/loops/${id}/reject`, { reason }),
    },

    // Instruments
    instruments: {
      list:    (params = {}) => get('/instruments' + buildQueryString(params)),
      get:     (id)          => get(`/instruments/${id}`),
      create:  (data)        => post('/instruments', data),
      update:  (id, data)    => patch(`/instruments/${id}`, data),
      approve: (id)          => post(`/instruments/${id}/approve`),
      reject:  (id, reason)  => post(`/instruments/${id}/reject`, { reason }),
    },

    // Test instruments
    testInstruments: {
      list:   (params = {}) => get('/test-instruments' + buildQueryString(params)),
      get:    (id)          => get(`/test-instruments/${id}`),
      create: (data)        => post('/test-instruments', data),
      update: (id, data)    => patch(`/test-instruments/${id}`, data),
    },

    // Calibrations
    calibrations: {
      list:     (params = {}) => get('/calibrations' + buildQueryString(params)),
      get:      (id)          => get(`/calibrations/${id}`),
      create:   (data)        => post('/calibrations', data),
      update:   (id, data)    => patch(`/calibrations/${id}`, data),
      complete: (id)          => post(`/calibrations/${id}/complete`),
      void:     (id, reason)  => post(`/calibrations/${id}/void`, { reason }),
    },

    // Schedule
    schedule: {
      summary:         () => get('/schedule/summary'),
      overdue:         () => get('/schedule/overdue'),
      upcoming:        (days = 30) => get(`/schedule/upcoming?days=${days}`),
      pendingApproval: () => get('/schedule/pending-approval'),
    },

    // Reports
    reports: {
      list:     () => get('/reports'),
      generate: (type, params) => post('/reports/generate', { report_type: type, parameters: params }),
      download: (id)           => `/api/reports/${id}/download`,
    },

    // Admin
    admin: {
      users:       {
        list:           ()            => get('/admin/users'),
        create:         (data)        => post('/admin/users', data),
        update:         (id, data)    => patch(`/admin/users/${id}`, data),
        deactivate:     (id)          => patch(`/admin/users/${id}/deactivate`),
        resetPassword:  (id, pw)      => patch(`/admin/users/${id}/reset-password`, { password: pw }),
      },
      auditLog: (params = {}) => get('/admin/audit-log' + buildQueryString(params)),
      config: {
        instrumentTypes:  () => get('/admin/config/instrument-types'),
        classifications:  () => get('/admin/config/classifications'),
        calStrategies:    () => get('/admin/config/cal-strategies'),
        manufacturers:    () => get('/admin/config/manufacturers'),
        addManufacturer:  (data) => post('/admin/config/manufacturers', data),
        locations:        () => get('/admin/config/locations'),
        addLocation:      (data) => post('/admin/config/locations', data),
        roles:            () => get('/admin/config/roles'),
      },
    },
  };
})();
