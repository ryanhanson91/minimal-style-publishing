/* Live apps carousel on the Minimal Style Publishing homepage. */
(function () {
  var root = document.getElementById('showcase');
  if (!root) return;
  var track = root.querySelector('.sc-track');
  var slides = Array.prototype.slice.call(root.querySelectorAll('.sc-slide'));
  var pills = Array.prototype.slice.call(root.querySelectorAll('.sc-pill'));
  var count = root.querySelector('.sc-count b');
  var live = root.querySelector('.sc-live');
  var n = slides.length;
  var index = 0;
  var DELAY = 6000;
  var timer = null;
  var hovering = false;
  var focused = false;
  var userPaused = false;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function show(i, announce) {
    index = (i + n) % n;
    track.style.transform = 'translateX(-' + (index * 100) + '%)';
    slides.forEach(function (s, k) {
      var on = k === index;
      s.classList.toggle('is-active', on);
      if (on) { s.removeAttribute('aria-hidden'); s.removeAttribute('inert'); }
      else { s.setAttribute('aria-hidden', 'true'); s.setAttribute('inert', ''); }
    });
    pills.forEach(function (p, k) {
      var on = k === index;
      p.setAttribute('aria-selected', on ? 'true' : 'false');
      p.tabIndex = on ? 0 : -1;
    });
    if (count) count.textContent = String(index + 1);
    if (announce && live) {
      var label = slides[index].getAttribute('aria-label') || '';
      live.textContent = label.replace(/^(\d+) of (\d+): /, 'Slide $1 of $2: ');
    }
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; } }
  function start() {
    stop();
    if (reduce || userPaused || hovering || focused || document.hidden) return;
    timer = setInterval(function () { show(index + 1, false); }, DELAY);
  }
  function go(i, announce) { userPaused = true; stop(); show(i, announce !== false); }

  root.querySelectorAll('.sc-arrow').forEach(function (b) {
    b.addEventListener('click', function () { go(index + Number(b.getAttribute('data-dir'))); });
  });
  pills.forEach(function (p, k) {
    p.addEventListener('click', function () { go(k); });
  });
  root.addEventListener('keydown', function (e) {
    var t = e.target;
    var inTabs = t && t.getAttribute && t.getAttribute('role') === 'tab';
    if (e.key === 'ArrowRight') { e.preventDefault(); go(index + 1); if (inTabs) pills[index].focus(); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); go(index - 1); if (inTabs) pills[index].focus(); }
    else if (inTabs && e.key === 'Home') { e.preventDefault(); go(0); pills[0].focus(); }
    else if (inTabs && e.key === 'End') { e.preventDefault(); go(n - 1); pills[n - 1].focus(); }
  });

  // Touch / pen swipe
  var vp = root.querySelector('.sc-viewport');
  var sx = 0, sy = 0, tracking = false, swiped = false;
  vp.addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'mouse') return;
    sx = e.clientX; sy = e.clientY; tracking = true; swiped = false;
    userPaused = true; stop();
  });
  vp.addEventListener('pointerup', function (e) {
    if (!tracking) return;
    tracking = false;
    var dx = e.clientX - sx, dy = e.clientY - sy;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.2) {
      swiped = true;
      show(index + (dx < 0 ? 1 : -1), true);
    }
  });
  vp.addEventListener('pointercancel', function () { tracking = false; });
  vp.addEventListener('click', function (e) { if (swiped) { e.preventDefault(); e.stopPropagation(); swiped = false; } }, true);

  // Pause on hover / focus
  root.addEventListener('mouseenter', function () { hovering = true; stop(); });
  root.addEventListener('mouseleave', function () { hovering = false; start(); });
  root.addEventListener('focusin', function () { focused = true; stop(); });
  root.addEventListener('focusout', function (e) {
    if (!root.contains(e.relatedTarget)) { focused = false; start(); }
  });
  document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else start(); });

  show(0, false);
  start();
})();
