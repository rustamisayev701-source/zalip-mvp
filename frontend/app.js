const DAILY_LIMIT = 8;

let teasers = [];
let currentIndex = 0;
let timerId = null;
let progress = 0;
let savedIds = JSON.parse(localStorage.getItem("zalip_saved") || "[]");
let likedIds = JSON.parse(localStorage.getItem("zalip_likes") || "[]");

function getDailyState() {
  const today = new Date().toISOString().slice(0, 10);
  const raw = JSON.parse(localStorage.getItem("zalip_limit") || "{}");
  if (raw.date !== today) {
    const fresh = { date: today, used: 0 };
    localStorage.setItem("zalip_limit", JSON.stringify(fresh));
    return fresh;
  }
  return raw;
}

function updateLimitUI() {
  const state = getDailyState();
  const left = Math.max(0, DAILY_LIMIT - state.used);
  document.getElementById("swipesLeftText").textContent = `${left} / ${DAILY_LIMIT}`;
  document.getElementById("swipesMeterFill").style.width = `${(left / DAILY_LIMIT) * 100}%`;
}

function consumeSwipe() {
  const state = getDailyState();
  if (state.used >= DAILY_LIMIT) {
    openModal("limitModal");
    return false;
  }
  state.used += 1;
  localStorage.setItem("zalip_limit", JSON.stringify(state));
  updateLimitUI();
  return true;
}

function speakHook(text) {
  if (!("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = "ru-RU";
  utter.rate = 1.05;
  window.speechSynthesis.speak(utter);
}

function startProgressTimer() {
  clearInterval(timerId);
  progress = 0;
  const fill = document.getElementById("reelProgressFill");
  if (!fill) return;
  timerId = setInterval(() => {
    progress += 100 / 150; // 15 секунд
    fill.style.width = `${Math.min(100, progress)}%`;
    if (progress >= 100) {
      clearInterval(timerId);
    }
  }, 100);
}

function renderReel(direction = "") {
  const card = document.getElementById("reelCard");
  if (direction) {
    card.classList.remove("anim-up", "anim-down");
    void card.offsetWidth;
    card.classList.add(direction === "up" ? "anim-up" : "anim-down");
  }
  const infoLeft = document.getElementById("shortsInfoLeft");
  const actionsRight = document.getElementById("shortsActionsRight");
  const item = teasers[currentIndex];
  if (!item) return;

  const isSaved = savedIds.includes(item.id);
  const isLiked = likedIds.includes(item.id);
  const likeCount = 120 + (isLiked ? 1 : 0);
  card.style.background = `${item.gradient}, radial-gradient(circle at 50% 35%, rgba(255,46,99,0.22), #07070b 75%)`;

  infoLeft.innerHTML = `
    <div class="shorts-channel">
      <span class="shorts-avatar">Z</span>
      <span class="shorts-handle">@zalip_15s</span>
      <span class="shorts-tag">${item.mood_label}</span>
    </div>
    <h2 class="reel-hook-title">${item.hook}</h2>
    <div class="shorts-meta">${item.title} • ★ ${item.rating}</div>
    <button class="watch-cta" id="watchBtn" type="button">▶ Смотреть</button>
  `;

  card.innerHTML = `
    <div class="reel-bg-art"></div>
    <div class="reel-vignette"></div>
    <div class="reel-top-controls">
      <button class="mini-player-btn glass-soft" id="voiceBtn" type="button" title="Озвучка ИИ">🔊</button>
    </div>
    <div class="reel-center-title">${item.title}</div>
    <div class="reel-progress"><div class="reel-progress-fill" id="reelProgressFill"></div></div>
  `;

  actionsRight.innerHTML = `
    <button class="yt-action-btn" id="likeBtn" type="button">
      <span class="yt-circle glass">${isLiked ? "❤️" : "♡"}</span>
      <small>${likeCount}</small>
    </button>
    <button class="yt-action-btn" id="dislikeBtn" type="button">
      <span class="yt-circle glass">👎</span>
      <small>Не моё</small>
    </button>
    <button class="yt-action-btn" id="commentBtn" type="button">
      <span class="yt-circle glass">💬</span>
      <small>18</small>
    </button>
    <button class="yt-action-btn" id="saveBtn" type="button">
      <span class="yt-circle glass">${isSaved ? "★" : "☆"}</span>
      <small>Сохранить</small>
    </button>
    <button class="yt-action-btn" id="shareBtn" type="button">
      <span class="yt-circle glass">↗</span>
      <small>Поделиться</small>
    </button>
  `;

  document.getElementById("watchBtn").onclick = () => openProtectedWatch(item.id);
  document.getElementById("voiceBtn").onclick = () => speakHook(item.hook);
  document.getElementById("likeBtn").onclick = () => {
    likedIds = isLiked ? likedIds.filter((x) => x !== item.id) : [...likedIds, item.id];
    localStorage.setItem("zalip_likes", JSON.stringify(likedIds));
    updateLikesUI();
    renderReel();
  };
  document.getElementById("dislikeBtn").onclick = nextReel;
  document.getElementById("commentBtn").onclick = () => openModal("panicModal");
  document.getElementById("saveBtn").onclick = () => toggleSave(item.id);
  document.getElementById("shareBtn").onclick = () => {
    navigator.clipboard?.writeText(window.location.href);
  };

  startProgressTimer();
}

async function openProtectedWatch(movieId) {
  const res = await fetch(`/api/watch-token/${movieId}`, { method: "POST" });
  if (!res.ok) return;
  const data = await res.json();
  window.location.href = `/watch?id=${encodeURIComponent(movieId)}&token=${encodeURIComponent(data.token)}`;
}

function toggleSave(id) {
  if (savedIds.includes(id)) {
    savedIds = savedIds.filter((x) => x !== id);
  } else {
    savedIds.push(id);
  }
  localStorage.setItem("zalip_saved", JSON.stringify(savedIds));
  updateSavedUI();
  renderReel();
}

function updateSavedUI() {
  document.getElementById("savedCount").textContent = savedIds.length;
  const grid = document.getElementById("savedGrid");
  const items = teasers.filter((t) => savedIds.includes(t.id));
  if (!items.length) {
    grid.innerHTML = `<p style="color: var(--muted)">Пока пусто. Нажми ☆ на понравившемся тизере.</p>`;
    return;
  }
  grid.innerHTML = items
    .map(
      (m) => `
      <div class="saved-item glass">
        <span class="pill glass-soft" style="width:fit-content">${m.mood_label}</span>
        <h3>${m.title}</h3>
        <p style="font-size:13px;color:var(--muted)">${m.hook}</p>
        <button class="primary-btn" onclick="openProtectedWatch('${m.id}')" type="button">▶ Смотреть</button>
      </div>
    `
    )
    .join("");
}

function updateLikesUI() {
  document.getElementById("likesCount").textContent = likedIds.length;
  const grid = document.getElementById("likesGrid");
  const items = teasers.filter((t) => likedIds.includes(t.id));
  if (!items.length) {
    grid.innerHTML = `<p style="color: var(--muted)">Пока пусто. Нажми ♡ на понравившемся тизере.</p>`;
    return;
  }
  grid.innerHTML = items
    .map(
      (m) => `
      <div class="saved-item glass">
        <span class="pill glass-soft" style="width:fit-content">${m.mood_label}</span>
        <h3>${m.title}</h3>
        <p style="font-size:13px;color:var(--muted)">${m.hook}</p>
        <button class="primary-btn" onclick="openProtectedWatch('${m.id}')" type="button">▶ Смотреть</button>
      </div>
    `
    )
    .join("");
}

function nextReel() {
  if (!consumeSwipe()) return;
  currentIndex = (currentIndex + 1) % teasers.length;
  renderReel("up");
}

function prevReel() {
  currentIndex = (currentIndex - 1 + teasers.length) % teasers.length;
  renderReel("down");
}

function openModal(id) {
  document.getElementById(id).classList.add("open");
}
function closeModal(id) {
  document.getElementById(id).classList.remove("open");
}

async function init() {
  const res = await fetch("/api/teasers");
  const data = await res.json();
  teasers = data.teasers || [];
  updateLimitUI();
  updateSavedUI();
  updateLikesUI();
  renderReel();

  document.getElementById("nextReelBtn").onclick = nextReel;
  document.getElementById("prevReelBtn").onclick = prevReel;
  document.getElementById("openPanicBtn").onclick = () => openModal("panicModal");

  document.querySelectorAll("[data-close]").forEach((btn) => {
    btn.onclick = () => closeModal(btn.dataset.close);
  });

  document.querySelectorAll(".mood-btn").forEach((btn) => {
    btn.onclick = () => {
      const idx = teasers.findIndex((t) => t.mood === btn.dataset.mood);
      if (idx !== -1) {
        currentIndex = idx;
        renderReel();
      }
      closeModal("panicModal");
    };
  });

  document.getElementById("resetLimitDemoBtn").onclick = () => {
    localStorage.removeItem("zalip_limit");
    updateLimitUI();
    closeModal("limitModal");
  };

  document.querySelectorAll(".nav-btn[data-tab]").forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll(".nav-btn[data-tab]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      document.querySelectorAll(".tab-view").forEach((v) => v.classList.remove("active"));
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
    };
  });

  window.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") nextReel();
    if (e.key === "ArrowUp") prevReel();
  });

  let wheelLocked = false;
  window.addEventListener(
    "wheel",
    (e) => {
      if (wheelLocked || Math.abs(e.deltaY) < 25) return;
      wheelLocked = true;
      if (e.deltaY > 0) nextReel();
      else prevReel();
      setTimeout(() => {
        wheelLocked = false;
      }, 450);
    },
    { passive: true }
  );

  let touchStartY = 0;
  window.addEventListener(
    "touchstart",
    (e) => {
      touchStartY = e.touches[0].clientY;
    },
    { passive: true }
  );
  window.addEventListener(
    "touchend",
    (e) => {
      const diff = touchStartY - e.changedTouches[0].clientY;
      if (Math.abs(diff) > 45) {
        if (diff > 0) nextReel();
        else prevReel();
      }
    },
    { passive: true }
  );
}

init();
