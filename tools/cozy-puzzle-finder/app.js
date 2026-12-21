(function () {
  const GAMES = {
    nappy: {
      name: "Nappy Cat",
      blurb: "A cozy cat logic puzzle: one cat in every row, column, and cushion, and no two cats touching.",
      href: "/apps/nappy-cat/",
      store: "https://apps.apple.com/app/id6847937350",
      live: true
    },
    phi: {
      name: "Phi Bloom",
      blurb: "A calm rhythm game. Tap on the golden angle and grow Fibonacci spirals, one seed at a time.",
      href: "/apps/phi-bloom/",
      store: "https://apps.apple.com/app/id6847935787",
      live: true
    },
    clappy: {
      name: "Clappy Cat",
      blurb: "A one-tap timing arcade game. Jump, clap the bug, and try not to let one sneak past.",
      href: "https://apps.apple.com/us/app/clappy-cat/id6788900569",
      store: "https://apps.apple.com/us/app/clappy-cat/id6788900569",
      live: true
    },
    winnow: {
      name: "Winnow: Word Duel",
      blurb: "A word duel. Take turns shrinking the dictionary until your opponent cannot name a word.",
      href: "/apps/winnow/",
      store: "",
      live: false
    }
  };

  const QUESTIONS = [
    {
      q: "What kind of evening is this?",
      a: [
        { t: "A quiet puzzle with a cup of tea", s: { nappy: 3, phi: 1 } },
        { t: "Something rhythmic and pretty", s: { phi: 3, nappy: 1 } },
        { t: "A quick burst of arcade energy", s: { clappy: 3 } },
        { t: "A clever word challenge", s: { winnow: 3 } }
      ]
    },
    {
      q: "How do you like to think?",
      a: [
        { t: "Slow logic, one deduction at a time", s: { nappy: 3 } },
        { t: "Patterns, spirals, and timing", s: { phi: 2, clappy: 1 } },
        { t: "Reflexes and split-second taps", s: { clappy: 3 } },
        { t: "Letters, rules, and outsmarting a rival", s: { winnow: 3 } }
      ]
    },
    {
      q: "Pick a mood.",
      a: [
        { t: "Sleepy cats and colored cushions", s: { nappy: 3 } },
        { t: "Golden flowers and calm focus", s: { phi: 3 } },
        { t: "A tabby on hind legs, clapping flies", s: { clappy: 3 } },
        { t: "A shrinking dictionary and a smug win", s: { winnow: 3 } }
      ]
    },
    {
      q: "How long should a session last?",
      a: [
        { t: "A few unhurried minutes", s: { nappy: 2, phi: 2 } },
        { t: "One short daily ritual", s: { nappy: 2, winnow: 1, phi: 1 } },
        { t: "A handful of punchy levels", s: { clappy: 3 } },
        { t: "A full duel until someone is stuck", s: { winnow: 3 } }
      ]
    }
  ];

  const root = document.getElementById("quiz");
  const result = document.getElementById("quiz-result");
  let step = 0;
  const scores = { nappy: 0, phi: 0, clappy: 0, winnow: 0 };

  function renderQuestion() {
    result.hidden = true;
    const item = QUESTIONS[step];
    root.innerHTML = "<p class='eyebrow'>Question " + (step + 1) + " of 4</p><h2>" + item.q + "</h2>";
    const list = document.createElement("div");
    list.className = "chip-row";
    item.a.forEach(function (opt) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "chip";
      b.textContent = opt.t;
      b.addEventListener("click", function () {
        Object.keys(opt.s).forEach(function (k) { scores[k] += opt.s[k]; });
        step += 1;
        if (step >= QUESTIONS.length) showResult();
        else renderQuestion();
      });
      list.appendChild(b);
    });
    root.appendChild(list);
  }

  function showResult() {
    root.innerHTML = "";
    let best = "nappy";
    Object.keys(scores).forEach(function (k) {
      if (scores[k] > scores[best]) best = k;
    });
    const g = GAMES[best];
    result.hidden = false;
    result.innerHTML = "<p class='eyebrow'>Your match</p><h2>" + g.name + "</h2><p>" + g.blurb + "</p>";
    const row = document.createElement("p");
    row.className = "row";
    const more = document.createElement("a");
    more.className = "btn";
    more.href = g.href;
    more.textContent = g.live && g.href.indexOf("http") === 0 ? "View on the App Store" : "Learn more";
    row.appendChild(more);
    if (g.store && g.href !== g.store) {
      const store = document.createElement("a");
      store.className = "btn store";
      store.href = g.store;
      store.textContent = "Download on the App Store";
      row.appendChild(store);
    } else if (!g.live) {
      const soon = document.createElement("span");
      soon.className = "soon-note";
      soon.textContent = "Coming Soon on the App Store";
      row.appendChild(soon);
    }
    result.appendChild(row);
    const again = document.createElement("button");
    again.type = "button";
    again.className = "btn ghost";
    again.textContent = "Take the quiz again";
    again.addEventListener("click", function () {
      step = 0;
      scores.nappy = scores.phi = scores.clappy = scores.winnow = 0;
      renderQuestion();
    });
    result.appendChild(again);
  }

  renderQuestion();
})();
