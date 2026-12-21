/* Cozy cat picks.
   Swap a url for an approved affiliate tracking link. The /cozy-cat-picks
   page reads this list and draws the cards. These are the real brand pages
   until a tracking link is ready. */
(function () {
  var picks = [
    {
      name: "Tuft & Paw",
      kind: "Modern cat furniture",
      line: "For the cat who naps like it's a job.",
      url: "https://www.tuftandpaw.com",
      link: "See the furniture"
    },
    {
      name: "PETLIBRO",
      kind: "Automatic water fountain",
      line: "Fresh running water without refilling the bowl three times a day.",
      url: "https://petlibro.com",
      link: "See the fountain"
    },
    {
      name: "PETLIBRO",
      kind: "Automatic feeder",
      line: "Keeps breakfast on schedule even when you sleep in.",
      url: "https://petlibro.com",
      link: "See the feeder"
    },
    {
      name: "Etsy",
      kind: "Handmade and personalized cat gifts",
      line: "Small-shop finds for the friend whose camera roll is 90% cat.",
      url: "https://www.etsy.com/search?q=personalized+cat+gift",
      link: "Browse the gifts"
    },
    {
      name: "Meowbox",
      kind: "A monthly cat box",
      line: "A monthly box of toys and treats that buys you ten quiet minutes.",
      url: "https://www.meowbox.com",
      link: "See Meowbox"
    },
    {
      name: "Tuft & Paw",
      kind: "Cozy cat window hammock",
      line: "Front-row birdwatching for sunny afternoons.",
      url: "https://www.tuftandpaw.com",
      link: "See the hammock"
    }
  ];

  var root = document.getElementById("cat-picks");
  if (!root) return;

  picks.forEach(function (item) {
    var card = document.createElement("li");
    card.className = "pick";

    var label = document.createElement("p");
    label.className = "pick-label";
    label.textContent = "Affiliate link";

    var name = document.createElement("h2");
    name.className = "pick-name";
    name.textContent = item.name;

    var kind = document.createElement("p");
    kind.className = "pick-kind";
    kind.textContent = item.kind;

    var line = document.createElement("p");
    line.className = "pick-line";
    line.textContent = item.line;

    var go = document.createElement("p");
    go.className = "pick-go";
    var anchor = document.createElement("a");
    anchor.href = item.url;
    anchor.rel = "sponsored noopener noreferrer";
    anchor.target = "_blank";
    anchor.textContent = item.link;
    var note = document.createElement("span");
    note.className = "visually-hidden";
    note.textContent = " (opens in a new tab)";
    anchor.appendChild(note);
    go.appendChild(anchor);

    card.appendChild(label);
    card.appendChild(name);
    card.appendChild(kind);
    card.appendChild(line);
    card.appendChild(go);
    root.appendChild(card);
  });
})();
