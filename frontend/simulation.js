/**
 * Fusion Observatory · Live Tokamak Simulation Controller
 *
 * Implements a clean, presentation-quality scientific control dashboard:
 * - 3D procedural Tokamak visualization (Three.js) matching Reference 1
 * - Real-time simulation state driving 3D plasma, field lines, and particles
 * - 7-step startup progression with checkmarks
 * - 6 compact operator controls
 * - 8 key plasma parameters in a 2x4 grid
 * - Single switchable real-time diagnostic graph
 * - Linear energy flow balance
 *
 * All values derive from the continuous reduced-order ODE model.
 */

import { Tokamak3D } from './tokamak3d.js';

const $ = id => document.getElementById(id);

// ---- API Helpers ----
async function api(path) {
  const r = await fetch(path, {cache: 'no-store'});
  return r.json();
}

async function post(path, body = {}) {
  const r = await fetch(path, {
    method: 'POST',
    cache: 'no-store',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body),
  });
  return r.json();
}

// ---- Global State ----
let pollTimer = null;
let running = false;
let lastState = null;
let activeTraceKey = 'T'; // Default graph: Temperature
let tokamak3D = null;
let simulationHistory = []; // Real historical time-series samples: {time, temperature, density, plasmaCurrent, fusionPower}

// Trace configurations for the single live graph
const TRACE_CONFIGS = {
  'T':             {key: 'temperature',   label: 'Temperature',     unit: ' keV',         color: '#ea580c', defaultMax: 10,  digits: 2},
  'temperature':   {key: 'temperature',   label: 'Temperature',     unit: ' keV',         color: '#ea580c', defaultMax: 10,  digits: 2},
  'n':             {key: 'density',       label: 'Density',         unit: ' × 10²⁰ m⁻³',  color: '#2563eb', defaultMax: 2.0, digits: 2},
  'density':       {key: 'density',       label: 'Density',         unit: ' × 10²⁰ m⁻³',  color: '#2563eb', defaultMax: 2.0, digits: 2},
  'Ip':            {key: 'plasmaCurrent', label: 'Plasma Current',  unit: ' MA',          color: '#0891b2', defaultMax: 2.0, digits: 2},
  'plasmaCurrent': {key: 'plasmaCurrent', label: 'Plasma Current',  unit: ' MA',          color: '#0891b2', defaultMax: 2.0, digits: 2},
  'Pfus':          {key: 'fusionPower',   label: 'Fusion Power',    unit: ' MW',          color: '#d97706', defaultMax: 20,  digits: 1},
  'fusionPower':   {key: 'fusionPower',   label: 'Fusion Power',    unit: ' MW',          color: '#d97706', defaultMax: 20,  digits: 1},
};

// ---- Formatting ----
function fmt(v, d = 1) {
  if (v === null || v === undefined) return '—';
  return typeof v === 'number' && Number.isFinite(v) ? v.toFixed(d) : '∞';
}

function formatReadout(v, digits = 2) {
  if (v === null || v === undefined) return '0.00';
  if (!Number.isFinite(v)) return '—';
  if (v === 0) return '0.00';
  if (Math.abs(v) < 0.001) return v.toExponential(1);
  if (Math.abs(v) < 0.01) return v.toFixed(3);
  return v.toFixed(digits);
}

function getMetricFromState(s, key) {
  if (!s) return 0;
  if (key === 'temperature') return Number(s.temperature) || 0;
  if (key === 'density') return Number(s.density) || 0;
  if (key === 'plasmaCurrent') return (Number(s.plasma_current) || 0) / 1e6;
  if (key === 'fusionPower') return (Number(s.fusion_power) || 0) / 1e6;
  return 0;
}

// ---- Operator Controls Map ----
const CONTROL_MAP = {
  'ctrl-fuel':    {key: 'fuel_rate',             unit: '×10²⁰/s', display: 'fuel-value',    mult: 1,   digits: 1},
  'ctrl-heating': {key: 'heating_power',         unit: 'MW',      display: 'heating-value', mult: 1e6, digits: 1},
  'ctrl-bt':      {key: 'toroidal_field_target', unit: 'T',       display: 'bt-value',      mult: 1,   digits: 2},
  'ctrl-ip':      {key: 'plasma_current_target', unit: 'MA',      display: 'ip-value',      mult: 1e6, digits: 2},
  'ctrl-dh':      {key: 'position_horizontal',   unit: 'm',       display: 'dh-value',      mult: 1,   digits: 3},
  'ctrl-dv':      {key: 'position_vertical',     unit: 'm',       display: 'dv-value',      mult: 1,   digits: 3},
};

function sendControl(inputId) {
  const cfg = CONTROL_MAP[inputId];
  const el = $(inputId);
  if (!el || !cfg) return;
  const raw = parseFloat(el.value);
  const displayEl = $(cfg.display);
  if (displayEl) {
    displayEl.textContent = raw.toFixed(cfg.digits) + ' ' + cfg.unit;
  }
  // Immediate visual feedback for Heating Power in Energy Flow panel
  if (inputId === 'ctrl-heating') {
    const efHeating = $('ef-heating');
    if (efHeating) efHeating.textContent = raw.toFixed(1) + ' MW';
  }
  post('/api/sim/controls', {[cfg.key]: raw * cfg.mult});
}

// Bind all range inputs
for (const [inputId] of Object.entries(CONTROL_MAP)) {
  const el = $(inputId);
  if (el) {
    el.addEventListener('input', () => sendControl(inputId));
  }
}

// ---- Action Buttons ----
$('btn-start').onclick = async () => {
  if (!running) {
    if (lastState && lastState.paused) {
      await post('/api/sim/resume');
    } else {
      await post('/api/sim/start');
    }
    running = true;
    updateButtons();
    startPolling();
  } else {
    await post('/api/sim/pause');
    running = false;
    updateButtons();
  }
};

$('btn-pause').onclick = async () => {
  if (running) {
    await post('/api/sim/pause');
    running = false;
    updateButtons();
  } else if (lastState && lastState.paused) {
    await post('/api/sim/resume');
    running = true;
    updateButtons();
    startPolling();
  }
};

$('btn-stop').onclick = async () => {
  await post('/api/sim/stop');
  running = false;
  updateButtons();
};

$('btn-reset').onclick = async () => {
  await post('/api/sim/reset');
  running = false;
  // Reset slider positions to zero
  for (const [inputId] of Object.entries(CONTROL_MAP)) {
    const slider = $(inputId);
    if (slider) {
      slider.value = 0;
      sendControl(inputId);
    }
  }
  clearGraph();
  if (tokamak3D) {
    tokamak3D.resetCamera();
  }
  updateButtons();
  const snap = await api('/api/sim/state');
  render(snap);
};

function updateButtons() {
  const startBtn = $('btn-start');
  const pauseBtn = $('btn-pause');
  const stopBtn = $('btn-stop');
  const resetBtn = $('btn-reset');
  const liveDot = $('live-indicator');
  const connText = $('connection');

  if (startBtn) {
    startBtn.textContent = running ? 'Pause' : (lastState && lastState.paused ? 'Resume' : 'Start Simulation');
    startBtn.className = running ? 'btn btn-secondary' : 'btn btn-primary';
  }

  if (pauseBtn) {
    pauseBtn.disabled = !running && (!lastState || !lastState.paused);
    pauseBtn.textContent = lastState && lastState.paused ? 'Resume' : 'Pause';
  }

  if (stopBtn) {
    stopBtn.disabled = !running && (!lastState || lastState.time === 0);
  }

  if (resetBtn) {
    resetBtn.disabled = false;
  }

  if (liveDot && connText) {
    if (running) {
      liveDot.style.background = '#16a34a';
      connText.textContent = 'LIVE SIMULATION';
    } else if (lastState && lastState.paused) {
      liveDot.style.background = '#f59e0b';
      connText.textContent = 'PAUSED';
    } else {
      liveDot.style.background = '#94a3b8';
      connText.textContent = (lastState && lastState.time > 0) ? 'STOPPED' : 'STANDBY';
    }
  }
}

// ---- Viewport Segmented Control & Toggles ----
$('view-section').onclick = () => {
  $('view-section').classList.add('active');
  $('view-section').setAttribute('aria-selected', 'true');
  $('view-toroidal').classList.remove('active');
  $('view-toroidal').setAttribute('aria-selected', 'false');
  if (tokamak3D) tokamak3D.setViewMode('section');
};

$('view-toroidal').onclick = () => {
  $('view-section').classList.remove('active');
  $('view-section').setAttribute('aria-selected', 'false');
  $('view-toroidal').classList.add('active');
  $('view-toroidal').setAttribute('aria-selected', 'true');
  if (tokamak3D) tokamak3D.setViewMode('3d');
};

$('field-toggle').onchange = () => {
  if (tokamak3D) tokamak3D.setFieldLinesVisible($('field-toggle').checked);
};

const particlesToggle = $('particles-toggle');
if (particlesToggle) {
  particlesToggle.onchange = () => {
    if (tokamak3D) tokamak3D.setParticlesVisible(particlesToggle.checked);
  };
}

// ---- Single Live Graph Tab Selector ----
document.querySelectorAll('.graph-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.graph-tab').forEach(t => {
      t.classList.remove('active');
      t.setAttribute('aria-selected', 'false');
    });
    tab.classList.add('active');
    tab.setAttribute('aria-selected', 'true');
    activeTraceKey = tab.getAttribute('data-trace');
    renderSingleGraph(simulationHistory);
  });
});

// ---- Continuous Polling Loop ----
function startPolling() {
  if (pollTimer) return;
  pollTimer = setInterval(async () => {
    try {
      const snap = await api('/api/sim/state');
      render(snap);
      if (!snap.state.running) {
        running = false;
        updateButtons();
      }
    } catch (e) {
      const conn = $('connection');
      if (conn) conn.textContent = 'CONNECTING...';
    }
  }, 40); // 25 fps polling
}

function stopPolling() {
  clearInterval(pollTimer);
  pollTimer = null;
}

// ---- Chart History Ingestion ----
function updateChartHistory(s, snap) {
  const lastSampleTime = (simulationHistory.length > 0) ? simulationHistory[simulationHistory.length - 1].time : -1;

  // Ingest snap history if local history is empty or if simulation time jumped backwards (preset change)
  if (snap.history && snap.history.length > 0 && (simulationHistory.length === 0 || s.time < lastSampleTime)) {
    simulationHistory = snap.history.map(h => ({
      time: Number(h.t) || 0,
      temperature: Number(h.T) || 0,
      density: Number(h.n) || 0,
      plasmaCurrent: (Number(h.Ip) || 0) / 1e6, // MA
      fusionPower: (Number(h.Pfus) || 0) / 1e6,  // MW
    }));
    return;
  }

  // When simulation is running and not paused, create a historical sample for this simulation tick
  if (s.running && !s.paused) {
    if (s.time > lastSampleTime + 0.002) {
      simulationHistory.push({
        time: Number(s.time) || 0,
        temperature: Number(s.temperature) || 0,
        density: Number(s.density) || 0,
        plasmaCurrent: (Number(s.plasma_current) || 0) / 1e6, // MA
        fusionPower: (Number(s.fusion_power) || 0) / 1e6,     // MW
      });

      // Keep approximately the latest 60–120 seconds of history so the chart remains performant
      const minKeepTime = s.time - 120.0;
      while (simulationHistory.length > 10 && simulationHistory[0].time < minKeepTime) {
        simulationHistory.shift();
      }
    }
  }
}

// Bind preset buttons
document.querySelectorAll('.preset-btn').forEach(btn => {
  btn.addEventListener('click', async () => {
    const presetName = btn.getAttribute('data-preset');
    if (!presetName) return;
    const snap = await post('/api/sim/preset', {preset: presetName});
    if (snap.history) {
      simulationHistory = snap.history.map(h => ({
        time: Number(h.t) || 0,
        temperature: Number(h.T) || 0,
        density: Number(h.n) || 0,
        plasmaCurrent: (Number(h.Ip) || 0) / 1e6,
        fusionPower: (Number(h.Pfus) || 0) / 1e6,
      }));
    }
    running = snap.state.running;
    updateButtons();
    render(snap);
    if (running) startPolling();
  });
});

// Sync sliders to simulation state targets
function syncSlidersToState(s) {
  if (!s) return;
  const setVal = (id, val, digits, unit) => {
    const el = $(id);
    const cfg = CONTROL_MAP[id];
    if (el && cfg) {
      el.value = val;
      const displayEl = $(cfg.display);
      if (displayEl) displayEl.textContent = Number(val).toFixed(digits) + ' ' + unit;
    }
  };
  setVal('ctrl-fuel', s.fuel_rate, 1, '×10²⁰/s');
  setVal('ctrl-heating', s.heating_power / 1e6, 1, 'MW');
  setVal('ctrl-bt', s.toroidal_field_target, 2, 'T');
  setVal('ctrl-ip', s.plasma_current_target / 1e6, 2, 'MA');
  setVal('ctrl-dh', s.position_horizontal, 3, 'm');
  setVal('ctrl-dv', s.position_vertical, 3, 'm');
}

// ---- Main Render Function ----
function render(snap) {
  if (!snap || !snap.state) return;
  const s = snap.state;
  lastState = s;

  // 1. Left Panel: Machine State & Stage Colors
  const stageName = s.stage || 'IDLE';
  const stageClass = 'stage-' + stageName.toLowerCase();
  
  const stageEl = $('machine-stage');
  if (stageEl) {
    stageEl.textContent = stageName.replace(/_/g, ' ');
    stageEl.className = 'state-name ' + stageClass;
  }

  $('sim-time').textContent = fmt(s.time, 2) + ' s';

  const stab = s.stability ?? 1;
  const stabPct = Math.min(100, Math.max(0, Math.round(stab * 100)));
  $('stability-value').textContent = stabPct + '%';

  const stabFill = $('stability-fill');
  if (stabFill) {
    stabFill.style.width = stabPct + '%';
    stabFill.className = 'stability-fill' + (stab < 0.3 ? ' danger' : stab < 0.6 ? ' warning' : '');
  }

  // Confinement & Vacuum Quality Readouts
  const confEl = $('confinement-value');
  if (confEl) confEl.textContent = Math.round((s.confinement_quality || 0) * 100) + '%';
  const vacEl = $('vacuum-quality-value');
  if (vacEl) vacEl.textContent = Math.round((s.vacuum_quality ?? 1) * 100) + '%';

  // Preset Info & Badges
  const activePreset = s.preset || 'IDLE';
  const presetBadge = $('preset-badge');
  if (presetBadge) {
    presetBadge.textContent = activePreset.replace(/_/g, ' ');
    presetBadge.className = 'preset-badge ' + 'stage-' + activePreset.toLowerCase();
  }

  const customTag = $('customized-indicator');
  if (customTag) {
    customTag.hidden = !s.preset_customized;
  }

  const presetDesc = $('preset-desc');
  if (presetDesc && s.preset_description) {
    presetDesc.textContent = s.preset_description;
  }

  // Highlight active preset button
  document.querySelectorAll('.preset-btn').forEach(btn => {
    const isCurrent = btn.getAttribute('data-preset') === activePreset;
    btn.classList.toggle('active', isCurrent);
  });

  // Sync sliders to state targets if preset changed or not manually dragging
  if (!document.activeElement || !document.activeElement.id.startsWith('ctrl-')) {
    syncSlidersToState(s);
  }

  // 2. 7-Step Startup Sequence
  updateStartupStepper(s);

  // 3. Center Tokamak 3D Visualization
  if (tokamak3D) {
    tokamak3D.updateState(s);
  }

  // 4. Key Plasma Parameters (8 metrics in 2x4 grid)
  updateKeyParameters(s);

  // 5. Energy Flow Chain
  updateEnergyFlow(s);

  // 6. Single Live Diagnostic Graph (connected to real simulation state)
  updateChartHistory(s, snap);
  renderSingleGraph(simulationHistory);
}

// ---- 7-Step Startup Stepper ----
const CHECK_SVG = `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>`;

function getStartupStep(s) {
  if (!s.running && s.time === 0) return 0; // Idle
  if (!s.running && s.time > 0) return 0;   // Stopped
  if (s.density < 0.01 && s.temperature < 0.01 && s.fuel_rate <= 0) return 1; // 1. Vacuum
  if (s.fuel_rate > 0 && s.density < 0.05 && s.temperature < 0.05) return 2;  // 2. Fuel Injection
  if (s.density >= 0.05 && s.temperature < 0.15) return 3;                     // 3. Plasma Formation
  if (s.heating_power > 0 && s.temperature < 3.0) return 4;                    // 4. Heating
  if (s.confinement_quality > 0.2 && s.temperature >= 1.0 && s.fusion_power < 1e5) return 5; // 5. Magnetic Confinement
  if (s.fusion_power >= 1e5 && s.fusion_power < 10e6) return 6;                // 6. Fusion
  return 7; // 7. Steady State
}

function updateStartupStepper(s) {
  const currentStep = getStartupStep(s);
  const items = document.querySelectorAll('.step-item');

  items.forEach((item, idx) => {
    const stepNum = idx + 1;
    const badge = item.querySelector('.step-badge');

    if (currentStep > stepNum) {
      item.className = 'step-item completed';
      if (badge) badge.innerHTML = CHECK_SVG;
    } else if (currentStep === stepNum) {
      item.className = 'step-item active';
      if (badge) badge.textContent = stepNum;
    } else {
      item.className = 'step-item';
      if (badge) badge.textContent = stepNum;
    }
  });
}

// ---- Key Plasma Parameters (2x4 Grid) ----
function updateKeyParameters(s) {
  // Temperature
  $('d-temp').textContent = fmt(s.temperature, 1) + ' keV';
  // Density
  $('d-dens').textContent = fmt(s.density, 1) + ' × 10²⁰ m⁻³';
  // Plasma Current
  $('d-ip').textContent = fmt((s.plasma_current || 0) / 1e6, 1) + ' MA';
  // Toroidal Field
  $('d-bt').textContent = fmt(s.toroidal_field, 1) + ' T';
  // Poloidal Field
  $('d-bp').textContent = fmt(s.poloidal_field, 1) + ' T';
  // Fusion Power
  $('d-pfus').textContent = fmt((s.fusion_power || 0) / 1e6, 0) + ' MW';
  // Radiated Power
  $('d-prad').textContent = fmt((s.radiated_power || 0) / 1e6, 0) + ' MW';
  // Fusion Rate
  $('d-rate').textContent = fmt(s.fusion_rate, 1) + ' × 10¹⁷ /s';
}

// ---- Energy Flow ----
function updateEnergyFlow(s) {
  const heatingMW = (s.heating_power || 0) / 1e6;
  const fusionMW = (s.fusion_power || 0) / 1e6;
  const lossesMW = ((s.radiated_power || 0) + (s.transport_losses || 0)) / 1e6;

  $('ef-heating').textContent = fmt(heatingMW, 1) + ' MW';
  $('ef-temperature').textContent = fmt(s.temperature, 1) + ' keV';
  $('ef-fusion').textContent = fmt(fusionMW, 1) + ' MW';
  $('ef-losses').textContent = fmt(lossesMW, 1) + ' MW';

  // Subtle animated flow indicator connecting the energy balance steps
  const isFlowing = s.running && !s.paused && (heatingMW > 0 || fusionMW > 0 || lossesMW > 0);
  document.querySelectorAll('.flow-arrow').forEach((arrow, i) => {
    arrow.classList.toggle('flowing', isFlowing);
    arrow.style.animationDelay = (i * 0.35) + 's';
  });
}

// ---- Single Live Diagnostic Graph Canvas ----
function clearGraph() {
  simulationHistory = [];
  const canvas = $('graph-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const cfg = TRACE_CONFIGS[activeTraceKey] || TRACE_CONFIGS['T'];
  const valEl = $('graph-current-val');
  if (valEl) {
    valEl.textContent = '0.00' + cfg.unit;
    valEl.style.color = cfg.color;
  }
}

function renderSingleGraph(history) {
  const canvas = $('graph-canvas');
  if (!canvas) return;

  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  const targetW = Math.round((rect.width || 600) * dpr);
  const targetH = Math.round((rect.height || 150) * dpr);
  if (canvas.width !== targetW || canvas.height !== targetH) {
    canvas.width = targetW;
    canvas.height = targetH;
  }

  const ctx = canvas.getContext('2d');
  const W = canvas.width;
  const H = canvas.height;

  const cfg = TRACE_CONFIGS[activeTraceKey] || TRACE_CONFIGS['T'];
  const pad = {l: 52 * dpr, r: 16 * dpr, t: 14 * dpr, b: 24 * dpr};
  const plotW = W - pad.l - pad.r;
  const plotH = H - pad.t - pad.b;

  ctx.clearRect(0, 0, W, H);

  // Background
  ctx.fillStyle = '#f8fafc';
  ctx.fillRect(0, 0, W, H);

  // Rolling 60-second time window (keeps latest 60–120s of history)
  const tEnd = (history && history.length > 0) ? history[history.length - 1].time : (lastState ? lastState.time : 0);
  const windowDuration = 60.0;
  const tStart = Math.max(0, tEnd - windowDuration);
  const tSpan = Math.max(windowDuration, tEnd - tStart);

  // Filter history points within the time window
  const pts = history ? history.filter(pt => pt.time >= tStart - 0.5) : [];

  // Determine dynamic Y-axis max based on visible data
  let maxInWindow = 0;
  for (const pt of pts) {
    const v = pt[cfg.key] || 0;
    if (v > maxInWindow) maxInWindow = v;
  }
  let yMax = cfg.defaultMax;
  if (maxInWindow > yMax * 0.82) {
    yMax = (maxInWindow <= 5) ? Math.ceil(maxInWindow * 1.3 * 10) / 10 : Math.ceil(maxInWindow * 1.25);
  }

  // Horizontal Grid Lines & Y-Axis Labels
  ctx.strokeStyle = '#e2e8f0';
  ctx.lineWidth = 1 * dpr;
  const yDivs = 3;
  for (let i = 0; i <= yDivs; i++) {
    const y = pad.t + (plotH / yDivs) * i;
    ctx.beginPath();
    ctx.moveTo(pad.l, y);
    ctx.lineTo(W - pad.r, y);
    ctx.stroke();

    const val = (yMax * (1 - i / yDivs));
    ctx.fillStyle = '#94a3b8';
    ctx.font = `${Math.round(9 * dpr)}px "JetBrains Mono", monospace`;
    ctx.textAlign = 'right';
    const labelStr = (val >= 100) ? val.toFixed(0) : (val >= 10) ? val.toFixed(1) : val.toFixed(cfg.digits > 1 ? 1 : 0);
    ctx.fillText(labelStr, pad.l - 6 * dpr, y + 3 * dpr);
  }

  // Vertical Time Grid Lines & X-Axis Labels
  const tStep = 15.0; // 15-second intervals across 60s window
  const firstTick = Math.ceil(tStart / tStep) * tStep;
  ctx.textAlign = 'center';
  for (let t = firstTick; t <= tStart + tSpan + 0.1; t += tStep) {
    const x = pad.l + ((t - tStart) / tSpan) * plotW;
    ctx.beginPath();
    ctx.moveTo(x, pad.t);
    ctx.lineTo(x, pad.t + plotH);
    ctx.stroke();

    ctx.fillStyle = '#94a3b8';
    ctx.fillText(t.toFixed(0) + 's', x, H - pad.b + 14 * dpr);
  }

  // Draw Time Series Curve
  let lastX = pad.l, lastY = pad.t + plotH, lastVal = 0;
  if (pts.length >= 2) {
    ctx.save();
    ctx.beginPath();
    ctx.rect(pad.l, pad.t, plotW, plotH);
    ctx.clip();

    // Subtle area gradient fill underneath the curve
    const grad = ctx.createLinearGradient(0, pad.t, 0, pad.t + plotH);
    grad.addColorStop(0, cfg.color + '26'); // 15% opacity
    grad.addColorStop(1, cfg.color + '02'); // 1% opacity

    ctx.beginPath();
    pts.forEach((pt, idx) => {
      const val = pt[cfg.key] || 0;
      const x = pad.l + ((pt.time - tStart) / tSpan) * plotW;
      const yNorm = Math.min(1, Math.max(0, val / yMax));
      const y = pad.t + (1 - yNorm) * plotH;

      if (idx === 0) {
        ctx.moveTo(x, pad.t + plotH);
        ctx.lineTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }

      if (idx === pts.length - 1) {
        lastX = x;
        lastY = y;
        lastVal = val;
        ctx.lineTo(x, pad.t + plotH);
        ctx.closePath();
      }
    });
    ctx.fillStyle = grad;
    ctx.fill();

    // Main line stroke
    ctx.beginPath();
    pts.forEach((pt, idx) => {
      const val = pt[cfg.key] || 0;
      const x = pad.l + ((pt.time - tStart) / tSpan) * plotW;
      const yNorm = Math.min(1, Math.max(0, val / yMax));
      const y = pad.t + (1 - yNorm) * plotH;

      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });

    ctx.strokeStyle = cfg.color;
    ctx.lineWidth = 2 * dpr;
    ctx.lineJoin = 'round';
    ctx.stroke();

    // Endpoint dot indicator
    ctx.fillStyle = cfg.color;
    ctx.beginPath();
    ctx.arc(lastX, lastY, 3.5 * dpr, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  } else if (lastState) {
    lastVal = getMetricFromState(lastState, cfg.key);
  }

  // Current Value Readout badge in top-right
  const valEl = $('graph-current-val');
  if (valEl) {
    valEl.textContent = formatReadout(lastVal, cfg.digits) + cfg.unit;
    valEl.style.color = cfg.color;
  }
}

// ---- Initialization on Page Load ----
window.addEventListener('DOMContentLoaded', async () => {
  // Initialize 3D Tokamak Model
  const mount = $('tokamak-3d-mount');
  if (mount) {
    try {
      tokamak3D = new Tokamak3D(mount);
    } catch (e) {
      console.error('Failed to initialize Tokamak3D:', e);
    }
  }

  try {
    const snap = await api('/api/sim/state');
    render(snap);
    if (snap.state && snap.state.running) {
      running = true;
      updateButtons();
      startPolling();
    }
  } catch (err) {
    console.warn('Initial state fetch error:', err);
  }
});
