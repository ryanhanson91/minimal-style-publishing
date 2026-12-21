(function () {
  const display = document.getElementById("time-display");
  const taskInput = document.getElementById("task-name");
  const customInput = document.getElementById("custom-min");
  const startBtn = document.getElementById("start-btn");
  const pauseBtn = document.getElementById("pause-btn");
  const resetBtn = document.getElementById("reset-btn");
  const soundBtn = document.getElementById("sound-btn");
  const modePomo = document.getElementById("mode-pomo");
  const modeBreak = document.getElementById("mode-break");
  const modeCustom = document.getElementById("mode-custom");
  const statusEl = document.getElementById("timer-status");

  let mode = "pomo";
  let remaining = 25 * 60;
  let running = false;
  let timer = null;
  let soundOn = true;
  try {
    const saved = localStorage.getItem("msp-timer-sound");
    if (saved === "off") soundOn = false;
  } catch (e) {}

  function secondsForMode() {
    if (mode === "break") return 5 * 60;
    if (mode === "custom") {
      const n = Math.max(1, Math.min(180, Number(customInput.value) || 25));
      return n * 60;
    }
    return 25 * 60;
  }

  function fmt(s) {
    const m = Math.floor(s / 60);
    return String(m).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0");
  }

  function paint() {
    display.textContent = fmt(remaining);
    document.title = (running ? fmt(remaining) + " · " : "") + "Single-Task Focus Timer";
    soundBtn.setAttribute("aria-pressed", soundOn ? "true" : "false");
    soundBtn.textContent = soundOn ? "Sound on" : "Sound off";
    modePomo.setAttribute("aria-pressed", mode === "pomo" ? "true" : "false");
    modeBreak.setAttribute("aria-pressed", mode === "break" ? "true" : "false");
    modeCustom.setAttribute("aria-pressed", mode === "custom" ? "true" : "false");
  }

  function beep() {
    if (!soundOn) return;
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const o = ctx.createOscillator();
    const g = ctx.createGain();
    o.frequency.value = 660;
    g.gain.value = 0.05;
    o.connect(g);
    g.connect(ctx.destination);
    o.start();
    setTimeout(function () {
      o.stop();
      ctx.close();
    }, 280);
  }

  function stopTick() {
    if (timer) clearInterval(timer);
    timer = null;
    running = false;
  }

  function setMode(next) {
    mode = next;
    stopTick();
    remaining = secondsForMode();
    statusEl.textContent = mode === "break" ? "Short break" : "One task. Then rest.";
    paint();
  }

  startBtn.addEventListener("click", function () {
    if (running) return;
    running = true;
    statusEl.textContent = (taskInput.value.trim() || "This one task") + " is in focus.";
    timer = setInterval(function () {
      remaining -= 1;
      if (remaining <= 0) {
        remaining = 0;
        stopTick();
        statusEl.textContent = "Time. Take a breath.";
        beep();
      }
      paint();
    }, 1000);
    paint();
  });
  pauseBtn.addEventListener("click", function () {
    stopTick();
    statusEl.textContent = "Paused.";
    paint();
  });
  resetBtn.addEventListener("click", function () {
    stopTick();
    remaining = secondsForMode();
    statusEl.textContent = "Ready when you are.";
    paint();
  });
  soundBtn.addEventListener("click", function () {
    soundOn = !soundOn;
    try { localStorage.setItem("msp-timer-sound", soundOn ? "on" : "off"); } catch (e) {}
    paint();
  });
  modePomo.addEventListener("click", function () { setMode("pomo"); });
  modeBreak.addEventListener("click", function () { setMode("break"); });
  modeCustom.addEventListener("click", function () { setMode("custom"); });
  customInput.addEventListener("change", function () {
    if (mode === "custom") setMode("custom");
  });

  remaining = secondsForMode();
  paint();
})();
