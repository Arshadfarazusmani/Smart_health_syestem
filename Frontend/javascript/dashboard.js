/**
 * VitalAI — Dashboard Controller
 */

// ── Auth guard ─────────────────────────────────────────────
const token = localStorage.getItem('token');
const userRaw = localStorage.getItem('user');
if (!token) { window.location.href = 'login.html'; }
let currentUser = userRaw ? JSON.parse(userRaw) : {};
let allMetrics = [];

// ── Toast ──────────────────────────────────────────────────
function toast(msg, type = 'info') {
  const c = document.getElementById('toasts');
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.innerHTML = `<span>${type==='success'?'✅':type==='error'?'❌':'ℹ️'}</span>${msg}`;
  c.appendChild(t);
  setTimeout(() => t.remove(), 4000);
}

// ── Tab navigation ─────────────────────────────────────────
function showTab(name) {
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById(`tab-${name}`).classList.add('active');
  document.getElementById(`nav-${name}`)?.classList.add('active');
  if (name === 'metrics') loadMetricsTable();
  if (name === 'predictions') loadPredictionHistory();
  if (name === 'recommendations') loadRecommendations();
  if (name === 'appointments') loadAppointments();
  if (name === 'profile') loadProfile();
}

function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
}

// ── Greeting ───────────────────────────────────────────────
function setGreeting() {
  const h = new Date().getHours();
  const g = h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening';
  document.getElementById('greeting-time').textContent = new Date().toLocaleDateString('en-US', { weekday:'long', year:'numeric', month:'long', day:'numeric' });
  document.getElementById('greeting-name').textContent = `${g}, ${currentUser.full_name?.split(' ')[0] || 'there'}! 👋`;
}

// ── Sidebar user info ──────────────────────────────────────
function updateSidebar() {
  const name = currentUser.full_name || 'User';
  document.getElementById('sidebar-name').textContent = name;
  document.getElementById('sidebar-email').textContent = currentUser.email || '';
  document.getElementById('sidebar-avatar').textContent = name.charAt(0).toUpperCase();
}

// ── Metric status helpers ──────────────────────────────────
function hrStatus(v) { return v<60?'Low':'>'||v>100?'High':'Normal'; }
function bpStatus(s) { return s>=140?'High':s>=130?'Elevated':s<90?'Low':'Normal'; }
function glucStatus(g) { return g>=200?'Very High':g>=126?'High':g>=100?'Pre-diabetic':'Normal'; }
function bmiStatus(b) { return b>=30?'Obese':b>=25?'Overweight':b<18.5?'Underweight':'Normal'; }
function stepsStatus(s) { return s>=10000?'Excellent':s>=7500?'Good':s>=5000?'Moderate':'Low'; }
function sleepStatus(s) { return s>=7&&s<=9?'Good':s<6?'Insufficient':s>9?'Too much':'Fair'; }
function statusClass(s) { return ['Normal','Good','Excellent'].includes(s)?'normal':['Low','High'].includes(s)?'warning':'danger'; }

// ── Update metric cards ────────────────────────────────────
function updateMetricCards(m) {
  if (!m) return;
  const set = (id, val, unit) => {
    const el = document.getElementById(id);
    if (el) el.textContent = val != null ? (typeof val === 'number' && !Number.isInteger(val) ? val.toFixed(1) : val) : '--';
  };
  set('m-hr', m.heart_rate);
  set('m-bp', m.bp_systolic && m.bp_diastolic ? `${m.bp_systolic}/${m.bp_diastolic}` : '--');
  set('m-gluc', m.blood_glucose);
  set('m-bmi', m.bmi);
  set('m-steps', m.steps ? m.steps.toLocaleString() : '--');
  set('m-sleep', m.sleep_hours);

  const statuses = [
    ['m-hr-s', m.heart_rate, hrStatus(m.heart_rate)],
    ['m-bp-s', m.bp_systolic, bpStatus(m.bp_systolic)],
    ['m-gluc-s', m.blood_glucose, glucStatus(m.blood_glucose)],
    ['m-bmi-s', m.bmi, bmiStatus(m.bmi)],
    ['m-steps-s', m.steps, stepsStatus(m.steps)],
    ['m-sleep-s', m.sleep_hours, sleepStatus(m.sleep_hours)],
  ];
  statuses.forEach(([id, val, status]) => {
    const el = document.getElementById(id);
    if (el && val != null) { el.textContent = status; el.className = `metric-status ${statusClass(status)}`; }
  });
}

// ── Update wellness score ──────────────────────────────────
function updateWellness(pred) {
  if (!pred) return;
  const score = pred.overall_score ?? pred.result?.overall_score;
  if (score == null) return;
  ['wellness-score', 'pred-overall'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.textContent = score.toFixed(0);
  });
  ['wellness-fill', 'pred-fill'].forEach(id => {
    const el = document.getElementById(id);
    if (el) setTimeout(() => el.style.width = `${score}%`, 100);
  });
  const label = score >= 80 ? '🟢 Excellent health' : score >= 60 ? '🟡 Good — some areas to improve' : '🔴 Attention needed — follow recommendations';
  ['wellness-label', 'pred-score-label'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.textContent = label;
  });

  // Risk mini badges
  const mini = document.getElementById('risk-mini');
  if (mini) {
    const risks = [
      { label: 'Diabetes', val: pred.diabetes_risk },
      { label: 'Hypertension', val: pred.hypertension_risk },
      { label: 'Cardio', val: pred.cardio_risk },
    ];
    mini.innerHTML = risks.map(r => r.val ? `<span class="badge badge-${r.val.toLowerCase()}">${r.label}: ${r.val}</span>` : '').join('');
  }

  // Prediction panel risk items
  const fields = [
    ['pred-diab-risk', 'pred-diab-conf', pred.diabetes_risk, pred.diabetes_conf],
    ['pred-hyp-risk',  'pred-hyp-conf',  pred.hypertension_risk, pred.hypertension_conf],
    ['pred-card-risk', 'pred-card-conf', pred.cardio_risk, pred.cardio_conf],
  ];
  fields.forEach(([rid, cid, risk, conf]) => {
    const re = document.getElementById(rid);
    const ce = document.getElementById(cid);
    if (re && risk) { re.textContent = risk; re.className = `risk-level ${risk}`; }
    if (ce && conf) ce.textContent = `${conf}% confidence`;
  });
}

// ── Load overview data ─────────────────────────────────────
async function loadDashboard() {
  const res = await API.get('/dashboard');
  if (!res || !res.ok) return;
  const { metrics, latest, prediction, recommendations } = res.data;
  allMetrics = metrics || [];
  if (latest) updateMetricCards(latest);
  if (prediction) { updateWellness(prediction); showPredResults(); }
  renderCharts(allMetrics);
  renderQuickRecs(recommendations || []);
  document.getElementById('loading-overlay').style.display = 'none';
}

function renderQuickRecs(recs) {
  const el = document.getElementById('quick-recs');
  if (!el) return;
  if (!recs.length) { el.innerHTML = '<div class="empty-state"><div class="empty-icon">💡</div><p>Run AI Analysis to get recommendations</p></div>'; return; }
  el.innerHTML = recs.slice(0, 3).map(r => `
    <div class="rec-item">
      <div class="rec-icon">${r.icon || '💡'}</div>
      <div class="rec-body">
        <div class="rec-title">${r.title}</div>
        <div class="rec-message">${r.message}</div>
        <div class="rec-meta"><span class="priority-dot ${r.priority}"></span><span class="badge badge-${r.priority}" style="font-size:10px">${r.priority}</span><span style="font-size:11px;color:var(--text-muted)">${r.category}</span></div>
      </div>
    </div>`).join('');
}

// ── Metrics Table ──────────────────────────────────────────
async function loadMetricsTable() {
  const res = await API.get('/health/metrics?per_page=50');
  if (!res || !res.ok) return;
  const metrics = res.data.metrics || [];
  const tbody = document.getElementById('metrics-table-body');
  if (!metrics.length) { tbody.innerHTML = '<tr><td colspan="8" style="text-align:center;padding:30px;color:var(--text-muted)">No readings yet. Log your first metric!</td></tr>'; return; }
  tbody.innerHTML = metrics.map(m => {
    const d = new Date(m.recorded_at);
    return `<tr>
      <td>${d.toLocaleDateString()} ${d.toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'})}</td>
      <td>${m.heart_rate ?? '--'} bpm</td>
      <td>${m.bp_systolic && m.bp_diastolic ? `${m.bp_systolic}/${m.bp_diastolic}` : '--'}</td>
      <td>${m.blood_glucose ?? '--'}</td>
      <td>${m.bmi ?? '--'}</td>
      <td>${m.steps ? m.steps.toLocaleString() : '--'}</td>
      <td>${m.sleep_hours ?? '--'}h</td>
      <td>${m.oxygen_saturation ?? '--'}%</td>
    </tr>`;
  }).join('');
}

// ── AI Analysis ────────────────────────────────────────────
async function runAnalysis() {
  const btn = document.getElementById('analysis-btn');
  if (btn) { btn.disabled = true; btn.innerHTML = '<span class="spinner"></span> Analyzing…'; }
  toast('Running AI analysis…', 'info');
  const res = await API.post('/predict', {});
  if (btn) { btn.disabled = false; btn.innerHTML = '🔬 Run New Analysis'; }
  if (!res || !res.ok) {
    toast(res?.data?.error || 'Analysis failed. Log some metrics first.', 'error');
    return;
  }
  const { prediction, result } = res.data;
  const combined = { ...prediction, ...result };
  updateWellness(combined);
  showPredResults();
  await loadDashboard();
  toast('AI analysis complete!', 'success');
  showTab('predictions');
  loadPredictionHistory();
  loadRecommendations();
}

function showPredResults() {
  const empty = document.getElementById('pred-empty');
  const results = document.getElementById('pred-results');
  if (empty) empty.style.display = 'none';
  if (results) results.style.display = 'block';
}

async function loadPredictionHistory() {
  const res = await API.get('/predict/history?limit=5');
  if (!res || !res.ok) return;
  const preds = res.data.predictions || [];
  const el = document.getElementById('pred-history-list');
  if (!el) return;
  if (!preds.length) { el.innerHTML = '<div class="empty-state"><div class="empty-icon">📋</div><p>No predictions yet</p></div>'; return; }
  el.innerHTML = preds.map(p => {
    const d = new Date(p.predicted_at);
    return `<div class="rec-item">
      <div class="rec-icon" style="font-size:16px">🤖</div>
      <div class="rec-body">
        <div class="rec-title" style="font-size:12px">${d.toLocaleDateString()} ${d.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})}</div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:4px">
          ${p.diabetes_risk ? `<span class="badge badge-${p.diabetes_risk.toLowerCase()}">Diabetes: ${p.diabetes_risk}</span>` : ''}
          ${p.hypertension_risk ? `<span class="badge badge-${p.hypertension_risk.toLowerCase()}">HTN: ${p.hypertension_risk}</span>` : ''}
          ${p.cardio_risk ? `<span class="badge badge-${p.cardio_risk.toLowerCase()}">Cardio: ${p.cardio_risk}</span>` : ''}
          ${p.overall_score != null ? `<span style="font-size:11px;color:var(--accent-cyan)">Score: ${p.overall_score}</span>` : ''}
        </div>
      </div>
    </div>`;
  }).join('');
}

// ── Recommendations ────────────────────────────────────────
async function loadRecommendations() {
  const res = await API.get('/recommendations?limit=20');
  if (!res || !res.ok) return;
  const recs = res.data.recommendations || [];
  const el = document.getElementById('all-recs');
  if (!el) return;
  if (!recs.length) { el.innerHTML = '<div class="empty-state"><div class="empty-icon">💡</div><p>Run AI Analysis to generate personalized recommendations</p></div>'; return; }
  el.innerHTML = recs.map(r => `
    <div class="rec-item" style="${r.is_read ? 'opacity:0.6' : ''}">
      <div class="rec-icon">${r.icon || '💡'}</div>
      <div class="rec-body" style="flex:1">
        <div class="rec-title">${r.title} ${r.is_read ? '<span style="font-size:11px;color:var(--text-muted)">(read)</span>' : ''}</div>
        <div class="rec-message">${r.message}</div>
        <div class="rec-meta">
          <span class="priority-dot ${r.priority}"></span>
          <span class="badge badge-${r.priority}" style="font-size:10px">${r.priority}</span>
          <span style="font-size:11px;color:var(--text-muted)">${r.category}</span>
          ${!r.is_read ? `<button class="btn btn-sm btn-outline" style="margin-left:auto;padding:3px 10px;font-size:11px" onclick="markRead(${r.id}, this)">✓ Mark Read</button>` : ''}
        </div>
      </div>
    </div>`).join('');
  renderQuickRecs(recs.filter(r => !r.is_read));
}

async function markRead(id, btn) {
  btn.disabled = true;
  await API.put(`/recommendations/${id}/read`, {});
  loadRecommendations();
}

// ── Appointments ───────────────────────────────────────────
async function loadAppointments() {
  const res = await API.get('/appointments');
  if (!res || !res.ok) return;
  const appts = res.data.appointments || [];
  const el = document.getElementById('appt-list');
  if (!el) return;
  if (!appts.length) { el.innerHTML = '<div class="empty-state"><div class="empty-icon">📅</div><p>No appointments scheduled yet</p></div>'; return; }
  el.innerHTML = appts.map(a => {
    const date = new Date(a.appointment_date + 'T00:00:00');
    const day = date.getDate();
    const month = date.toLocaleString('en',{month:'short'});
    return `<div class="appt-item">
      <div class="appt-date-box"><div class="appt-day">${day}</div><div class="appt-month">${month}</div></div>
      <div class="appt-info">
        <div class="appt-doctor">${a.doctor_name}</div>
        <div class="appt-specialty">${a.specialty || 'General'}</div>
        <div class="appt-time">🕐 ${a.appointment_time} ${a.location ? '· 📍 '+a.location : ''}</div>
        ${a.notes ? `<div style="font-size:11px;color:var(--text-muted);margin-top:4px">${a.notes}</div>` : ''}
      </div>
      <span class="appt-status ${a.status}">${a.status}</span>
      ${a.status === 'scheduled' ? `<button class="btn btn-sm btn-danger" style="margin-left:8px" onclick="cancelAppt(${a.id}, this)">Cancel</button>` : ''}
    </div>`;
  }).join('');
}

async function cancelAppt(id, btn) {
  btn.disabled = true;
  const res = await API.delete(`/appointments/${id}`);
  if (res?.ok) { toast('Appointment cancelled.', 'info'); loadAppointments(); }
  else { btn.disabled = false; toast('Failed to cancel.', 'error'); }
}

// ── Log Metric Modal ───────────────────────────────────────
function openLogModal() { document.getElementById('log-modal').classList.add('active'); }
function closeLogModal() { document.getElementById('log-modal').classList.remove('active'); }

async function submitMetric(e) {
  if (e && e.preventDefault) e.preventDefault();
  const btn = document.getElementById('log-btn');
  btn.disabled = true; btn.innerHTML = '<span class="spinner"></span>';
  const body = {
    heart_rate:        parseNum('l-hr'),
    bp_systolic:       parseNum('l-bps'),
    bp_diastolic:      parseNum('l-bpd'),
    blood_glucose:     parseNum('l-gluc'),
    bmi:               parseNum('l-bmi'),
    steps:             parseNum('l-steps'),
    sleep_hours:       parseNum('l-sleep'),
    calories_burned:   parseNum('l-cal'),
    oxygen_saturation: parseNum('l-spo2'),
    temperature:       parseNum('l-temp'),
    notes: document.getElementById('l-notes').value || null,
  };
  // Remove nulls
  Object.keys(body).forEach(k => body[k] == null && delete body[k]);
  const res = await API.post('/health/metrics', body);
  btn.disabled = false; btn.innerHTML = '💾 Save Reading';
  if (!res || !res.ok) { toast(res?.data?.error || 'Failed to save metric.', 'error'); return; }
  closeLogModal();
  toast('Health metric saved!', 'success');
  document.getElementById('log-form').reset();
  await loadDashboard();
}

function parseNum(id) {
  const v = document.getElementById(id)?.value;
  return v ? parseFloat(v) : null;
}

// ── Appointment Modal ──────────────────────────────────────
function openApptModal() { document.getElementById('appt-modal').classList.add('active'); }
function closeApptModal() { document.getElementById('appt-modal').classList.remove('active'); }

async function submitAppt(e) {
  if (e && e.preventDefault) e.preventDefault();
  const btn = document.getElementById('appt-save-btn');
  btn.disabled = true; btn.innerHTML = '<span class="spinner"></span>';
  const body = {
    doctor_name:      document.getElementById('a-doctor').value,
    specialty:        document.getElementById('a-spec').value || null,
    appointment_date: document.getElementById('a-date').value,
    appointment_time: document.getElementById('a-time').value,
    location:         document.getElementById('a-loc').value || null,
    notes:            document.getElementById('a-notes').value || null,
  };
  const res = await API.post('/appointments', body);
  btn.disabled = false; btn.innerHTML = '📅 Schedule';
  if (!res || !res.ok) { toast(res?.data?.error || 'Failed to schedule.', 'error'); return; }
  closeApptModal();
  toast('Appointment scheduled!', 'success');
  document.getElementById('appt-form').reset();
  loadAppointments();
}

// ── Profile ────────────────────────────────────────────────
function loadProfile() {
  const u = currentUser;
  if (!u) return;
  document.getElementById('prof-name').value   = u.full_name || '';
  document.getElementById('prof-email').value  = u.email || '';
  document.getElementById('prof-age').value    = u.age || '';
  document.getElementById('prof-gender').value = u.gender || '';
  document.getElementById('prof-height').value = u.height_cm || '';
  document.getElementById('prof-weight').value = u.weight_kg || '';
  document.getElementById('prof-blood').value  = u.blood_type || '';
}

async function saveProfile(e) {
  e.preventDefault();
  const body = {
    full_name:  document.getElementById('prof-name').value,
    age:        parseNum('prof-age'),
    gender:     document.getElementById('prof-gender').value || null,
    height_cm:  parseNum('prof-height'),
    weight_kg:  parseNum('prof-weight'),
    blood_type: document.getElementById('prof-blood').value || null,
  };
  const res = await API.put('/auth/me', body);
  if (!res || !res.ok) { toast(res?.data?.error || 'Failed to save.', 'error'); return; }
  currentUser = res.data.user;
  localStorage.setItem('user', JSON.stringify(currentUser));
  updateSidebar();
  toast('Profile saved!', 'success');
}

// ── Logout ─────────────────────────────────────────────────
function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  window.location.href = 'login.html';
}

// ── Close modals on backdrop click ────────────────────────
document.querySelectorAll('.modal-overlay').forEach(o => {
  o.addEventListener('click', e => { if (e.target === o) o.classList.remove('active'); });
});

// ── Init ──────────────────────────────────────────────────
setGreeting();
updateSidebar();
loadDashboard();
