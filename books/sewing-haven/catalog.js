/**
 * The Sewing Haven — catalog data
 *
 * EDIT THIS FILE to drop in the real catalog. You should not need to edit
 * index.html, style.css, or app.js for titles, prices, covers, or checkout links.
 *
 * How to update:
 * 1. Replace placeholder titles, blurbs, chapter lists, and prices in `books` and `bundles`.
 * 2. Point each `cover` at a real image (SVG, JPG, PNG, or WebP). Paths are relative
 *    to /books/sewing-haven/.
 * 3. Paste the live checkout URL into `checkoutUrl`
 *    (Gumroad, Stripe Payment Link, Lemon Squeezy, Payhip, or similar).
 * 4. If checkout does not email the file, paste the delivered PDF URL into `pdfUrl`.
 * 5. Optional extras, left empty until you want them:
 *    - sampleUrl: a free sample-chapter PDF or preview page
 *    - storeLinks: [{ label: "Amazon", url: "https://..." }, { label: "KDP", url: "..." }]
 * 6. Set site.placeholderCatalog to false when the real titles, prices, and links are live.
 *
 * Prices are numbers in USD. The page formats them. Bundle `compareAt` is the
 * sum of the included individual prices, used for the savings badge.
 */
window.SEWING_HAVEN_CATALOG = {
  site: {
    name: "The Sewing Haven",
    tagline: "Practical guides for sewing-machine problems",
    publisher: "Minimal Style Publishing",
    publisherUrl: "/",
    canonical: "https://minimalstylepublishing.com/books/sewing-haven/",
    currency: "USD",
    placeholderCatalog: true,
    placeholderNote:
      "Placeholder catalog: titles, prices, covers, and checkout links are stand-ins. Replace them in catalog.js.",
    supportEmail: "support@minimalstylepublishing.com",
    pdfSpecs: {
      format: "PDF",
      delivery: "Instant download after checkout",
      use: "Printable, and tablet-friendly for iPad or Android",
      drm: "Personal-use license. Keep a backup copy."
    }
  },

  /* Problem-finder symptoms. Each id is also used as a tag on books and bundles. */
  symptoms: [
    {
      id: "skipped-stitches",
      label: "Skipped stitches",
      hint: "The needle goes down, but the stitch never forms."
    },
    {
      id: "birds-nest",
      label: "Thread bunching under the fabric",
      hint: "A bird’s nest or wad of thread on the underside."
    },
    {
      id: "thread-breaks",
      label: "Snapping or shredding thread",
      hint: "The top or bobbin thread keeps breaking mid-seam."
    },
    {
      id: "uneven-tension",
      label: "Uneven tension",
      hint: "Loops on top, loops underneath, or a puckered seam."
    },
    {
      id: "noisy-stiff",
      label: "Noisy or stiff machine",
      hint: "Grinding, knocking, or a handwheel that fights you."
    },
    {
      id: "beginner-setup",
      label: "Setup or beginner overwhelm",
      hint: "Threading, bobbins, and first seams feel like guesswork."
    },
    {
      id: "needle-fabric",
      label: "Needle, thread, or fabric mismatch",
      hint: "Skipped, puckered, or damaged fabric from the wrong combination."
    },
    {
      id: "timing-feed",
      label: "Timing, feed, or stitch-length trouble",
      hint: "The fabric barely moves, stitches pile up, or the hook misses the needle."
    },
    {
      id: "maintenance",
      label: "Routine maintenance",
      hint: "Lint, oiling, and the small jobs that keep a machine sewing cleanly."
    }
  ],

  books: [
    {
      id: "tension-solved",
      type: "guide",
      placeholder: true,
      title: "Tension, Solved",
      subtitle: "A diagnostic guide to loops, puckers, and balanced stitches",
      price: 12,
      cover: "covers/tension-solved.svg",
      coverAlt: "Placeholder cover for Tension, Solved",
      problems: ["uneven-tension", "birds-nest", "thread-breaks"],
      blurb:
        "Stop guessing at the tension dial. This guide walks through what balanced stitches look like, how to test them, and which side of the machine is actually at fault.",
      problemsSolved: [
        "Loops sitting on the top of the fabric",
        "Loops or a bird’s nest on the underside",
        "Puckered seams that look tight even on a straight stitch",
        "Tension that changes after you rethread or swap thread"
      ],
      toc: [
        "How a balanced stitch is supposed to look",
        "Top tension vs. bobbin tension: which one moved?",
        "The scrap-fabric test that saves a project",
        "When the dial is not the problem",
        "A one-page tension checklist to keep by the machine"
      ],
      pages: 28,
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "birds-nest-fix",
      type: "guide",
      placeholder: true,
      title: "The Bird’s Nest Fix",
      subtitle: "Clear bobbin jams and stop thread from bunching under the fabric",
      price: 12,
      cover: "covers/birds-nest-fix.svg",
      coverAlt: "Placeholder cover for The Bird’s Nest Fix",
      problems: ["birds-nest", "uneven-tension", "beginner-setup"],
      blurb:
        "Bird’s nesting is usually a threading or bobbin problem, not a broken machine. Learn the order of checks that gets you sewing again without a repair-shop visit.",
      problemsSolved: [
        "A wad of thread packed under the needle plate",
        "The machine jamming after the first few stitches",
        "Bobbin thread pulling up in messy loops",
        "Nests that return as soon as you start a new seam"
      ],
      toc: [
        "What a bird’s nest actually is",
        "Safe unjamming without bending the needle or plate",
        "Top threading mistakes that dump thread into the bobbin",
        "Bobbin seating, direction, and tension checks",
        "How to restart the seam so the nest does not come back"
      ],
      pages: 24,
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "skipped-stitches",
      type: "guide",
      placeholder: true,
      title: "Skipped Stitches Diagnostic",
      subtitle: "Find the needle, thread, or timing cause in a few test seams",
      price: 12,
      cover: "covers/skipped-stitches.svg",
      coverAlt: "Placeholder cover for Skipped Stitches Diagnostic",
      problems: ["skipped-stitches", "needle-fabric", "timing-feed"],
      blurb:
        "Skipped stitches waste fabric and patience. Use this short diagnostic path to tell a dull needle from a threading miss, a fabric mismatch, or a timing issue.",
      problemsSolved: [
        "Gaps in a straight or zigzag stitch",
        "Stitches that skip only on knits, vinyl, or thick layers",
        "Skipped stitches that start after a needle change",
        "When a new needle does not fix the skip"
      ],
      toc: [
        "Read the skip: every few stitches, or only on certain fabric?",
        "Needle size, type, and insertion direction",
        "Threading and presser-foot checks",
        "Fabric, stabilizer, and needle-plate choices",
        "When to suspect hook timing instead of the needle"
      ],
      pages: 26,
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "thread-breaks",
      type: "guide",
      placeholder: true,
      title: "Thread That Won’t Break",
      subtitle: "Trace snapping, shredding, and fraying to the real cause",
      price: 12,
      cover: "covers/thread-breaks.svg",
      coverAlt: "Placeholder cover for Thread That Won’t Break",
      problems: ["thread-breaks", "uneven-tension", "needle-fabric"],
      blurb:
        "Thread that snaps every few inches is rarely “bad luck.” Follow the path from spool to needle and find the burr, tension spike, or mismatch that is cutting it.",
      problemsSolved: [
        "Top thread breaking at the needle",
        "Thread shredding or fraying before it snaps",
        "Bobbin thread breaking on the underside",
        "Breaks that start after switching to a new thread brand"
      ],
      toc: [
        "Where the thread is breaking, and what that tells you",
        "Spool caps, thread stands, and feeding direction",
        "Needle eye, groove, and burr checks",
        "Tension that is simply too tight",
        "Matching thread weight to needle and fabric"
      ],
      pages: 22,
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "needle-fabric",
      type: "guide",
      placeholder: true,
      title: "Needles, Thread & Fabric",
      subtitle: "Pair the right needle and thread so the machine can form a stitch",
      price: 14,
      cover: "covers/needle-fabric.svg",
      coverAlt: "Placeholder cover for Needles, Thread and Fabric",
      problems: ["needle-fabric", "skipped-stitches", "thread-breaks"],
      blurb:
        "Many “machine problems” start with the wrong needle or thread. Keep this pairing guide beside the machine and stop fighting fabric the setup was never meant to sew.",
      problemsSolved: [
        "Skipped stitches on knits, denim, or leather",
        "Holes, pulls, or runs left by the wrong needle point",
        "Thread that looks fuzzy or weak in the seam",
        "Guesswork when a pattern lists a needle you do not have"
      ],
      toc: [
        "Needle anatomy: size, point, and groove",
        "Universal, ballpoint, stretch, denim, and leather",
        "Thread weight without the jargon",
        "A pairing chart for common home-sewing fabrics",
        "When to change the needle, even if it still looks fine"
      ],
      pages: 30,
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "timing-feed",
      type: "guide",
      placeholder: true,
      title: "Timing, Feed & Stitch Formation",
      subtitle: "When the fabric will not move, or the hook misses the needle",
      price: 16,
      cover: "covers/timing-feed.svg",
      coverAlt: "Placeholder cover for Timing, Feed and Stitch Formation",
      problems: ["timing-feed", "skipped-stitches", "noisy-stiff"],
      blurb:
        "Feed dogs, stitch length, and hook timing decide whether a stitch can form at all. This guide separates user-adjustable problems from issues that need a technician.",
      problemsSolved: [
        "Fabric that barely feeds, or feeds unevenly",
        "Stitches that pile up in one spot",
        "The needle striking the plate or missing the hook",
        "Knowing when a timing issue is beyond a home adjustment"
      ],
      toc: [
        "How a stitch is formed, in plain language",
        "Feed dogs up, down, and packed with lint",
        "Stitch length, presser-foot pressure, and walking the fabric",
        "Symptoms that point to hook timing",
        "What you can check at home, and what to leave to a shop"
      ],
      pages: 32,
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "machine-tune-up",
      type: "guide",
      placeholder: true,
      title: "The 20-Minute Machine Tune-Up",
      subtitle: "Lint, oil, and the routine care that prevents most breakdowns",
      price: 14,
      cover: "covers/machine-tune-up.svg",
      coverAlt: "Placeholder cover for The 20-Minute Machine Tune-Up",
      problems: ["maintenance", "noisy-stiff", "timing-feed"],
      blurb:
        "A stiff, noisy, or lint-packed machine often needs care, not a new motor. Follow a short routine that fits around real sewing, with notes for common home machines.",
      problemsSolved: [
        "Lint packed around the bobbin and feed dogs",
        "A dry, noisy, or sluggish handwheel",
        "Skipped maintenance after a long project",
        "Uncertainty about oil vs. grease, and where each belongs"
      ],
      toc: [
        "The tools worth keeping in a small tin",
        "Safe cleaning of the bobbin area and feed dogs",
        "Where home machines typically want a drop of oil",
        "A 20-minute routine, and a longer seasonal clean",
        "Signs the machine needs a technician, not another wipe-down"
      ],
      pages: 26,
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "confident-operation",
      type: "guide",
      placeholder: true,
      title: "Confident Machine Operation",
      subtitle: "Threading, bobbins, and first seams without the overwhelm",
      price: 18,
      cover: "covers/confident-operation.svg",
      coverAlt: "Placeholder cover for Confident Machine Operation",
      problems: ["beginner-setup", "birds-nest", "uneven-tension"],
      blurb:
        "If the manual assumes you already sew, start here. Learn the setup sequence that prevents most beginner jams, then build the habits that make the machine feel predictable.",
      problemsSolved: [
        "Threading the top path and seating the bobbin correctly",
        "First seams that jam, nest, or wander",
        "Not knowing which dial or lever to touch",
        "Fear of “breaking” the machine by trying a new stitch"
      ],
      toc: [
        "Know the parts you will actually use",
        "Winding and inserting the bobbin without drama",
        "Threading with the presser foot up, every time",
        "The first test seam, and how to read it",
        "A calm setup ritual before every project"
      ],
      pages: 36,
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    }
  ],

  bundles: [
    {
      id: "starter-fix-kit",
      type: "bundle",
      placeholder: true,
      title: "Starter Fix Kit",
      subtitle: "The three problems that stop most home sewists first",
      price: 29,
      compareAt: 36,
      recommended: false,
      badge: "Save $7",
      cover: "covers/starter-fix-kit.svg",
      coverAlt: "Placeholder cover for the Starter Fix Kit bundle",
      problems: ["uneven-tension", "birds-nest", "skipped-stitches", "thread-breaks"],
      includes: ["tension-solved", "birds-nest-fix", "skipped-stitches"],
      blurb:
        "Tension, bird’s nests, and skipped stitches. Start with the three guides that clear the most common machine stoppages.",
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "troubleshooting-workshop",
      type: "bundle",
      placeholder: true,
      title: "Troubleshooting Workshop",
      subtitle: "Diagnostic guides for tension, jams, skips, thread, and pairing",
      price: 49,
      compareAt: 62,
      recommended: true,
      badge: "Recommended · Save $13",
      cover: "covers/troubleshooting-workshop.svg",
      coverAlt: "Placeholder cover for the Troubleshooting Workshop bundle",
      problems: [
        "uneven-tension",
        "birds-nest",
        "skipped-stitches",
        "thread-breaks",
        "needle-fabric"
      ],
      includes: [
        "tension-solved",
        "birds-nest-fix",
        "skipped-stitches",
        "thread-breaks",
        "needle-fabric"
      ],
      blurb:
        "A bench-side set for diagnosing the stitch itself: tension, nests, skips, breaking thread, and the needle-and-fabric pairing behind many of those faults.",
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    },
    {
      id: "complete-library",
      type: "bundle",
      placeholder: true,
      title: "Complete Sewing Haven Library",
      subtitle: "Every troubleshooting guide, from setup through maintenance",
      price: 79,
      compareAt: 110,
      recommended: false,
      badge: "Best value · Save $31",
      cover: "covers/complete-library.svg",
      coverAlt: "Placeholder cover for the Complete Sewing Haven Library",
      problems: [
        "uneven-tension",
        "birds-nest",
        "skipped-stitches",
        "thread-breaks",
        "needle-fabric",
        "timing-feed",
        "maintenance",
        "noisy-stiff",
        "beginner-setup"
      ],
      includes: [
        "tension-solved",
        "birds-nest-fix",
        "skipped-stitches",
        "thread-breaks",
        "needle-fabric",
        "timing-feed",
        "machine-tune-up",
        "confident-operation"
      ],
      blurb:
        "The full shelf: setup, stitch diagnostics, feed and timing, and routine care. One download set for the sewist who wants the whole problem-solving library.",
      checkoutUrl: "",
      pdfUrl: "",
      sampleUrl: "",
      storeLinks: []
    }
  ],

  faqs: [
    {
      q: "How do I get the PDF after I buy?",
      a: "These guides are sold as instant PDF downloads. After checkout you receive a download link. There is no shipping, and nothing to wait for in the mail."
    },
    {
      q: "Can I print the guides or read them on an iPad?",
      a: "Yes. Each PDF is laid out to print on letter paper and to read on a tablet, including iPad and Android. Keep a copy on the device you use at the machine."
    },
    {
      q: "Will these work with my Brother, Singer, Janome, or Bernina?",
      a: "The diagnostics are written for common home sewing machines, including Brother, Singer, Janome, Bernina, and similar mechanical or computerized models. Your dials and threading path may look different; the stitch symptoms are the same."
    },
    {
      q: "What about vintage or all-metal machines?",
      a: "Tension, needles, threading, lint, and stitch formation still apply. Vintage machines may oil and time differently; the maintenance and timing guides say when a home check is enough and when a technician is the safer next step."
    },
    {
      q: "Are these a substitute for a repair shop?",
      a: "They are written to solve the problems sewists can diagnose and fix at home, and to save wasted fabric and unnecessary shop trips. If a guide points to hook timing, a bent part, or a motor fault, it will say so."
    },
    {
      q: "Can I buy one guide, or is a bundle required?",
      a: "Every guide is sold on its own. Bundles simply collect related PDFs at a lower combined price. Start with the problem finder if you only need the guide that matches today’s symptom."
    },
    {
      q: "Do I need an account or an app?",
      a: "No. The Sewing Haven sells PDF files. You do not need an account on this site, and you do not need a special reader beyond a normal PDF app."
    }
  ]
};
