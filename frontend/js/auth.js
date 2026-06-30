/**
 * Auth helpers — session storage, current user, permission checks.
 */
const Auth = (() => {
  function getToken()   { return sessionStorage.getItem('caltrack_token'); }
  function getUser()    {
    try { return JSON.parse(sessionStorage.getItem('caltrack_user') || 'null'); }
    catch { return null; }
  }
  function isLoggedIn() { return !!getToken() && !!getUser(); }

  function setSession(token, user) {
    sessionStorage.setItem('caltrack_token', token);
    sessionStorage.setItem('caltrack_user', JSON.stringify(user));
  }

  function clearSession() {
    sessionStorage.removeItem('caltrack_token');
    sessionStorage.removeItem('caltrack_user');
  }

  async function logout() {
    try { await API.auth.logout(); } catch {}
    clearSession();
    window.location.href = '/login.html';
  }

  function hasPermission(perm) {
    const user = getUser();
    return !!(user && user.permissions && user.permissions[perm]);
  }

  function isAdmin()      { return getUser()?.role === 'admin'; }
  function isQuality()    { return ['admin','quality'].includes(getUser()?.role); }
  function isEngineering(){ return ['admin','engineering'].includes(getUser()?.role); }
  function isTechnician() { return ['admin','technician'].includes(getUser()?.role); }

  // Called on app init — redirects to login if not authenticated
  async function requireAuth() {
    if (!isLoggedIn()) {
      window.location.href = '/login.html';
      return null;
    }
    // Verify token is still valid
    try {
      const me = await API.auth.me();
      // Update stored user with fresh data from server
      const stored = getUser();
      const updated = { ...stored, ...me, role: me.role, permissions: me.role_permissions };
      sessionStorage.setItem('caltrack_user', JSON.stringify(updated));
      return updated;
    } catch {
      clearSession();
      window.location.href = '/login.html';
      return null;
    }
  }

  return {
    getToken, getUser, isLoggedIn, setSession, clearSession,
    logout, hasPermission,
    isAdmin, isQuality, isEngineering, isTechnician,
    requireAuth,
  };
})();
