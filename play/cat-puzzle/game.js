(function () {
  const COLORS = ["#9ec9f5", "#f4a8d8", "#f3e27a", "#b7d98a", "#c9b6f2", "#f0b27a", "#8fd4c8"];
  const EMOJI = ["🟦", "🩷", "🟨", "🟩", "🟪", "🟧", "🩵"];
  const puzzles = window.CAT_PUZZLES || [];
  const boardEl = document.getElementById("board");
  const titleEl = document.getElementById("puzzle-title");
  const timerEl = document.getElementById("timer");
  const statusEl = document.getElementById("status");
  const shareBox = document.getElementById("share-box");
  const shareBtn = document.getElementById("share-btn");
  const undoBtn = document.getElementById("undo-btn");
  const clearBtn = document.getElementById("clear-btn");
  const dailyBtn = document.getElementById("mode-daily");
  const practiceBtn = document.getElementById("mode-practice");

  let mode = "daily";
  let puzzle = null;
  let puzzleIndex = 0;
  let cells = [];
  let history = [];
  let startedAt = 0;
  let elapsed = 0;
  let tick = null;
  let won = false;
  let practiceCursor = 0;

  function dateKey(d) {
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    return y + "-" + m + "-" + day;
  }

  function hashKey(key) {
    let h = 2166136261;
    for (let i = 0; i < key.length; i++) {
      h ^= key.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function formatTime(ms) {
    const s = Math.floor(ms / 1000);
    const m = Math.floor(s / 60);
    return m + ":" + String(s % 60).padStart(2, "0");
  }

  function startTimer() {
    if (tick || won) return;
    startedAt = Date.now() - elapsed;
    tick = setInterval(function () {
      elapsed = Date.now() - startedAt;
      timerEl.textContent = formatTime(elapsed);
    }, 250);
  }

  function stopTimer() {
    if (tick) clearInterval(tick);
    tick = null;
  }

  function regionAt(i) {
    return puzzle.regions[i];
  }

  function conflicts() {
    const n = puzzle.n;
    const cats = [];
    for (let i = 0; i < cells.length; i++) if (cells[i] === 2) cats.push(i);
    const bad = new Set();
    for (let a = 0; a < cats.length; a++) {
      const i = cats[a];
      const r1 = Math.floor(i / n), c1 = i % n;
      for (let b = a + 1; b < cats.length; b++) {
        const j = cats[b];
        const r2 = Math.floor(j / n), c2 = j % n;
        const same = r1 === r2 || c1 === c2 || regionAt(i) === regionAt(j);
        const touch = Math.max(Math.abs(r1 - r2), Math.abs(c1 - c2)) <= 1;
        if (same || touch) {
          bad.add(i);
          bad.add(j);
        }
      }
    }
    return bad;
  }

  function isSolved() {
    const n = puzzle.n;
    if (cells.filter(function (v) { return v === 2; }).length !== n) return false;
    if (conflicts().size) return false;
    const rows = new Set(), cols = new Set(), regs = new Set();
    for (let i = 0; i < cells.length; i++) {
      if (cells[i] !== 2) continue;
      rows.add(Math.floor(i / n));
      cols.add(i % n);
      regs.add(regionAt(i));
    }
    return rows.size === n && cols.size === n && regs.size === n;
  }

  function render() {
    const n = puzzle.n;
    const bad = conflicts();
    boardEl.style.gridTemplateColumns = "repeat(" + n + ", 1fr)";
    boardEl.innerHTML = "";
    for (let i = 0; i < cells.length; i++) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "cell" + (bad.has(i) ? " conflict" : "");
      btn.style.background = COLORS[regionAt(i) % COLORS.length];
      btn.dataset.i = String(i);
      const r = Math.floor(i / n) + 1, c = (i % n) + 1;
      const state = cells[i] === 2 ? "cat" : cells[i] === 1 ? "mark" : "empty";
      btn.setAttribute("aria-label", "Row " + r + ", column " + c + ", " + state);
      if (cells[i] === 1) btn.innerHTML = '<span class="mark" aria-hidden="true">×</span>';
      if (cells[i] === 2) btn.innerHTML = '<span class="cat" aria-hidden="true">🐱</span>';
      boardEl.appendChild(btn);
    }
    const catCount = cells.filter(function (v) { return v === 2; }).length;
    if (won) {
      statusEl.textContent = "Every cat has a nap spot. Nicely done.";
      statusEl.className = "cat-status ok";
    } else if (bad.size) {
      statusEl.textContent = "Some cats are too close, or share a row, column, or cushion.";
      statusEl.className = "cat-status";
    } else {
      statusEl.textContent = catCount + " of " + n + " cats napping";
      statusEl.className = "cat-status";
    }
    undoBtn.disabled = history.length === 0 || won;
  }

  function snapshot() {
    history.push(cells.slice());
  }

  function cycle(i) {
    if (won) return;
    startTimer();
    snapshot();
    cells[i] = (cells[i] + 1) % 3;
    if (isSolved()) {
      won = true;
      stopTimer();
      shareBox.hidden = false;
      try {
        if (mode === "daily") localStorage.setItem("msp-cat-daily-" + dateKey(new Date()), String(elapsed));
      } catch (e) {}
    }
    render();
  }

  function loadPuzzle(index, nextMode) {
    mode = nextMode;
    puzzleIndex = index;
    puzzle = puzzles[index];
    cells = Array(puzzle.n * puzzle.n).fill(0);
    history = [];
    won = false;
    elapsed = 0;
    stopTimer();
    timerEl.textContent = "0:00";
    shareBox.hidden = true;
    const label = mode === "daily" ? "Daily puzzle · " + dateKey(new Date()) : "Practice puzzle";
    titleEl.textContent = label + " · " + puzzle.n + "×" + puzzle.n;
    dailyBtn.setAttribute("aria-pressed", mode === "daily" ? "true" : "false");
    practiceBtn.setAttribute("aria-pressed", mode === "practice" ? "true" : "false");
    render();
  }

  function dailyIndex() {
    return hashKey(dateKey(new Date())) % puzzles.length;
  }

  function shareText() {
    const n = puzzle.n;
    const lines = [];
    lines.push("Daily Cat Logic Puzzle " + (mode === "daily" ? dateKey(new Date()) : "practice"));
    lines.push(puzzle.n + "×" + puzzle.n + " · " + formatTime(elapsed));
    for (let r = 0; r < n; r++) {
      let row = "";
      for (let c = 0; c < n; c++) {
        const i = r * n + c;
        row += cells[i] === 2 ? "🐱" : EMOJI[regionAt(i) % EMOJI.length];
      }
      lines.push(row);
    }
    lines.push("https://minimalstylepublishing.com/play/cat-puzzle/");
    return lines.join("\n");
  }

  boardEl.addEventListener("click", function (ev) {
    const btn = ev.target.closest(".cell");
    if (!btn) return;
    cycle(Number(btn.dataset.i));
  });

  undoBtn.addEventListener("click", function () {
    if (!history.length || won) return;
    cells = history.pop();
    render();
  });

  clearBtn.addEventListener("click", function () {
    if (won) return;
    snapshot();
    cells = Array(puzzle.n * puzzle.n).fill(0);
    render();
  });

  dailyBtn.addEventListener("click", function () {
    loadPuzzle(dailyIndex(), "daily");
  });

  practiceBtn.addEventListener("click", function () {
    practiceCursor = (dailyIndex() + 1 + practiceCursor) % puzzles.length;
    if (practiceCursor === dailyIndex()) practiceCursor = (practiceCursor + 1) % puzzles.length;
    loadPuzzle(practiceCursor, "practice");
  });

  shareBtn.addEventListener("click", async function () {
    const text = shareText();
    try {
      await navigator.clipboard.writeText(text);
      shareBtn.textContent = "Copied result";
      setTimeout(function () { shareBtn.textContent = "Share result"; }, 1600);
    } catch (e) {
      window.prompt("Copy your result", text);
    }
  });

  if (!puzzles.length) {
    statusEl.textContent = "Puzzles failed to load.";
    return;
  }
  loadPuzzle(dailyIndex(), "daily");
})();
