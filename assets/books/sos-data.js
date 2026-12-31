/* Sewing Machine SOS picker and title search. Book-only list, matching the
   sales funnel until SewPilot is in the App Store. */
window.SOS_PICS = {
  footup:    { src: "/assets/books/sos/step/footup.webp", alt: "Presser foot up", w: 720, h: 540 },
  discsopen: { src: "/assets/books/sos/step/discsopen.webp", alt: "Foot up: the discs open", w: 720, h: 540 },
  discsshut: { src: "/assets/books/sos/step/discsshut.webp", alt: "Foot down: the discs shut", w: 720, h: 540 },
  path:      { src: "/assets/books/sos/step/path.webp", alt: "Spool, dial, take-up lever", w: 720, h: 540 },
  dial:      { src: "/assets/books/sos/step/dial.webp", alt: "The top tension dial", w: 720, h: 540 },
  clean:     { src: "/assets/books/sos/step/clean.webp", alt: "The hook, with the needle plate off", w: 720, h: 540 },
  needle:    { src: "/assets/books/sos/step/needle.webp", alt: "The needle, all the way up in its clamp", w: 720, h: 540 },
  needledn:  { src: "/assets/books/sos/step/needledn.webp", alt: "Needle down, then turn", w: 720, h: 540 },
  feed:      { src: "/assets/books/sos/step/feed.webp", alt: "The feed dogs, up", w: 720, h: 540 }
};

window.SOS_FINDER = [
  { key: "loops", n: 48, label: "Loops underneath", h1: ["The loops are underneath.", "The trouble\u2019s on top."],
    photos: [
      { src: "/assets/books/sos/out/good-top.webp", cap: "Top", w: 720, h: 480 },
      { src: "/assets/books/sos/out/loops-under.webp", cap: "Underside", w: 720, h: 480 }
    ],
    tile: { src: "/assets/books/sos/out/loops-under.webp", w: 720, h: 480 },
    hero: "fold", name: "Big loops underneath",
    shows: "Underneath", starts: "Up top, at the tension discs",
    cause: "The thread isn\u2019t in the tension discs", first: "Rethread the top with the foot up.",
    how: "The discs only open when the foot\u2019s up. Then lower the foot and tug the thread. You should feel it grip.",
    pics: ["footup", "discsopen"], more: ["Top tension set too low", "Lint holding the discs open"] },

  { key: "nest", n: 40, label: "A tangle underneath", h1: ["The tangle\u2019s underneath.", "The trouble\u2019s on top."],
    photos: [
      { src: "/assets/books/sos/out/good-top.webp", cap: "Top", w: 720, h: 480 },
      { src: "/assets/books/sos/out/nest-under.webp", cap: "Underside", w: 720, h: 480 }
    ],
    tile: { src: "/assets/books/sos/out/nest-under.webp", w: 720, h: 480 },
    name: "Thread nest jams the machine",
    shows: "Packed around the bobbin", starts: "Up top, where you threaded it",
    cause: "Slack top thread caught in the hook", first: "Take off the needle plate and the bobbin, and clear out all the thread.",
    how: "Unplug it first. Cut the tangle, don\u2019t yank it. Rock the handwheel a little each way to free the last of it.",
    pics: ["clean"], more: ["Threaded with the foot down", "Bobbin in wrong, or the tails left loose"] },

  { key: "bobbin", n: 3, label: "Bobbin thread on top", h1: ["Bobbin thread on top?", "It\u2019s usually not the bobbin."],
    photos: [
      { src: "/assets/books/sos/out/bobbin-top.webp", cap: "Top", w: 720, h: 480 },
      { src: "/assets/books/sos/out/good-under.webp", cap: "Underside", w: 720, h: 480 }
    ],
    tile: { src: "/assets/books/sos/out/bobbin-top.webp", w: 720, h: 480 },
    name: "Bobbin thread shows on top",
    shows: "On top of the fabric", starts: "At the top tension, set too tight",
    cause: "Top tension too tight", first: "Lower the top tension one number and sew two inches.",
    how: "Look at both sides. Go down one more if you need to.",
    pics: ["dial"], more: ["Bobbin thread not under its spring", "Something dragging on the top thread"] },

  { key: "skips", n: 42, label: "Skips at corners", h1: ["It skips at every corner.", "Look at how you turn."],
    photos: [
      { src: "/assets/books/sos/out/skip-top.webp", cap: "Top", w: 720, h: 480 }
    ],
    tile: { src: "/assets/books/sos/out/skip-top.webp", w: 720, h: 480 },
    name: "Skips on corners and curves",
    shows: "At corners and on curves", starts: "At the turn, with the needle up",
    cause: "Turning with the needle up", first: "Stop with the needle down in the fabric before you turn.",
    how: "Then lift the foot and pivot around the needle.",
    pics: ["needledn"], more: ["Dull or wrong needle", "Taking the curve too fast"] },

  { key: "breaks", n: 45, label: "Top thread breaks", h1: ["The thread snaps at the needle.", "It starts further back."],
    photos: [
      { src: "/assets/books/sos/out/break-top.webp", cap: "Top", w: 720, h: 480 },
      { src: "/assets/books/sos/out/good-under.webp", cap: "Underside", w: 720, h: 480 }
    ],
    tile: { src: "/assets/books/sos/out/break-top.webp", w: 720, h: 480 },
    name: "Top thread keeps breaking",
    shows: "At the needle", starts: "Back along the thread path, or at the tension",
    cause: "Threading or tension", first: "Rethread the top with the foot up, and bring the tension back to normal.",
    how: "Normal is around 4 on most dials, or Auto. Follow every guide and catch the take-up lever.",
    pics: ["path"], more: ["Needle wrong or dull", "A snag in the thread path"] },

  { key: "needle", n: 26, label: "Needles keep breaking", h1: ["Needles keep breaking?", "They\u2019re hitting something."],
    photos: [
      { src: "/assets/books/sos/step/needle.webp", cap: "The needle", w: 720, h: 540 }
    ],
    tile: { src: "/assets/books/sos/step/needle.webp", w: 720, h: 540 },
    name: "Needle keeps breaking",
    shows: "At the needle", starts: "In the clamp, or where the fabric gets pulled",
    cause: "Needle loose, or not all the way up", first: "Push a new needle all the way up into the clamp and tighten it well.",
    how: "Find every piece of the broken one first. A bit left in the hook will break the next needle too.",
    pics: ["needle"], more: ["The fabric\u2019s being pulled", "Wrong size, foot or stitch"] },

  { key: "feed", n: 12, label: "Fabric won\u2019t move", h1: ["The fabric won\u2019t move.", "Look underneath it."],
    photos: [
      { src: "/assets/books/sos/step/foot.webp", cap: "Under the foot", w: 720, h: 540 }
    ],
    tile: { src: "/assets/books/sos/step/foot.webp", w: 720, h: 540 },
    name: "Fabric won\u2019t feed",
    shows: "On top, where the fabric sits still", starts: "Underneath, at the feed dogs",
    cause: "The feed dogs are down", first: "Raise the feed dogs. Look for the drop-feed lever or dial, often on the back or the base.",
    how: "Then turn the handwheel toward you one full turn. They pop back up on the way around.",
    pics: ["feed"], more: ["Lint packed in the teeth", "Foot pressure too light, or stitch length at zero"] },

  { key: "dial", n: 50, label: "Dial does nothing", h1: ["The tension dial does nothing.", "It\u2019s not the dial."],
    photos: [
      { src: "/assets/books/sos/step/dial.webp", cap: "The dial", w: 720, h: 540 },
      { src: "/assets/books/sos/out/loops-under.webp", cap: "Underside", w: 720, h: 480 }
    ],
    tile: { src: "/assets/books/sos/step/dial.webp", w: 720, h: 540 },
    name: "Tension dial does nothing",
    shows: "At the dial", starts: "Behind it. The thread isn\u2019t between the discs",
    cause: "The thread\u2019s outside the discs", first: "Rethread with the presser foot up, so the thread drops between the open discs.",
    how: "Then lower the foot and pull the thread at the needle. It should pull hard.",
    pics: ["discsshut", "discsopen"], more: ["Lint holding the discs open", "Testing the dial with the foot up"] },

  { key: "jam", n: 15, label: "Handwheel\u2019s stuck", h1: ["The handwheel\u2019s locked.", "It\u2019s probably thread."],
    photos: [
      { src: "/assets/books/sos/step/wheel.webp", cap: "The handwheel", w: 720, h: 540 }
    ],
    tile: { src: "/assets/books/sos/step/wheel.webp", w: 720, h: 540 },
    name: "Handwheel won\u2019t turn",
    shows: "At the handwheel", starts: "Down in the hook, where thread is jammed",
    cause: "Thread jammed in the hook", first: "Take off the needle plate and the bobbin, and gently clear out all the thread.",
    how: "Unplug it first. Cut the thread if you have to. Never force the wheel.",
    pics: ["clean"], more: ["A broken needle tip or a pin", "Dry, if your manual says to oil it"] }
];

window.SOS_TITLES = [
  "Bobbin case clicks, rattles, or shifts while sewing",
  "Bobbin thread is loose and loopy on the underside",
  "Bobbin thread is pulling to the top side of the fabric",
  "Bobbin thread keeps breaking during normal sewing",
  "Bobbin will not wind evenly or fills more on one side",
  "Bobbin will not wind at all or stops after a few seconds",
  "Buttonhole is too tight and fabric will not fit through",
  "Buttonhole is too loose, frays, or opens up in use",
  "Buttonhole sews one side longer or shorter than the other",
  "Fabric bunches up and puckers along the seam",
  "Fabric is dragged down into the needle plate opening",
  "Fabric is not feeding at all, needle just goes up and down",
  "Fabric shifts sideways and seam will not stay straight",
  "Fabric stalls on thick seams or speed bumps",
  "Handwheel is hard to turn or feels locked up",
  "Handwheel turns but needle does not move",
  "Machine beeps or shows an error when you try to sew",
  "Machine changes speed by itself without touching the pedal",
  "Machine feels rough, jerky, or gravelly when running",
  "Machine has a burning smell or feels unusually hot",
  "Machine hums but will not start stitching",
  "Machine only sews in reverse and will not go forward",
  "Machine randomly reverses direction or backs up stitches",
  "Machine sews, but stitches do not form in the fabric",
  "Motor runs very slow even with pedal fully pressed",
  "Needle breaks frequently during normal sewing",
  "Needle deflects or bends noticeably while stitching",
  "Needle hits the presser foot or needle plate",
  "Needle makes a popping or ticking sound each stitch",
  "Needle threader will not catch or pull the thread through",
  "Presser foot leaves marks, shines, or distorts the fabric",
  "Presser foot will not lower or will not stay down",
  "Presser foot will not raise fully, fabric will not fit under",
  "Stitches are extremely tiny and stitch length will not change",
  "Stitches are irregular lengths, long-short-long-short",
  "Stitches form in air without fabric, or bird-nest instantly",
  "Tension looks fine on scrap but fails on the real project",
  "Thread bunches under the fabric at the start of the seam",
  "Thread forms loops on the top surface of the fabric",
  "Thread nests in the bobbin area and locks the machine",
  "Thread shreds or frays near the needle eye",
  "Thread skips around corners and tight curves",
  "Thread slips out of the needle at the start of sewing",
  "Thread spools jerk or snag and cause uneven feeding",
  "Top thread breaks repeatedly while sewing",
  "Top thread is lying flat with no visible locking on top",
  "Top thread is too tight and causes tunneling or puckers",
  "Top thread is too loose and shows big loops on the underside",
  "Twin-needle stitches tunnel or pull the fabric between rows",
  "Upper tension dial seems to have no effect on stitches",
  "Walking foot or even-feed foot is noisy or not feeding evenly",
  "Zigzag stitch is narrow, uneven, or not centered on the plate",
  "Zigzag stitch will only sew as a straight stitch",
  "Zipper foot stitching wanders or does not stay close to the teeth",
  "Zipper installation causes jams or broken needles",
  "Free-motion quilting has eyelashes on the back of the quilt",
  "Free-motion quilting stitches are tiny in places and long in others",
  "Decorative stitches are distorted or do not match the panel picture",
  "Embroidery design is misaligned, shifted, or ghosted",
  "Embroidery thread shreds, breaks, or loops on the surface",
  "Light works but the machine does not respond to the pedal",
  "On/off switch or power connection feels loose or intermittent",
  "Machine is much noisier than usual even after basic cleaning"
];

window.SOS_WORDS = {
  nest: [36, 38, 40], nesting: [36, 38, 40], birdnest: [36, 38, 40], tangle: [36, 38, 40], tangled: [36, 38, 40], knot: [36, 38, 40],
  jam: [15, 21, 40, 55], jammed: [15, 21, 40, 55], stuck: [15, 21, 22, 32], seized: [15, 21, 40], locked: [15, 40],
  loud: [1, 19, 29, 51, 63], noise: [1, 19, 29, 51, 63], noisy: [1, 19, 29, 51, 63], grinding: [19, 63], clunk: [1, 28], knocking: [1, 28], squeak: [19, 63],
  pucker: [10, 47], puckering: [10, 47], gather: [10], wrinkle: [10, 47], ripple: [10],
  snap: [4, 26, 45], snaps: [4, 26, 45], snapping: [4, 26, 45], broken: [26, 55], bent: [26, 27],
  loop: [2, 39, 48, 56], loops: [2, 39, 48, 56], loopy: [2, 48], tension: [2, 3, 37, 39, 46, 47, 48, 50],
  smell: [20], smoke: [20], hot: [20], burning: [20], shock: [62], dead: [21, 61], pedal: [18, 25, 61], power: [61, 62],
  slow: [25], fast: [18], speed: [18, 25], crooked: [13], wobbly: [13, 52], jeans: [14], hem: [14], denim: [14], thick: [14, 33],
  quilt: [51, 56, 57], quilting: [51, 56, 57], eyelash: [56], eyelashes: [56], buttonhole: [7, 8, 9], zipper: [54, 55],
  screen: [17], code: [17], error: [17], wind: [5, 6], winding: [5, 6], winder: [5, 6], threader: [30], unthreads: [43], fray: [41, 60], shred: [41, 60],
  feed: [12, 13, 14, 34, 35, 51], feeding: [12, 13, 14, 44, 51], stitch: [], skip: [42], skipped: [24, 42], skipping: [24, 42]
};
