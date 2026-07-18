const chat = document.querySelector('#chat');
const form = document.querySelector('#composer');
const input = document.querySelector('#message-input');
const status = document.querySelector('#status');
const voiceButton = document.querySelector('#voice-button');
const confirmDialog = document.querySelector('#confirm-dialog');
const appsDialog = document.querySelector('#apps-dialog');
const musicDialog = document.querySelector('#music-dialog');
const timersDialog = document.querySelector('#timers-dialog');
const systemDialog = document.querySelector('#system-dialog');
const filesDialog = document.querySelector('#files-dialog');
const documentDialog = document.querySelector('#document-dialog');
const cameraDialog = document.querySelector('#camera-dialog');
const alarmDialog = document.querySelector('#alarm-dialog');
const securityDialog = document.querySelector('#security-dialog');
let confirmationToken = null;
let currentDocumentId = null;
let cameraStream = null;
let activeAudio = null;
let alarmContext = null;
let alarmInterval = null;
let activeAlarmId = null;
const alarmQueue = [];
const timerStates = new Map();
const notifiedTimers = new Set();

function timestamp() {
  return new Date().toLocaleTimeString('en-GB', { hour12: false });
}

function setState(message, state = 'idle') {
  document.body.dataset.state = state.toLowerCase();
  status.textContent = message;
}

function addMessage(role, text) {
  const article = document.createElement('article');
  article.className = `message ${role}`;
  const bubble = document.createElement('div');
  bubble.className = 'message-bubble';
  const author = document.createElement('span');
  author.className = 'message-author';
  author.textContent = role === 'assistant' ? 'JARVIS' : 'USER';
  const content = document.createElement('p');
  content.textContent = text;
  const time = document.createElement('time');
  time.textContent = `${role === 'assistant' ? 'JARVIS' : 'USER'} · ${timestamp()}`;
  bubble.append(author, content);
  article.append(bubble, time);
  chat.append(article);
  chat.scrollTop = chat.scrollHeight;
  return article;
}

function addVoiceReplay(article, text) {
  if (!article || article.querySelector('.voice-replay')) return;
  const button = document.createElement('button');
  button.className = 'voice-replay';
  button.type = 'button';
  button.textContent = '▶ เล่นเสียงผู้ชาย';
  button.addEventListener('click', () => say(text, article));
  article.querySelector('.message-bubble').append(button);
}

async function say(text, article = null) {
  try {
    if ('speechSynthesis' in window) speechSynthesis.cancel();
    const response = await fetch('/api/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });
    if (!response.ok) throw new Error('TTS unavailable');
    if (activeAudio) {
      activeAudio.pause();
      URL.revokeObjectURL(activeAudio.src);
    }
    activeAudio = new Audio(URL.createObjectURL(await response.blob()));
    activeAudio.onended = () => {
      URL.revokeObjectURL(activeAudio.src);
      activeAudio = null;
      setState('พร้อมช่วยเหลือครับ');
    };
    await activeAudio.play();
    setState('กำลังพูดด้วยเสียงผู้ชาย...', 'speaking');
  } catch (_) {
    setState('แตะปุ่มเพื่อเล่นเสียงผู้ชาย', 'error');
    addVoiceReplay(article, text);
  }
}

async function apiJson(url, options = {}) {
  const response = await fetch(url, options);
  let result = {};
  try { result = await response.json(); } catch (_) { /* response was not JSON */ }
  if (!response.ok) throw new Error(result.detail || 'JARVIS Core ตอบกลับไม่สำเร็จ');
  return result;
}

function appendFormattedText(element, text) {
  text.split('**').forEach((part, index) => {
    if (!part) return;
    const node = index % 2 ? document.createElement('strong') : document.createTextNode(part);
    if (index % 2) node.textContent = part;
    element.append(node);
  });
}

function renderAnalysis(container, text) {
  container.replaceChildren();
  let list = null;
  text.split(/\r?\n/).forEach(rawLine => {
    const line = rawLine.trim();
    if (!line) { list = null; return; }
    const bullet = line.match(/^(?:[-*•]|\d+[.)])\s+(.+)$/);
    if (bullet) {
      if (!list) {
        list = document.createElement('ul');
        container.append(list);
      }
      const item = document.createElement('li');
      appendFormattedText(item, bullet[1]);
      list.append(item);
      return;
    }
    list = null;
    const heading = line.match(/^#{1,3}\s+(.+)$/);
    const paragraph = document.createElement(heading ? 'h3' : 'p');
    appendFormattedText(paragraph, heading ? heading[1] : line);
    container.append(paragraph);
  });
}

async function handleResult(result) {
  if (result.intent === 'list_applications') await showApplications();
  if (['set_timer', 'set_reminder', 'list_timers', 'cancel_timer'].includes(result.intent)) {
    if ('Notification' in window && Notification.permission === 'default') Notification.requestPermission();
    await showTimers();
  }
  if (result.intent === 'system_details') await showSystemDetails();
  if (result.intent === 'search_files') await showFiles(result.entities?.query || '');
  if (result.intent === 'document_assistant') documentDialog.showModal();
  if (result.intent === 'camera_assistant') {
    cameraDialog.showModal();
    await startCamera();
  }
}

function highlightTarget(element) {
  element.classList.remove('nav-target-flash');
  requestAnimationFrame(() => element.classList.add('nav-target-flash'));
  setTimeout(() => element.classList.remove('nav-target-flash'), 1200);
}

async function showSecurityCenter() {
  if (!securityDialog.open) securityDialog.showModal();
  document.querySelector('#security-mic-status').textContent = Recognition ? 'VOICE INPUT READY' : 'NOT SUPPORTED';
  document.querySelector('#security-camera-status').textContent = navigator.mediaDevices?.getUserMedia ? 'CAMERA AVAILABLE' : 'NOT SUPPORTED';
  try {
    const [health, system] = await Promise.all([apiJson('/api/health'), apiJson('/api/system')]);
    document.querySelector('#security-ai-status').textContent = health.mode === 'gemini' ? 'GEMINI ONLINE' : 'LOCAL DEMO';
    document.querySelector('#security-os-status').textContent = `${system.name} ${system.version}`;
  } catch (_) {
    document.querySelector('#security-ai-status').textContent = 'UNAVAILABLE';
    document.querySelector('#security-os-status').textContent = 'UNAVAILABLE';
  }
}

document.querySelectorAll('[data-nav-action]').forEach(link => link.addEventListener('click', async event => {
  event.preventDefault();
  const nav = link.closest('nav');
  nav.querySelectorAll('[data-nav-action]').forEach(item => item.classList.remove('active'));
  link.classList.add('active');
  const action = link.dataset.navAction;
  if (action === 'assistant') {
    highlightTarget(document.querySelector('#hud'));
    input.focus();
    if (innerWidth <= 930) document.querySelector('#hud').scrollIntoView({ behavior: 'smooth' });
  } else if (action === 'history') {
    const panel = document.querySelector('.right-panel');
    highlightTarget(panel);
    chat.scrollTop = chat.scrollHeight;
    if (innerWidth <= 930) panel.scrollIntoView({ behavior: 'smooth' });
  } else if (action === 'system' || action === 'network') {
    await showSystemDetails();
  } else if (action === 'environment') {
    if (!cameraDialog.open) cameraDialog.showModal();
    document.querySelector('#camera-status').textContent = cameraStream ? 'กล้องพร้อมแล้ว' : 'กด “เปิดกล้อง” เพื่อดูและวิเคราะห์สภาพแวดล้อม';
  } else if (action === 'security') {
    await showSecurityCenter();
  }
}));

document.querySelector('#settings-button').addEventListener('click', showSecurityCenter);
document.querySelector('#history-menu-button').addEventListener('click', () => {
  const activity = document.querySelector('#logs');
  highlightTarget(activity);
  activity.scrollTop = 0;
});
document.querySelector('#security-test-mic').addEventListener('click', () => {
  securityDialog.close();
  voiceButton.click();
});
document.querySelector('#security-open-camera').addEventListener('click', () => {
  securityDialog.close();
  if (!cameraDialog.open) cameraDialog.showModal();
  document.querySelector('#camera-status').textContent = cameraStream ? 'กล้องพร้อมแล้ว' : 'กด “เปิดกล้อง” เพื่อเริ่มใช้งาน';
});

async function sendMessage(text) {
  if (!text) return;
  addMessage('user', text);
  input.value = '';
  setState('กำลังคิด...', 'thinking');
  try {
    const result = await apiJson('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });
    const assistantMessage = addMessage('assistant', result.reply);
    say(result.reply, assistantMessage);
    await handleResult(result);
    if (result.confirmation) {
      confirmationToken = result.confirmation.token;
      confirmDialog.showModal();
    }
    await loadLogs();
  } catch (_) {
    addMessage('assistant', 'เชื่อมต่อกับ JARVIS Core ไม่สำเร็จครับ');
    setState('เชื่อมต่อคอร์ไม่สำเร็จ', 'error');
  }
}

form.addEventListener('submit', event => {
  event.preventDefault();
  primeAlarmAudio();
  sendMessage(input.value.trim());
});
document.querySelectorAll('[data-command]').forEach(button => button.addEventListener('click', () => {
  primeAlarmAudio();
  sendMessage(button.dataset.command);
}));
document.querySelector('#open-music-dialog').addEventListener('click', () => {
  if (!musicDialog.open) musicDialog.showModal();
  document.querySelector('#music-query').focus();
});
document.querySelector('#open-timer-dialog').addEventListener('click', showTimers);
document.querySelector('#music-search-form').addEventListener('submit', async event => {
  event.preventDefault();
  const query = document.querySelector('#music-query').value.trim();
  if (!query) return;
  musicDialog.close();
  await sendMessage(`เปิดเพลง ${query}`);
});
document.querySelector('#timer-create-form').addEventListener('submit', async event => {
  event.preventDefault();
  const value = document.querySelector('#timer-value').value;
  const unit = document.querySelector('#timer-unit').value;
  const kind = document.querySelector('#timer-kind').value;
  const label = document.querySelector('#timer-label').value.trim();
  const formStatus = document.querySelector('#timer-form-status');
  formStatus.textContent = 'กำลังตั้งเวลา...';
  const command = kind === 'reminder'
    ? `เตือน ${label || 'หมดเวลา'} ในอีก ${value} ${unit}`
    : `ตั้งเวลา ${value} ${unit}${label ? ` ชื่อ ${label}` : ''}`;
  await sendMessage(command);
  formStatus.textContent = kind === 'reminder' ? 'ตั้งการแจ้งเตือนเรียบร้อย' : 'เริ่มนับถอยหลังแล้ว';
});
document.querySelectorAll('[data-voice-proxy]').forEach(button => button.addEventListener('click', () => voiceButton.click()));
document.querySelector('#cancel-confirm').addEventListener('click', () => {
  confirmationToken = null;
  confirmDialog.close();
});
document.querySelector('#close-apps-dialog').addEventListener('click', () => appsDialog.close());
document.querySelectorAll('[data-close-dialog]').forEach(button => button.addEventListener('click', () => {
  document.querySelector(`#${button.dataset.closeDialog}`).close();
}));
document.querySelector('#approve-confirm').addEventListener('click', async () => {
  confirmDialog.close();
  const token = confirmationToken;
  confirmationToken = null;
  try {
    const result = await apiJson('/api/confirm', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token }),
    });
    const assistantMessage = addMessage('assistant', result.reply);
    say(result.reply, assistantMessage);
    await handleResult(result);
    await loadLogs();
  } catch (error) {
    addMessage('assistant', error.message);
  }
});

async function loadLogs() {
  const list = document.querySelector('#log-list');
  try {
    const logs = await apiJson('/api/logs');
    list.replaceChildren();
    if (!logs.length) {
      list.innerHTML = '<p class="empty">ยังไม่มีคำสั่ง</p>';
      return;
    }
    logs.forEach(log => {
      const item = document.createElement('div');
      item.className = 'log-entry';
      const command = document.createElement('span');
      command.className = 'log-command';
      command.textContent = log.command;
      const state = document.createElement('span');
      state.className = `log-status ${log.status}`;
      state.textContent = log.status.toUpperCase();
      const meta = document.createElement('span');
      meta.className = 'log-meta';
      meta.textContent = `${log.intent}${log.tool ? ` · ${log.tool}` : ''}`;
      item.append(command, state, meta);
      list.append(item);
    });
  } catch (_) {
    list.innerHTML = '<p class="empty">โหลดกิจกรรมไม่สำเร็จ</p>';
  }
}

async function loadSystem() {
  try {
    const system = await apiJson('/api/system');
    document.querySelector('#os-name').textContent = `${system.name} ${system.version}`;
    document.querySelector('#system-detail').textContent = `${system.architecture} · CORE READY`;
  } catch (_) {
    document.querySelector('#os-name').textContent = 'ตรวจสอบระบบไม่สำเร็จ';
  }
}

async function showApplications() {
  const count = document.querySelector('#apps-count');
  const list = document.querySelector('#apps-list');
  const capabilitiesCount = document.querySelector('#capabilities-count');
  const capabilitiesList = document.querySelector('#capabilities-list');
  count.textContent = 'กำลังค้นหาแอป...';
  list.replaceChildren();
  capabilitiesCount.textContent = 'กำลังอ่านความสามารถ...';
  capabilitiesList.replaceChildren();
  if (!appsDialog.open) appsDialog.showModal();
  try {
    const result = await apiJson('/api/applications');
    count.textContent = `พบ ${result.count} แอป`;
    result.applications.forEach(name => {
      const item = document.createElement('button');
      item.type = 'button';
      item.textContent = `▣ ${name}`;
      item.title = `เปิด ${name}`;
      item.addEventListener('click', () => {
        appsDialog.close();
        sendMessage(`เปิดแอป ${name}`);
      });
      list.append(item);
    });
    const capabilities = result.capabilities || [];
    capabilitiesCount.textContent = `${capabilities.length} ความสามารถ`;
    capabilities.forEach(capability => {
      const card = document.createElement('article');
      card.className = 'capability-card';
      const title = document.createElement('strong');
      title.textContent = capability.title;
      const example = document.createElement('small');
      example.textContent = `ตัวอย่าง: ${capability.example}`;
      card.append(title, example);
      capabilitiesList.append(card);
    });
  } catch (_) {
    count.textContent = 'ไม่สามารถอ่านรายชื่อแอปได้';
    capabilitiesCount.textContent = 'ไม่สามารถอ่านความสามารถได้';
  }
}

function formatRemaining(seconds) {
  const safe = Math.max(0, Math.round(seconds));
  const hours = Math.floor(safe / 3600);
  const minutes = Math.floor((safe % 3600) / 60);
  const secs = safe % 60;
  if (hours) return `${hours} ชม. ${minutes} นาที ${secs} วิ.`;
  if (minutes) return `${minutes} นาที ${secs} วิ.`;
  return `${secs} วินาที`;
}

function renderTimers(timers) {
  const list = document.querySelector('#timers-list');
  const count = document.querySelector('#timers-count');
  list.replaceChildren();
  const visible = timers.filter(timer => !timer.cancelled);
  const active = visible.filter(timer => !timer.completed);
  count.textContent = active.length ? `กำลังทำงาน ${active.length} รายการ` : 'ไม่มีรายการที่กำลังนับเวลา';
  visible.slice(-30).forEach(timer => {
    const row = document.createElement('div');
    row.className = `data-row${timer.completed ? ' done' : ''}`;
    const title = document.createElement('strong');
    title.textContent = timer.label;
    const remaining = document.createElement('span');
    remaining.textContent = timer.completed ? 'ครบเวลาแล้ว' : formatRemaining(timer.remaining_seconds);
    const kind = document.createElement('small');
    kind.textContent = timer.kind === 'reminder' ? 'REMINDER' : 'COUNTDOWN TIMER';
    row.append(title, remaining, kind);
    list.append(row);
  });
}

async function refreshTimers(showDialog = false) {
  try {
    const result = await apiJson('/api/timers');
    renderTimers(result.timers);
    const now = Date.now() / 1000;
    result.timers.forEach(timer => {
      const previous = timerStates.get(timer.id);
      const justCompleted = previous === false && timer.completed;
      const recentCompleted = previous === undefined && timer.completed && now - timer.deadline < 4;
      if (!timer.acknowledged && !timer.cancelled && (justCompleted || recentCompleted)) triggerAlarm(timer);
      timerStates.set(timer.id, timer.completed || timer.cancelled);
    });
    if (showDialog && !timersDialog.open) timersDialog.showModal();
  } catch (_) {
    document.querySelector('#timers-count').textContent = 'อ่านรายการเวลาไม่สำเร็จ';
  }
}

async function showTimers() {
  await refreshTimers(true);
}

function primeAlarmAudio() {
  if (!window.AudioContext && !window.webkitAudioContext) return;
  if (!alarmContext) alarmContext = new (window.AudioContext || window.webkitAudioContext)();
  if (alarmContext.state === 'suspended') alarmContext.resume();
}

function beep() {
  if (!alarmContext) return;
  const oscillator = alarmContext.createOscillator();
  const gain = alarmContext.createGain();
  oscillator.frequency.setValueAtTime(880, alarmContext.currentTime);
  gain.gain.setValueAtTime(0.0001, alarmContext.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.18, alarmContext.currentTime + 0.02);
  gain.gain.exponentialRampToValueAtTime(0.0001, alarmContext.currentTime + 0.32);
  oscillator.connect(gain).connect(alarmContext.destination);
  oscillator.start();
  oscillator.stop(alarmContext.currentTime + 0.34);
}

function triggerAlarm(timer) {
  if (notifiedTimers.has(timer.id)) return;
  notifiedTimers.add(timer.id);
  alarmQueue.push(timer);
  if (activeAlarmId) return;
  showNextAlarm();
}

function showNextAlarm() {
  const timer = alarmQueue.shift();
  if (!timer) return;
  activeAlarmId = timer.id;
  document.querySelector('#alarm-title').textContent = timer.kind === 'reminder' ? timer.label : `${timer.label} หมดเวลาแล้ว`;
  if (!alarmDialog.open) alarmDialog.showModal();
  primeAlarmAudio();
  beep();
  clearInterval(alarmInterval);
  alarmInterval = setInterval(beep, 900);
  if ('Notification' in window && Notification.permission === 'granted') {
    new Notification('JARVIS', { body: document.querySelector('#alarm-title').textContent });
  }
  say(document.querySelector('#alarm-title').textContent);
}

document.querySelector('#dismiss-alarm').addEventListener('click', async () => {
  clearInterval(alarmInterval);
  alarmInterval = null;
  alarmDialog.close();
  if (activeAlarmId) {
    await apiJson('/api/timers/acknowledge', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ timer_id: activeAlarmId }),
    }).catch(() => {});
  }
  activeAlarmId = null;
  showNextAlarm();
});
alarmDialog.addEventListener('cancel', event => event.preventDefault());

async function showSystemDetails() {
  const cards = document.querySelector('#system-cards');
  const network = document.querySelector('#network-detail');
  cards.replaceChildren();
  network.textContent = 'กำลังอ่านข้อมูลระบบ...';
  if (!systemDialog.open) systemDialog.showModal();
  try {
    const details = await apiJson('/api/system/details');
    const metrics = [
      ['CPU', `${details.cpu_percent}%`],
      ['MEMORY', `${details.memory_percent}%`],
      ['DISK USED', `${details.disk_percent}%`],
      ['DISK FREE', `${details.disk_free_gb} GB`],
      ['BATTERY', details.battery_percent === null ? 'N/A' : `${details.battery_percent}%`],
      ['POWER', details.power_plugged === null ? 'N/A' : (details.power_plugged ? 'CHARGING' : 'BATTERY')],
    ];
    metrics.forEach(([label, value]) => {
      const card = document.createElement('div');
      card.className = 'metric-card';
      const name = document.createElement('span');
      name.textContent = label;
      const metric = document.createElement('strong');
      metric.textContent = value;
      card.append(name, metric);
      cards.append(card);
    });
    const connection = details.wifi_name ? `Wi-Fi: ${details.wifi_name}` : `เครือข่ายที่ทำงาน: ${details.network_interfaces.join(', ') || 'ไม่พบ'}`;
    network.textContent = `${connection} · ${details.platform}`;
  } catch (_) {
    network.textContent = 'อ่านสถานะเครื่องไม่สำเร็จ';
  }
}

async function showFiles(query) {
  const count = document.querySelector('#files-count');
  const list = document.querySelector('#files-list');
  count.textContent = 'กำลังค้นหา...';
  list.replaceChildren();
  if (!filesDialog.open) filesDialog.showModal();
  try {
    const result = await apiJson(`/api/files/search?q=${encodeURIComponent(query)}`);
    count.textContent = `พบ ${result.count} รายการที่ตรงกับ “${query}”`;
    result.results.forEach(file => {
      const row = document.createElement('div');
      row.className = 'data-row';
      const name = document.createElement('strong');
      name.textContent = `${file.is_directory ? '▣' : '▤'} ${file.name}`;
      const type = document.createElement('span');
      type.textContent = file.is_directory ? 'FOLDER' : 'FILE';
      const path = document.createElement('small');
      path.textContent = file.path;
      row.append(name, type, path);
      list.append(row);
    });
  } catch (error) {
    count.textContent = error.message;
  }
}

document.querySelector('#pdf-upload-form').addEventListener('submit', async event => {
  event.preventDefault();
  const file = document.querySelector('#pdf-file').files[0];
  if (!file) return;
  const pdfStatus = document.querySelector('#pdf-status');
  const summary = document.querySelector('#pdf-summary');
  pdfStatus.textContent = 'กำลังอ่านและสรุป PDF ด้วย Gemini 2.5...';
  summary.hidden = true;
  try {
    const body = new FormData();
    body.append('file', file);
    const result = await apiJson('/api/documents/upload', { method: 'POST', body });
    currentDocumentId = result.document_id;
    pdfStatus.textContent = `${result.name} · ${result.page_count} หน้า`;
    renderAnalysis(summary, result.summary);
    summary.hidden = false;
    document.querySelector('#pdf-question-form').hidden = false;
  } catch (error) {
    pdfStatus.textContent = error.message;
  }
});

document.querySelector('#pdf-question-form').addEventListener('submit', async event => {
  event.preventDefault();
  if (!currentDocumentId) return;
  const questionInput = document.querySelector('#pdf-question');
  const answer = document.querySelector('#pdf-answer');
  answer.hidden = false;
  answer.textContent = 'กำลังค้นหาคำตอบจากเอกสาร...';
  try {
    const result = await apiJson('/api/documents/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ document_id: currentDocumentId, question: questionInput.value }),
    });
    renderAnalysis(answer, result.answer);
  } catch (error) {
    answer.textContent = error.message;
  }
});

async function startCamera() {
  const cameraStatus = document.querySelector('#camera-status');
  if (!navigator.mediaDevices?.getUserMedia) {
    cameraStatus.textContent = 'เบราว์เซอร์นี้ไม่รองรับกล้อง หรือหน้าเว็บไม่ได้เปิดผ่าน localhost/HTTPS';
    return;
  }
  if (cameraStream) return;
  try {
    cameraStatus.textContent = 'กำลังขอสิทธิ์กล้อง...';
    cameraStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    document.querySelector('#camera-video').srcObject = cameraStream;
    cameraStatus.textContent = 'กล้องพร้อมแล้ว';
  } catch (_) {
    cameraStatus.textContent = 'เปิดกล้องไม่สำเร็จ โปรดอนุญาต Camera ให้เบราว์เซอร์ใน System Settings > Privacy & Security';
  }
}

function stopCamera() {
  if (cameraStream) cameraStream.getTracks().forEach(track => track.stop());
  cameraStream = null;
  document.querySelector('#camera-video').srcObject = null;
}

async function captureAndAnalyze(prompt) {
  if (!cameraStream) await startCamera();
  if (!cameraStream) return;
  const video = document.querySelector('#camera-video');
  const cameraCanvas = document.querySelector('#camera-canvas');
  const analysis = document.querySelector('#camera-analysis');
  const cameraStatus = document.querySelector('#camera-status');
  if (!video.videoWidth) {
    cameraStatus.textContent = 'รอภาพจากกล้องสักครู่แล้วลองอีกครั้ง';
    return;
  }
  cameraCanvas.width = video.videoWidth;
  cameraCanvas.height = video.videoHeight;
  cameraCanvas.getContext('2d').drawImage(video, 0, 0);
  analysis.hidden = false;
  analysis.textContent = 'กำลังวิเคราะห์ภาพด้วย Gemini 2.5...';
  try {
    const result = await apiJson('/api/vision/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ image_data: cameraCanvas.toDataURL('image/jpeg', 0.85), prompt }),
    });
    renderAnalysis(analysis, result.answer);
    cameraStatus.textContent = 'วิเคราะห์ภาพสำเร็จ';
  } catch (error) {
    analysis.textContent = error.message;
    cameraStatus.textContent = 'วิเคราะห์ภาพไม่สำเร็จ';
  }
}

document.querySelector('#start-camera').addEventListener('click', startCamera);
document.querySelector('#analyze-scene').addEventListener('click', () => captureAndAnalyze('อธิบายสิ่งที่เห็นในภาพอย่างกระชับ และบอกข้อสังเกตที่สำคัญ'));
document.querySelector('#read-camera-text').addEventListener('click', () => captureAndAnalyze('อ่านข้อความทั้งหมดที่มองเห็นในภาพตามจริง รักษาลำดับและภาษาเดิม'));
document.querySelector('#detect-camera-objects').addEventListener('click', () => captureAndAnalyze('ระบุวัตถุที่มองเห็นในภาพเป็นรายการ พร้อมตำแหน่งโดยประมาณ ห้ามเดาสิ่งที่ไม่เห็น'));
document.querySelector('#close-camera-dialog').addEventListener('click', () => {
  stopCamera();
  cameraDialog.close();
});
cameraDialog.addEventListener('close', stopCamera);

document.querySelector('#refresh-logs').addEventListener('click', loadLogs);

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (Recognition) {
  const recognition = new Recognition();
  recognition.lang = 'th-TH';
  recognition.interimResults = false;
  voiceButton.addEventListener('click', () => {
    primeAlarmAudio();
    form.classList.add('listening');
    voiceButton.setAttribute('aria-pressed', 'true');
    setState('กำลังฟัง... พูดได้เลยครับ', 'listening');
    try { recognition.start(); } catch (_) { setState('ไมโครโฟนกำลังทำงานอยู่', 'listening'); }
  });
  recognition.onresult = event => {
    form.classList.remove('listening');
    sendMessage(event.results[0][0].transcript);
  };
  recognition.onerror = () => {
    form.classList.remove('listening');
    voiceButton.setAttribute('aria-pressed', 'false');
    setState('ฟังเสียงไม่สำเร็จ', 'error');
  };
  recognition.onend = () => {
    form.classList.remove('listening');
    voiceButton.setAttribute('aria-pressed', 'false');
    if (document.body.dataset.state === 'listening') setState('ไมโครโฟนพร้อมใช้งาน');
  };
} else {
  voiceButton.disabled = true;
  voiceButton.title = 'เบราว์เซอร์นี้ไม่รองรับเสียง';
  document.querySelectorAll('[data-voice-proxy]').forEach(button => { button.disabled = true; });
  setState('เบราว์เซอร์นี้ไม่รองรับคำสั่งเสียง', 'error');
}

const protocol = location.protocol === 'https:' ? 'wss' : 'ws';
const socket = new WebSocket(`${protocol}://${location.host}/ws`);
socket.onmessage = event => {
  const data = JSON.parse(event.data);
  if (data.type === 'state') setState(data.message, data.state);
};

function updateClock() {
  document.querySelector('#clock').textContent = timestamp();
}
updateClock();
setInterval(updateClock, 1000);
setInterval(() => refreshTimers(false), 1000);

const particleCanvas = document.querySelector('#particle-canvas');
const context = particleCanvas.getContext('2d');
let particles = [];
function resizeCanvas() {
  particleCanvas.width = innerWidth;
  particleCanvas.height = innerHeight;
}
function resetParticles() {
  particles = Array.from({ length: 42 }, () => ({
    x: Math.random() * particleCanvas.width,
    y: Math.random() * particleCanvas.height,
    s: Math.random() * 1.4 + 0.2,
    dx: (Math.random() - 0.5) * 0.26,
    dy: (Math.random() - 0.5) * 0.26,
  }));
}
function drawParticles() {
  context.clearRect(0, 0, particleCanvas.width, particleCanvas.height);
  context.fillStyle = '#2fd9f4';
  particles.forEach(particle => {
    particle.x = (particle.x + particle.dx + particleCanvas.width) % particleCanvas.width;
    particle.y = (particle.y + particle.dy + particleCanvas.height) % particleCanvas.height;
    context.beginPath();
    context.arc(particle.x, particle.y, particle.s, 0, Math.PI * 2);
    context.fill();
  });
  requestAnimationFrame(drawParticles);
}
addEventListener('resize', () => {
  resizeCanvas();
  resetParticles();
});
resizeCanvas();
resetParticles();
drawParticles();

loadLogs();
loadSystem();
refreshTimers(false);
