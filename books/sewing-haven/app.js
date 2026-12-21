/* The Sewing Haven — catalog rendering, problem finder, and detail view.
   All titles, prices, and links come from catalog.js. */
(function () {
  "use strict";

  var catalog = window.SEWING_HAVEN_CATALOG;
  if (!catalog) return;

  var booksById = {};
  var bundlesById = {};
  catalog.books.forEach(function (book) { booksById[book.id] = book; });
  catalog.bundles.forEach(function (bundle) { bundlesById[bundle.id] = bundle; });

  var lastFocus = null;
  var activeSymptom = null;

  function esc(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch];
    });
  }

  function safeUrl(url) {
    if (!url) return "";
    var value = String(url).trim();
    if (!value) return "";
    if (value.charAt(0) === "/" || value.charAt(0) === "#" || value.indexOf("./") === 0 || value.indexOf("../") === 0) {
      return value;
    }
    if (/^[a-z0-9._/-]+\.(svg|png|jpe?g|webp|gif|pdf)$/i.test(value)) return value;
    try {
      var parsed = new URL(value, window.location.origin);
      if (parsed.protocol === "http:" || parsed.protocol === "https:" || parsed.protocol === "mailto:") {
        return value;
      }
    } catch (err) {}
    return "";
  }

  function money(amount) {
    var n = Number(amount);
    if (!isFinite(n)) return "";
    return "$" + n.toFixed(n % 1 ? 2 : 0);
  }

  function symptomLabel(id) {
    var found = catalog.symptoms.filter(function (item) { return item.id === id; })[0];
    return found ? found.label : id;
  }

  function itemById(id) {
    return booksById[id] || bundlesById[id] || null;
  }

  function matchingBooks(symptomId) {
    return catalog.books.filter(function (book) {
      return book.problems.indexOf(symptomId) !== -1;
    });
  }

  function matchingBundles(symptomId) {
    return catalog.bundles.filter(function (bundle) {
      return bundle.problems.indexOf(symptomId) !== -1;
    });
  }

  function checkoutButton(item, extraClass) {
    var url = safeUrl(item.checkoutUrl);
    var label = item.type === "bundle" ? "Buy bundle PDF" : "Buy / Download PDF";
    if (url) {
      return '<a class="btn thread ' + (extraClass || "") + '" href="' + esc(url) + '">' + label + "</a>";
    }
    return '<button type="button" class="btn thread is-soon ' + (extraClass || "") + '" data-soon="' + esc(item.id) + '">' + label + "</button>";
  }

  function storeLinksHtml(item) {
    var links = (item.storeLinks || []).filter(function (link) { return safeUrl(link.url); });
    if (!links.length) return "";
    return '<p class="store-links">' + links.map(function (link) {
      return '<a href="' + esc(safeUrl(link.url)) + '" rel="noopener noreferrer">' + esc(link.label) + "</a>";
    }).join("") + "</p>";
  }

  function sampleHtml(item) {
    var url = safeUrl(item.sampleUrl);
    if (!url) return "";
    return '<p><a href="' + esc(url) + '">Read a sample chapter</a></p>';
  }

  function renderBanner() {
    var banner = document.getElementById("placeholder-banner");
    if (!banner) return;
    if (catalog.site.placeholderCatalog) {
      banner.hidden = false;
      banner.querySelector("p").textContent = catalog.site.placeholderNote;
    } else {
      banner.hidden = true;
    }
  }

  function renderFinder() {
    var grid = document.getElementById("symptom-grid");
    if (!grid) return;
    grid.innerHTML = catalog.symptoms.map(function (symptom) {
      return (
        '<button type="button" class="symptom" data-symptom="' + esc(symptom.id) + '" aria-pressed="false">' +
          "<strong>" + esc(symptom.label) + "</strong>" +
          '<span class="hint">' + esc(symptom.hint) + "</span>" +
        "</button>"
      );
    }).join("");
  }

  function renderBooks() {
    var list = document.getElementById("guide-grid");
    if (!list) return;
    list.innerHTML = catalog.books.map(function (book) {
      return (
        '<li class="card" data-id="' + esc(book.id) + '" data-problems="' + esc(book.problems.join(" ")) + '">' +
          '<img class="cover" src="' + esc(safeUrl(book.cover) || book.cover) + '" alt="' + esc(book.coverAlt || book.title) + '" width="132" height="176">' +
          "<div>" +
            (book.placeholder ? '<span class="badge-ph">Placeholder</span>' : "") +
            '<h3><button type="button" data-open="' + esc(book.id) + '">' + esc(book.title) + "</button></h3>" +
            '<p class="small">' + esc(book.subtitle) + "</p>" +
            '<p class="price">' + money(book.price) + " · PDF</p>" +
            '<div class="tags">' + book.problems.map(function (id) {
              return '<span class="tag">' + esc(symptomLabel(id)) + "</span>";
            }).join("") + "</div>" +
            '<div class="card-actions">' +
              '<button type="button" class="btn ghost" data-open="' + esc(book.id) + '">See what’s inside</button>' +
              checkoutButton(book) +
            "</div>" +
          "</div>" +
        "</li>"
      );
    }).join("");
  }

  function renderBundles() {
    var list = document.getElementById("bundle-grid");
    if (!list) return;
    list.innerHTML = catalog.bundles.map(function (bundle) {
      var included = bundle.includes.map(function (id) {
        var book = booksById[id];
        return book ? esc(book.title) : esc(id);
      });
      return (
        '<article class="bundle' + (bundle.recommended ? " is-recommended" : "") + '" data-id="' + esc(bundle.id) + '" data-problems="' + esc(bundle.problems.join(" ")) + '">' +
          '<img src="' + esc(safeUrl(bundle.cover) || bundle.cover) + '" alt="' + esc(bundle.coverAlt || bundle.title) + '" width="180" height="240">' +
          (bundle.badge ? '<span class="save">' + esc(bundle.badge) + "</span>" : "") +
          (bundle.placeholder ? '<span class="badge-ph">Placeholder</span>' : "") +
          "<h3>" + esc(bundle.title) + "</h3>" +
          '<p class="small">' + esc(bundle.subtitle) + "</p>" +
          '<p class="price">' + money(bundle.price) +
            (bundle.compareAt ? ' <span class="muted"><s>' + money(bundle.compareAt) + "</s></span>" : "") +
          "</p>" +
          '<div class="grow"><p>' + esc(bundle.blurb) + "</p><p class=\"small\">What’s included</p><ul>" +
            included.map(function (title) { return "<li>" + title + "</li>"; }).join("") +
          "</ul></div>" +
          '<div class="card-actions">' +
            '<button type="button" class="btn ghost" data-open="' + esc(bundle.id) + '">Bundle details</button>' +
            checkoutButton(bundle) +
          "</div>" +
        "</article>"
      );
    }).join("");

    var table = document.getElementById("price-compare");
    if (!table) return;
    var rows = catalog.books.map(function (book) {
      return "<tr><td>" + esc(book.title) + "</td><td>Individual PDF</td><td>" + money(book.price) + "</td><td>—</td></tr>";
    }).concat(catalog.bundles.map(function (bundle) {
      var save = bundle.compareAt ? money(bundle.compareAt - bundle.price) : "—";
      return "<tr><td>" + esc(bundle.title) + "</td><td>Bundle · " + bundle.includes.length + " PDFs</td><td>" + money(bundle.price) + "</td><td>" + save + "</td></tr>";
    }));
    table.querySelector("tbody").innerHTML = rows.join("");
  }

  function renderFaqs() {
    var root = document.getElementById("faq-list");
    if (!root) return;
    root.innerHTML = catalog.faqs.map(function (item) {
      return "<details><summary>" + esc(item.q) + "</summary><p>" + esc(item.a) + "</p></details>";
    }).join("");
  }

  function renderSampleSection() {
    var slot = document.getElementById("sample-section");
    if (!slot) return;
    var withSample = catalog.books.concat(catalog.bundles).filter(function (item) {
      return safeUrl(item.sampleUrl);
    });
    if (!withSample.length) {
      slot.hidden = true;
      return;
    }
    slot.hidden = false;
    slot.querySelector("[data-sample-links]").innerHTML = withSample.map(function (item) {
      return '<a class="btn ghost" href="' + esc(safeUrl(item.sampleUrl)) + '">' + esc(item.title) + " sample</a>";
    }).join("");
  }

  function setMatches(symptomId) {
    activeSymptom = symptomId;
    document.querySelectorAll(".symptom").forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-symptom") === symptomId ? "true" : "false");
    });

    var books = matchingBooks(symptomId);
    var bundles = matchingBundles(symptomId);
    var result = document.getElementById("finder-result");
    var symptom = catalog.symptoms.filter(function (item) { return item.id === symptomId; })[0];

    document.querySelectorAll(".card, .bundle").forEach(function (el) {
      var problems = (el.getAttribute("data-problems") || "").split(" ");
      var match = problems.indexOf(symptomId) !== -1;
      el.classList.toggle("is-match", match);
      el.classList.toggle("is-dim", !match);
    });

    if (!result || !symptom) return;
    result.hidden = false;
    result.innerHTML =
      "<p><strong>" + esc(symptom.label) + ".</strong> " + esc(symptom.hint) +
      " These guides and bundles match that problem.</p>" +
      '<ul class="match-list">' +
        books.map(function (book) {
          return '<li><button type="button" data-open="' + esc(book.id) + '">' + esc(book.title) + " · " + money(book.price) + "</button></li>";
        }).join("") +
        bundles.map(function (bundle) {
          return '<li><button type="button" data-open="' + esc(bundle.id) + '">' + esc(bundle.title) + " · " + money(bundle.price) + "</button></li>";
        }).join("") +
      "</ul>" +
      '<p class="row"><a class="btn" href="#guides">See highlighted guides</a>' +
      '<button type="button" class="btn ghost" id="clear-finder">Show every guide</button></p>';
  }

  function clearMatches() {
    activeSymptom = null;
    document.querySelectorAll(".symptom").forEach(function (btn) {
      btn.setAttribute("aria-pressed", "false");
    });
    document.querySelectorAll(".card, .bundle").forEach(function (el) {
      el.classList.remove("is-match", "is-dim");
    });
    var result = document.getElementById("finder-result");
    if (result) {
      result.hidden = true;
      result.innerHTML = "";
    }
  }

  function detailHtml(item) {
    var specs = catalog.site.pdfSpecs;
    var included = "";
    if (item.type === "bundle") {
      included =
        "<h3>What’s included</h3><ul>" +
        item.includes.map(function (id) {
          var book = booksById[id];
          return "<li>" + esc(book ? book.title : id) + (book ? " — " + money(book.price) : "") + "</li>";
        }).join("") +
        "</ul>";
    }
    var problems = (item.problemsSolved || item.problems.map(symptomLabel));
    var toc = item.toc
      ? "<h3>What’s inside</h3><ol>" + item.toc.map(function (line) { return "<li>" + esc(line) + "</li>"; }).join("") + "</ol>"
      : "";
    var pdfUrl = safeUrl(item.pdfUrl);
    return (
      '<div class="modal-top">' +
        '<img src="' + esc(safeUrl(item.cover) || item.cover) + '" alt="' + esc(item.coverAlt || item.title) + '" width="150" height="200">' +
        "<div>" +
          (item.placeholder ? '<span class="badge-ph">Placeholder listing</span>' : "") +
          "<h2 id=\"modal-title\">" + esc(item.title) + "</h2>" +
          '<p class="muted">' + esc(item.subtitle || "") + "</p>" +
          '<p class="price">' + money(item.price) +
            (item.compareAt ? ' <span class="muted"><s>' + money(item.compareAt) + "</s></span>" : "") +
            " · Instant PDF</p>" +
          "<p>" + esc(item.blurb) + "</p>" +
        "</div>" +
      "</div>" +
      "<h3>Problems this solves</h3><ul>" +
        problems.map(function (line) { return "<li>" + esc(line) + "</li>"; }).join("") +
      "</ul>" +
      included +
      toc +
      "<h3>PDF specs</h3>" +
      '<dl class="specs">' +
        "<div><dt>Format</dt><dd>" + esc(specs.format) + (item.pages ? " · " + item.pages + " pages" : "") + "</dd></div>" +
        "<div><dt>Delivery</dt><dd>" + esc(specs.delivery) + "</dd></div>" +
        "<div><dt>Use</dt><dd>" + esc(specs.use) + "</dd></div>" +
        "<div><dt>License</dt><dd>" + esc(specs.drm) + "</dd></div>" +
      "</dl>" +
      sampleHtml(item) +
      storeLinksHtml(item) +
      '<p class="row">' + checkoutButton(item) +
        (pdfUrl ? '<a class="btn ghost" href="' + esc(pdfUrl) + '">Download PDF</a>' : "") +
        '<button type="button" class="btn ghost" data-close-modal>Close</button></p>' +
      '<div class="notice" id="checkout-notice" hidden>Checkout is not live yet. Add the real payment or download URL for this title in catalog.js.</div>'
    );
  }

  function openModal(id, updateHash) {
    var item = itemById(id);
    var modal = document.getElementById("detail-modal");
    var panel = document.getElementById("modal-panel");
    if (!item || !modal || !panel) return;
    lastFocus = document.activeElement;
    panel.innerHTML = '<button type="button" class="modal-close" data-close-modal aria-label="Close details">×</button><div class="modal-scroll">' + detailHtml(item) + "</div>";
    modal.hidden = false;
    document.body.style.overflow = "hidden";
    var closeBtn = panel.querySelector(".modal-close");
    if (closeBtn) closeBtn.focus();
    if (updateHash !== false) {
      history.replaceState(null, "", "#guide/" + encodeURIComponent(id));
    }
  }

  function closeModal() {
    var modal = document.getElementById("detail-modal");
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    document.body.style.overflow = "";
    if (location.hash.indexOf("#guide/") === 0) {
      history.replaceState(null, "", location.pathname + location.search);
    }
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function trapFocus(event) {
    var modal = document.getElementById("detail-modal");
    if (!modal || modal.hidden || event.key !== "Tab") return;
    var focusable = modal.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
    if (!focusable.length) return;
    var first = focusable[0];
    var last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  function showSoonNotice() {
    var notice = document.getElementById("checkout-notice");
    if (notice) {
      notice.hidden = false;
      return;
    }
    window.alert("Checkout is not live yet. Add the real payment or download URL in catalog.js.");
  }

  function injectJsonLd() {
    var books = catalog.books.map(function (book) {
      return {
        "@type": "Book",
        name: book.title,
        description: book.blurb,
        bookFormat: "https://schema.org/EBook",
        publisher: { "@type": "Organization", name: catalog.site.publisher },
        offers: {
          "@type": "Offer",
          price: Number(book.price).toFixed(2),
          priceCurrency: catalog.site.currency,
          availability: book.checkoutUrl ? "https://schema.org/InStock" : "https://schema.org/PreOrder",
          url: catalog.site.canonical + "#guide/" + book.id
        }
      };
    });
    var data = {
      "@context": "https://schema.org",
      "@graph": [
        {
          "@type": "WebSite",
          name: catalog.site.name,
          url: catalog.site.canonical,
          publisher: { "@type": "Organization", name: catalog.site.publisher, url: "https://minimalstylepublishing.com/" }
        },
        {
          "@type": "FAQPage",
          mainEntity: catalog.faqs.map(function (item) {
            return { "@type": "Question", name: item.q, acceptedAnswer: { "@type": "Answer", text: item.a } };
          })
        }
      ].concat(books)
    };
    var script = document.getElementById("catalog-jsonld");
    if (script) script.textContent = JSON.stringify(data);
  }

  function openFromHash() {
    var match = location.hash.match(/^#guide\/([^/]+)$/);
    if (match) openModal(decodeURIComponent(match[1]), false);
  }

  document.addEventListener("click", function (event) {
    var symptomBtn = event.target.closest("[data-symptom]");
    if (symptomBtn) {
      var id = symptomBtn.getAttribute("data-symptom");
      if (activeSymptom === id) clearMatches();
      else setMatches(id);
      return;
    }
    if (event.target.id === "clear-finder") {
      clearMatches();
      return;
    }
    var openBtn = event.target.closest("[data-open]");
    if (openBtn) {
      openModal(openBtn.getAttribute("data-open"));
      return;
    }
    if (event.target.closest("[data-close-modal]") || event.target.classList.contains("modal-backdrop")) {
      closeModal();
      return;
    }
    var soon = event.target.closest("[data-soon]");
    if (soon) {
      var itemId = soon.getAttribute("data-soon");
      if (document.getElementById("detail-modal").hidden) openModal(itemId);
      showSoonNotice();
    }
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") closeModal();
    trapFocus(event);
  });

  window.addEventListener("hashchange", openFromHash);

  renderBanner();
  renderFinder();
  renderBooks();
  renderBundles();
  renderFaqs();
  renderSampleSection();
  injectJsonLd();
  openFromHash();
})();
