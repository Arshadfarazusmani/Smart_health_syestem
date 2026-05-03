/**
 * VitalAI — Auth helpers (shared across pages)
 */
function isLoggedIn() { return !!localStorage.getItem('token'); }
function getUser() {
  const u = localStorage.getItem('user');
  return u ? JSON.parse(u) : null;
}
function requireAuth() {
  if (!isLoggedIn()) { window.location.href = 'login.html'; }
}
function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  window.location.href = 'login.html';
}
