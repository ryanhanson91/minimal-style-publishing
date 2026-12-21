(function () {
  const WORDS = window.WORD_LIST || [];
  const rowsEl = document.getElementById("guess-rows");
  const outEl = document.getElementById("matches");
  const countEl = document.getElementById("match-count");
  const addBtn = document.getElementById("add-guess");
  const resetBtn = document.getElementById("reset-helper");
  const MAX = 6;
  let guesses = [{ word: "", marks: [-1, -1, -1, -1, -1] }];

  function markName(m) {
    return m === 2 ? "green" : m === 1 ? "gold" : m === 0 ? "gray" : "unset";
  }

  function renderRows() {
    rowsEl.innerHTML = "";
    guesses.forEach(function (g, gi) {
      const row = document.createElement("div");
      row.className = "guess-row";
      const input = document.createElement("input");
      input.maxLength = 5;
      input.autocomplete = "off";
      input.spellcheck = false;
      input.placeholder = "GUESS";
      input.value = g.word;
      input.setAttribute("aria-label", "Guess " + (gi + 1));
      input.addEventListener("input", function () {
        g.word = input.value.toUpperCase().replace(/[^A-Z]/g, "").slice(0, 5);
        input.value = g.word;
        g.marks = [-1, -1, -1, -1, -1];
        row.querySelectorAll(".tile").forEach(function (tile, i) {
          tile.textContent = g.word[i] || "";
          tile.className = "tile unset";
        });
        solve();
      });
      row.appendChild(input);
      g.marks.forEach(function (m, i) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "tile " + markName(m);
        b.textContent = g.word[i] || "";
        b.setAttribute("aria-label", "Letter " + (i + 1) + " is " + markName(m));
        b.addEventListener("click", function () {
          g.marks[i] = g.marks[i] < 0 ? 0 : (g.marks[i] + 1) % 3;
          renderRows();
          solve();
        });
        row.appendChild(b);
      });
      rowsEl.appendChild(row);
    });
  }

  function matchesGuess(word, guess) {
    const w = word.toUpperCase();
    const g = guess.word;
    if (g.length !== 5) return true;
    const used = [false, false, false, false, false];
    for (let i = 0; i < 5; i++) {
      if (guess.marks[i] === 2) {
        if (w[i] !== g[i]) return false;
        used[i] = true;
      }
    }
    for (let i = 0; i < 5; i++) {
      if (guess.marks[i] === 1) {
        if (w[i] === g[i]) return false;
        let found = -1;
        for (let j = 0; j < 5; j++) {
          if (!used[j] && w[j] === g[i] && guess.marks[j] !== 2) {
            found = j;
            break;
          }
        }
        if (found < 0) return false;
        used[found] = true;
      }
    }
    for (let i = 0; i < 5; i++) {
      if (guess.marks[i] !== 0) continue;
      for (let j = 0; j < 5; j++) {
        if (!used[j] && w[j] === g[i]) return false;
      }
    }
    return true;
  }

  function solve() {
    const active = guesses.filter(function (g) {
      return g.word.length === 5 && g.marks.every(function (m) { return m >= 0; });
    });
    const hits = WORDS.filter(function (word) {
      return active.every(function (g) { return matchesGuess(word, g); });
    });
    countEl.textContent = hits.length + " possible word" + (hits.length === 1 ? "" : "s");
    outEl.innerHTML = hits.slice(0, 80).map(function (w) {
      return "<li>" + w.toUpperCase() + "</li>";
    }).join("");
    if (hits.length > 80) {
      outEl.innerHTML += "<li>and " + (hits.length - 80) + " more…</li>";
    }
  }

  addBtn.addEventListener("click", function () {
    if (guesses.length >= MAX) return;
    guesses.push({ word: "", marks: [-1, -1, -1, -1, -1] });
    renderRows();
  });
  resetBtn.addEventListener("click", function () {
    guesses = [{ word: "", marks: [-1, -1, -1, -1, -1] }];
    renderRows();
    solve();
  });

  renderRows();
  solve();
})();
