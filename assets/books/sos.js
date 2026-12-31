(function () {
  var finder = window.SOS_FINDER || [];
  var pics = window.SOS_PICS || {};
  var titles = window.SOS_TITLES || [];
  var words = window.SOS_WORDS || {};
  var BUY = "https://sos.sewinghaven.com/";
  var $ = function (id) { return document.getElementById(id); };
  var all = function (sel, root) { return [].slice.call((root || document).querySelectorAll(sel)); };
  var calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var current = finder[0] ? finder[0].key : "loops";

  function buyHref(key) {
    return key ? BUY + "?s=" + encodeURIComponent(key) : BUY;
  }

  function setBuyLinks(key) {
    all("[data-sos-buy]").forEach(function (a) { a.href = buyHref(key); });
  }

  function setHero(item) {
    var h1 = $("sos-h1");
    if (h1 && item.h1) {
      h1.innerHTML = "<span></span> <span></span>";
      h1.children[0].textContent = item.h1[0];
      h1.children[1].textContent = item.h1[1];
    }
    var fold = $("sos-hero-fold");
    var shot = $("sos-hero-shot");
    var img = $("sos-hero-img");
    if (!fold || !shot || !img) return;
    if (item.hero === "fold" || item.key === "loops") {
      fold.hidden = false;
      shot.hidden = true;
    } else {
      fold.hidden = true;
      shot.hidden = false;
      img.src = item.tile.src;
      img.width = item.tile.w;
      img.height = item.tile.h;
      img.alt = item.name;
    }
  }

  function showAnswer(key, scroll) {
    var item = finder.filter(function (f) { return f.key === key; })[0] || finder[0];
    if (!item) return;
    current = item.key;
    all("[data-pick]").forEach(function (b) {
      b.setAttribute("aria-pressed", b.dataset.pick === item.key ? "true" : "false");
    });
    all(".sos-answer").forEach(function (el) { el.hidden = el.id !== "a-" + item.key; });
    setHero(item);
    setBuyLinks(item.key);
    if (scroll) {
      var answers = $("sos-answers");
      if (answers && answers.getBoundingClientRect().top > innerHeight * 0.5) {
        answers.scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" });
      }
    }
  }

  all("[data-pick]").forEach(function (b) {
    b.addEventListener("click", function () { showAnswer(b.dataset.pick, true); });
  });

  all("[data-say]").forEach(function (b) {
    b.addEventListener("click", function () {
      var card = b.closest("article");
      all(".sos-after", card).forEach(function (el) { el.hidden = !el.classList.contains(b.dataset.say); });
      var open = card.querySelector(".sos-after:not([hidden])");
      if (open) open.scrollIntoView({ block: "center", behavior: calm ? "auto" : "smooth" });
    });
  });

  var asked = "";
  try { asked = new URLSearchParams(location.search).get("s") || ""; } catch (e) { asked = ""; }
  if (asked === "new") asked = "";
  var start = finder.filter(function (f) { return f.key === asked; })[0];
  showAnswer(start ? start.key : current, false);

  var items = all("#sos-list li");
  var box = $("find-word");
  var tally = $("tally");
  var more = $("more");
  var short = matchMedia("(max-width: 719px)").matches;
  var FIRST = 10;
  var COMMON = {};
  "the my is it in on of and or to at when won wont not keeps keep stitch stitches thread threads machine sewing fabric problem".split(" ").forEach(function (w) { COMMON[w] = 1; });

  function showList() {
    if (!box) return;
    var typed = box.value.toLowerCase().replace(/[^a-z0-9\s-]/g, " ").split(/\s+/).filter(function (w) { return w.length > 1; });
    var telling = typed.filter(function (w) { return !COMMON[w]; });
    if (telling.length) typed = telling;
    var hits = 0;
    items.forEach(function (li, i) {
      var text = li.textContent.toLowerCase();
      var yes = typed.every(function (w) {
        if (text.indexOf(w) >= 0) return true;
        return Object.keys(words).some(function (k) { return k.indexOf(w) === 0 && words[k].indexOf(i + 1) >= 0; });
      });
      if (yes) hits += 1;
      li.hidden = !yes || (short && !typed.length && hits > FIRST);
    });
    if (more) more.hidden = !(short && !typed.length);
    if (tally) {
      tally.textContent = !typed.length ? ""
        : hits === 0 ? "Nothing under that word. Try a part of the machine, like needle or bobbin. If your problem really isn\u2019t here, this isn\u2019t the book for it."
        : hits === 1 ? "One page on that:" : hits + " pages on that:";
    }
  }
  if (box) {
    box.addEventListener("input", showList);
    if (more) more.addEventListener("click", function () { short = false; showList(); });
    showList();
  }

  var bar = $("buybar");
  var seen = {};
  if (bar && "IntersectionObserver" in window && $("hero-buy") && $("offer")) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen[e.target.id] = e.isIntersecting; });
      bar.classList.toggle("on", !seen["hero-buy"] && !seen.offer && scrollY > 300);
    });
    io.observe($("hero-buy"));
    io.observe($("offer"));
  }
})();
