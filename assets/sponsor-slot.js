/* Fills every [data-sponsor-slot] from window.MSP_SPONSORS. */
(function () {
  var PAID = { sponsor: 1, adswap: 1, affiliate: 1 };
  var slots = document.querySelectorAll("[data-sponsor-slot]");
  if (!slots.length) return;

  var all = (window.MSP_SPONSORS || []).filter(function (item) {
    return item && item.active !== false && item.title && item.href;
  });
  var paid = all.filter(function (item) { return PAID[item.kind]; });
  var house = all.filter(function (item) { return item.kind === "house"; });
  var open = null;
  all.forEach(function (item) { if (item.kind === "open" && !open) open = item; });

  var rotating = paid.length ? [paid[0]] : house;
  var side = paid.length > 1 ? paid[1] : open;
  if (side && rotating.length && side.id && rotating[0].id === side.id) side = null;
  if (!rotating.length && !side) return;

  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function dayNumber() {
    var now = new Date();
    var start = new Date(now.getFullYear(), 0, 0);
    return Math.floor((now - start) / 86400000);
  }

  function kickerFor(item) {
    if (item.kicker) return item.kicker;
    if (item.kind === "adswap") return "AdSwap";
    if (item.kind === "affiliate") return "Cozy Cat Picks";
    if (item.kind === "open") return "This spot is open";
    if (PAID[item.kind]) return "Featured";
    return "From the studio";
  }

  function card(item, rotate) {
    var a = document.createElement("a");
    var kind = item.kind || "house";
    a.className = "sponsor-card" + (kind === "open" ? " is-open" : (PAID[kind] ? " is-paid" : " is-house"));
    a.href = item.href;
    if (/^https?:/i.test(item.href)) a.rel = "noopener noreferrer";
    if (rotate) a.setAttribute("data-rotate", "true");

    var mark = document.createElement("span");
    mark.className = "sponsor-mark";
    if (item.image) {
      var img = document.createElement("img");
      img.src = item.image;
      img.alt = "";
      img.width = 52;
      img.height = 52;
      mark.appendChild(img);
    } else {
      mark.setAttribute("aria-hidden", "true");
      mark.textContent = kind === "open" ? "+" : (item.title || "·").trim().charAt(0);
    }

    var copy = document.createElement("span");
    copy.className = "sponsor-copy";
    var k = document.createElement("span");
    k.className = "sponsor-kicker";
    k.textContent = kickerFor(item);
    var title = document.createElement("strong");
    title.textContent = item.title;
    var text = document.createElement("span");
    text.className = "sponsor-text";
    text.textContent = item.text || "";
    copy.appendChild(k);
    copy.appendChild(title);
    if (item.text) copy.appendChild(text);
    if (item.cta) {
      var cta = document.createElement("span");
      cta.className = "sponsor-cta";
      cta.textContent = item.cta;
      copy.appendChild(cta);
    }
    a.appendChild(mark);
    a.appendChild(copy);
    return a;
  }

  function mount(root) {
    var index = rotating.length ? dayNumber() % rotating.length : 0;
    if (rotating.length) root.appendChild(card(rotating[index], rotating.length > 1));
    if (side) root.appendChild(card(side, false));
    root.hidden = false;

    if (rotating.length < 2 || reduce) return;
    var paused = false;
    root.addEventListener("mouseenter", function () { paused = true; });
    root.addEventListener("mouseleave", function () { paused = false; });
    root.addEventListener("focusin", function () { paused = true; });
    root.addEventListener("focusout", function () { paused = false; });
    window.setInterval(function () {
      if (paused || document.hidden) return;
      var current = root.querySelector("[data-rotate]");
      if (!current) return;
      current.classList.add("is-fading");
      window.setTimeout(function () {
        index = (index + 1) % rotating.length;
        var next = card(rotating[index], true);
        next.classList.add("is-fading");
        if (current.parentNode) current.parentNode.replaceChild(next, current);
        window.requestAnimationFrame(function () {
          window.requestAnimationFrame(function () { next.classList.remove("is-fading"); });
        });
      }, 220);
    }, 9000);
  }

  Array.prototype.forEach.call(slots, mount);
})();
