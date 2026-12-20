(function () {
  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  const overlay = document.getElementById("overlay");
  const overlayTitle = document.getElementById("overlay-title");
  const overlayText = document.getElementById("overlay-text");
  const startBtn = document.getElementById("start-btn");
  const hudLevel = document.getElementById("hud-level");
  const hudScore = document.getElementById("hud-score");
  const hudLives = document.getElementById("hud-lives");
  const endCard = document.getElementById("end-card");

  const W = 390, H = 700;
  canvas.width = W;
  canvas.height = H;

  const LEVELS = [
    { name: "Garden", bugs: 6, speed: 1.55, gap: 92, heights: [0.62, 0.5, 0.7] },
    { name: "Windy path", bugs: 8, speed: 2.05, gap: 78, heights: [0.42, 0.58, 0.72, 0.5] },
    { name: "Dusk dash", bugs: 10, speed: 2.55, gap: 66, heights: [0.38, 0.66, 0.48, 0.74, 0.55] }
  ];

  let running = false;
  let level = 0;
  let score = 0;
  let lives = 3;
  let bugs = [];
  let spawned = 0;
  let spawnWait = 0;
  let catY = 0;
  let catVY = 0;
  let onGround = true;
  let clapT = 0;
  let ground = 560;
  let last = 0;
  let raf = 0;
  let finished = false;

  function resetLevelState() {
    bugs = [];
    spawned = 0;
    spawnWait = 20;
    catY = ground;
    catVY = 0;
    onGround = true;
    clapT = 0;
  }

  function hud() {
    hudLevel.textContent = "Level " + (level + 1) + " · " + LEVELS[level].name;
    hudScore.textContent = "Claps " + score;
    hudLives.textContent = "Lives " + lives;
  }

  function jump() {
    if (!running) return;
    if (onGround) {
      catVY = -11.4;
      onGround = false;
      clapT = 14;
    }
  }

  function spawnBug() {
    const spec = LEVELS[level];
    const h = spec.heights[spawned % spec.heights.length];
    bugs.push({
      x: W + 20,
      y: ground * h,
      r: 11,
      hit: false,
      wobble: Math.random() * Math.PI * 2
    });
    spawned += 1;
  }

  function drawCat() {
    const x = 78;
    const y = catY;
    ctx.save();
    ctx.translate(x, y);
    ctx.fillStyle = "#e39a3c";
    ctx.beginPath();
    ctx.ellipse(0, -28, 22, 26, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(-16, -46);
    ctx.lineTo(-22, -68);
    ctx.lineTo(-4, -50);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(16, -46);
    ctx.lineTo(22, -68);
    ctx.lineTo(4, -50);
    ctx.fill();
    ctx.fillStyle = "#f6d7a8";
    ctx.beginPath();
    ctx.ellipse(0, -22, 12, 10, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#2b2118";
    ctx.beginPath();
    ctx.arc(-7, -32, 2.2, 0, Math.PI * 2);
    ctx.arc(7, -32, 2.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#2b2118";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(0, -26);
    ctx.lineTo(0, -22);
    ctx.stroke();
    const clap = clapT > 0 ? 16 : 8;
    ctx.fillStyle = "#e39a3c";
    ctx.beginPath();
    ctx.ellipse(-clap, -40, 8, 6, -0.4, 0, Math.PI * 2);
    ctx.ellipse(clap, -40, 8, 6, 0.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawBug(b) {
    ctx.save();
    ctx.translate(b.x, b.y + Math.sin(b.wobble) * 4);
    ctx.fillStyle = "#2c2c2c";
    ctx.beginPath();
    ctx.ellipse(0, 0, 10, 7, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,.7)";
    ctx.beginPath();
    ctx.ellipse(-4, -6, 7, 4, -0.5, 0, Math.PI * 2);
    ctx.ellipse(5, -6, 7, 4, 0.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawWorld() {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#8fd0f5");
    g.addColorStop(0.55, "#c9e9fb");
    g.addColorStop(0.56, "#7dbe62");
    g.addColorStop(1, "#5ea24a");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "rgba(255,255,255,.85)";
    ctx.beginPath();
    ctx.ellipse(80, 90, 46, 18, 0, 0, Math.PI * 2);
    ctx.ellipse(250, 130, 58, 20, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#d9c7a2";
    ctx.fillRect(0, ground + 18, W, 8);
    ctx.fillStyle = "#f4efe4";
    for (let x = 8; x < W; x += 28) ctx.fillRect(x, ground + 26, 8, 36);
  }

  function loseLife() {
    lives -= 1;
    hud();
    if (lives <= 0) {
      running = false;
      overlay.hidden = false;
      overlayTitle.textContent = "The bugs won this nap";
      overlayText.textContent = "Tap to try the three-level demo again.";
      startBtn.textContent = "Play again";
      level = 0;
      score = 0;
      lives = 3;
    }
  }

  function nextLevelOrEnd() {
    if (level >= LEVELS.length - 1) {
      running = false;
      finished = true;
      overlay.hidden = true;
      endCard.hidden = false;
      endCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
      return;
    }
    level += 1;
    resetLevelState();
    hud();
    overlay.hidden = false;
    overlayTitle.textContent = "Level " + (level + 1);
    overlayText.textContent = LEVELS[level].name + " is faster. Tap to start.";
    startBtn.textContent = "Start level";
    running = false;
  }

  function step(ts) {
    if (!last) last = ts;
    const dt = Math.min(32, ts - last) / 16.67;
    last = ts;
    if (running) {
      const spec = LEVELS[level];
      if (spawned < spec.bugs) {
        spawnWait -= dt;
        if (spawnWait <= 0) {
          spawnBug();
          spawnWait = spec.gap / spec.speed;
        }
      }
      if (!onGround) {
        catVY += 0.52 * dt;
        catY += catVY * dt;
        if (catY >= ground) {
          catY = ground;
          catVY = 0;
          onGround = true;
        }
      }
      if (clapT > 0) clapT -= dt;
      const catBox = { x: 78, y: catY - 36 };
      for (let i = bugs.length - 1; i >= 0; i--) {
        const b = bugs[i];
        b.x -= spec.speed * 1.7 * dt;
        b.wobble += 0.18 * dt;
        const dx = b.x - catBox.x;
        const dy = b.y - catBox.y;
        if (!b.hit && clapT > 0 && dx * dx + dy * dy < 46 * 46) {
          b.hit = true;
          score += 1;
          hud();
          bugs.splice(i, 1);
          continue;
        }
        if (b.x < -20) {
          bugs.splice(i, 1);
          loseLife();
        }
      }
      if (spawned >= spec.bugs && bugs.length === 0 && lives > 0) nextLevelOrEnd();
    }
    drawWorld();
    bugs.forEach(drawBug);
    drawCat();
    raf = requestAnimationFrame(step);
  }

  function start() {
    if (finished) {
      finished = false;
      endCard.hidden = true;
      level = 0;
      score = 0;
      lives = 3;
    }
    overlay.hidden = true;
    resetLevelState();
    hud();
    running = true;
  }

  startBtn.addEventListener("click", start);
  canvas.addEventListener("pointerdown", function (ev) {
    ev.preventDefault();
    if (!running && !overlay.hidden) start();
    else jump();
  });
  window.addEventListener("keydown", function (ev) {
    if (ev.code === "Space" || ev.code === "ArrowUp") {
      ev.preventDefault();
      if (!running && !overlay.hidden) start();
      else jump();
    }
  });

  hud();
  resetLevelState();
  drawWorld();
  drawCat();
  raf = requestAnimationFrame(step);
})();
