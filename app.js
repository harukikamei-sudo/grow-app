// Grow — 習慣で木を育てるWebアプリ（動画ベース）

// ── 定数 ──
const STAGE_THRESHOLDS = [0, 5, 15, 30, 50];
const STAGE_LABELS = ['種', '芽', '幹', '枝', '満開'];
const STORAGE_KEY = 'grow_app_data';
const HISTORY_WEEKS = 12;


// フレーム連番: 120枚 (frame_0001.png 〜 frame_0120.png)
const TOTAL_FRAMES = 120;
// 各ステージに対応するフレーム番号 (1-indexed)
const STAGE_FRAMES = [1, 20, 40, 70, 105];

// ── DOM ──
const treeFrame = document.getElementById('tree-frame');
const stageLabel = document.getElementById('stage-label');
const progressBar = document.getElementById('progressBar');
const streakCount = document.getElementById('streakCount');
const todayDate = document.getElementById('todayDate');
const habitList = document.getElementById('habitList');
const addHabitBtn = document.getElementById('addHabitBtn');
const modal = document.getElementById('addHabitModal');
const newHabitInput = document.getElementById('newHabitInput');
const confirmHabitBtn = document.getElementById('confirmHabitBtn');
const cancelHabitBtn = document.getElementById('cancelHabitBtn');
const historyGrid = document.getElementById('historyGrid');
const viewerContainer = document.getElementById('viewer-container');

// ── フレーム画像パス生成 ──
function frameUrl(frameNum) {
  const n = Math.max(1, Math.min(TOTAL_FRAMES, Math.round(frameNum)));
  return `renders/frames/frame_${String(n).padStart(4, '0')}.png`;
}

// ── データ ──
function todayStr() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function loadData() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (raw) return JSON.parse(raw);

  const created = todayStr();
  return {
    habits: [
      { id: genId(), label: '運動する', createdAt: created },
      { id: genId(), label: '本を読む', createdAt: created },
      { id: genId(), label: '日記を書く', createdAt: created },
      { id: genId(), label: '水を2L飲む', createdAt: created },
      { id: genId(), label: '早寝する', createdAt: created },
      { id: genId(), label: '瞑想する', createdAt: created },
      { id: genId(), label: '部屋を片付ける', createdAt: created },
      { id: genId(), label: '英語を勉強する', createdAt: created },
    ],
    log: {},
    totalPoints: 0,
    currentStage: 0,
  };
}

function saveData() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
}

function genId() {
  return 'h' + Math.random().toString(36).slice(2, 9);
}

let data = loadData();

// ── フレーム切り替え ──
function pointsToFrame(points) {
  const stage = getStageForPoints(points);
  const stageStart = STAGE_THRESHOLDS[stage];
  const stageEnd = STAGE_THRESHOLDS[stage + 1] || STAGE_THRESHOLDS[stage];
  const frameStart = STAGE_FRAMES[stage];
  const frameEnd = STAGE_FRAMES[stage + 1] || STAGE_FRAMES[stage];

  if (stage >= 4) return STAGE_FRAMES[4];

  const progress = stageEnd > stageStart
    ? (points - stageStart) / (stageEnd - stageStart)
    : 0;

  return Math.round(frameStart + progress * (frameEnd - frameStart));
}

let currentFrame = 1;
let targetFrame = 1;
let animating = false;

function seekToChecked(smooth = true) {
  const today = todayStr();
  const todayLog = data.log[today];
  const count = todayLog ? todayLog.checked.length : 0;
  // 0個=frame1, 5個=frame105
  targetFrame = Math.round(1 + (Math.min(count, 5) / 5) * (STAGE_FRAMES[4] - 1));

  if (!smooth) {
    currentFrame = targetFrame;
    treeFrame.src = frameUrl(currentFrame);
    return;
  }

  if (!animating) {
    animating = true;
    animateSeek();
  }
}

function animateSeek() {
  const diff = targetFrame - currentFrame;
  if (Math.abs(diff) < 0.5) {
    currentFrame = targetFrame;
    treeFrame.src = frameUrl(currentFrame);
    animating = false;
    return;
  }

  currentFrame += diff * 0.08;
  treeFrame.src = frameUrl(Math.round(currentFrame));
  requestAnimationFrame(animateSeek);
}

// ── 成長ロジック ──
function getStageForPoints(points) {
  for (let i = STAGE_THRESHOLDS.length - 1; i >= 0; i--) {
    if (points >= STAGE_THRESHOLDS[i]) return i;
  }
  return 0;
}

function formatDate(date) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
}

function calcStreak() {
  let streak = 0;
  const d = new Date();
  while (true) {
    const key = formatDate(d);
    const entry = data.log[key];
    if (entry && entry.checked && entry.checked.length > 0) {
      streak++;
      d.setDate(d.getDate() - 1);
    } else {
      break;
    }
  }
  return streak;
}

function checkDecay() {
  const yesterday = new Date();
  yesterday.setDate(yesterday.getDate() - 1);
  const dayBefore = new Date();
  dayBefore.setDate(dayBefore.getDate() - 2);

  const yLog = data.log[formatDate(yesterday)];
  const dbLog = data.log[formatDate(dayBefore)];

  const yEmpty = !yLog || !yLog.checked || yLog.checked.length === 0;
  const dbEmpty = !dbLog || !dbLog.checked || dbLog.checked.length === 0;

  if (yEmpty && dbEmpty && data.currentStage > 0) {
    data.currentStage = Math.max(0, data.currentStage - 1);
    saveData();
  }
}

function updateProgress() {
  const today = todayStr();
  const todayLog = data.log[today];
  const checkedCount = todayLog ? todayLog.checked.length : 0;
  const percent = Math.min(checkedCount * 20, 100);
  progressBar.style.width = `${percent}%`;
}

function showStageLabel(stageIndex) {
  stageLabel.textContent = `${STAGE_LABELS[stageIndex]}`;
  stageLabel.classList.add('visible');
  setTimeout(() => stageLabel.classList.remove('visible'), 2000);
}

// ── 演出 ──
const particles = document.getElementById('particles');

function spawnParticles(count = 12) {
  for (let i = 0; i < count; i++) {
    const p = document.createElement('div');
    p.className = 'particle';
    const angle = Math.random() * Math.PI * 2;
    const dist = 40 + Math.random() * 80;
    p.style.setProperty('--dx', `${Math.cos(angle) * dist}px`);
    p.style.setProperty('--dy', `${Math.sin(angle) * dist}px`);
    p.style.left = `${40 + Math.random() * 20}%`;
    p.style.top = `${30 + Math.random() * 20}%`;
    p.style.animationDelay = `${Math.random() * 0.3}s`;
    p.style.width = p.style.height = `${4 + Math.random() * 5}px`;
    particles.appendChild(p);
    setTimeout(() => p.remove(), 1500);
  }
}

function triggerCheckAnim(li) {
  li.classList.remove('ripple');
  void li.offsetWidth;
  li.classList.add('ripple');
}

function triggerStreakBounce() {
  const badge = document.getElementById('streakBadge');
  badge.classList.remove('streak-bounce');
  void badge.offsetWidth;
  badge.classList.add('streak-bounce');
}

// ── 習慣UI ──
function renderHabits() {
  const today = todayStr();
  const todayLog = data.log[today] || { checked: [], points: 0 };

  habitList.innerHTML = '';
  data.habits.forEach((habit) => {
    const isChecked = todayLog.checked.includes(habit.id);
    const li = document.createElement('li');
    li.className = `habit-item${isChecked ? ' checked' : ''}`;
    li.innerHTML = `
      <div class="habit-checkbox">
        <svg viewBox="0 0 24 24"><polyline points="4 12 10 18 20 6"/></svg>
      </div>
      <span class="habit-label">${escapeHtml(habit.label)}</span>
      <button class="habit-delete" data-id="${habit.id}" title="削除">&times;</button>
    `;

    li.addEventListener('click', (e) => {
      if (e.target.closest('.habit-delete')) return;
      toggleHabit(habit.id);
    });

    li.querySelector('.habit-delete').addEventListener('click', () => {
      deleteHabit(habit.id);
    });

    habitList.appendChild(li);
  });
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function toggleHabit(habitId) {
  const today = todayStr();
  if (!data.log[today]) data.log[today] = { checked: [], points: 0 };
  const log = data.log[today];
  const idx = log.checked.indexOf(habitId);

  if (idx === -1) {
    log.checked.push(habitId);
    log.points++;
    data.totalPoints++;
  } else {
    log.checked.splice(idx, 1);
    log.points--;
    data.totalPoints--;
  }

  const newStage = getStageForPoints(data.totalPoints);
  const stageChanged = newStage !== data.currentStage;
  data.currentStage = newStage;

  saveData();
  renderHabits();
  updateStreak();
  updateProgress();
  renderHistory();
  seekToChecked(true);

  // チェックアニメーション
  const items = habitList.querySelectorAll('.habit-item');
  items.forEach((li) => {
    if (li.querySelector(`[data-id="${habitId}"]`)) triggerCheckAnim(li);
  });
  triggerStreakBounce();

  if (stageChanged) {
    showStageLabel(newStage);
    viewerContainer.classList.add('grow-flash');
    viewerContainer.classList.add('grow-pulse');
    spawnParticles(16);
    setTimeout(() => {
      viewerContainer.classList.remove('grow-flash');
      viewerContainer.classList.remove('grow-pulse');
    }, 1000);
  }
}

function deleteHabit(habitId) {
  data.habits = data.habits.filter((h) => h.id !== habitId);
  const today = todayStr();
  if (data.log[today]) {
    const log = data.log[today];
    const idx = log.checked.indexOf(habitId);
    if (idx !== -1) {
      log.checked.splice(idx, 1);
      log.points--;
      data.totalPoints--;
      data.currentStage = getStageForPoints(data.totalPoints);
    }
  }
  saveData();
  renderHabits();
  updateStreak();
  updateProgress();
  renderHistory();
  seekToChecked(false);
}

function addHabit(label) {
  const habit = { id: genId(), label, createdAt: todayStr() };
  data.habits.push(habit);
  saveData();
  renderHabits();
}

// モーダル
function openModal() {
  modal.classList.remove('hidden');
  requestAnimationFrame(() => {
    modal.classList.add('visible');
  });
  newHabitInput.value = '';
  setTimeout(() => newHabitInput.focus(), 150);
}

function closeModal() {
  modal.classList.remove('visible');
  setTimeout(() => modal.classList.add('hidden'), 250);
}

addHabitBtn.addEventListener('click', openModal);
cancelHabitBtn.addEventListener('click', closeModal);
modal.querySelector('.modal-backdrop').addEventListener('click', closeModal);

confirmHabitBtn.addEventListener('click', () => {
  const label = newHabitInput.value.trim();
  if (label) {
    addHabit(label);
    closeModal();
  }
});

newHabitInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') {
    const label = newHabitInput.value.trim();
    if (label) {
      addHabit(label);
      closeModal();
    }
  }
  if (e.key === 'Escape') closeModal();
});

// ── ストリーク ──
function updateStreak() {
  const streak = calcStreak();
  streakCount.textContent = streak;
}

// ── 日付表示 ──
function updateDateDisplay() {
  const d = new Date();
  todayDate.textContent = `${d.getFullYear()}/${String(d.getMonth() + 1).padStart(2, '0')}/${String(d.getDate()).padStart(2, '0')}`;
}

// ── 成長ログ（GitHub風グリッド）──
function renderHistory() {
  historyGrid.innerHTML = '';
  const today = new Date();
  const totalDays = HISTORY_WEEKS * 7;

  for (let i = totalDays - 1; i >= 0; i--) {
    const d = new Date(today);
    d.setDate(d.getDate() - i);
    const key = formatDate(d);
    const entry = data.log[key];
    const points = entry ? entry.points : 0;

    let level = 0;
    if (points >= 4) level = 4;
    else if (points >= 3) level = 3;
    else if (points >= 2) level = 2;
    else if (points >= 1) level = 1;

    const cell = document.createElement('div');
    cell.className = 'history-cell';
    cell.setAttribute('data-level', level);

    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = `${key}: ${points}pt`;
    cell.appendChild(tooltip);

    historyGrid.appendChild(cell);
  }
}

// ── 日付変更検出 ──
let lastDate = todayStr();
setInterval(() => {
  const now = todayStr();
  if (now !== lastDate) {
    lastDate = now;
    checkDecay();
    renderHabits();
    updateStreak();
    updateDateDisplay();
    updateProgress();
    renderHistory();
    seekToChecked(false);
  }
}, 30000);

// ── 初期化 ──

function init() {
  checkDecay();
  updateDateDisplay();
  renderHabits();
  updateStreak();
  updateProgress();
  renderHistory();
  seekToChecked(false);
}

init();
