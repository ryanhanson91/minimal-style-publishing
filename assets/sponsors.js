/* Cross-promo and sponsor cards for the home page and the blog.
   Edit this list and save. The next page load picks it up. No template edit.

   kind:
     "house"     our own games. They rotate when no paid card is active.
     "sponsor"   a paid featured indie placement.
     "adswap"    a free banner exchange.
     "affiliate" a cat or pet brand, including a Cozy Cat Picks slot.
     "open"      the "your spot here" card. Set active to false to hide it.

   A card with active:true and kind sponsor, adswap, or affiliate replaces the
   rotating house game. Set the open card's active to false for a week that
   should not also say the spot is open.

   House cards link to the game page on this site, not to an App Store button.
*/
window.MSP_SPONSORS = [
  {
    id: "clappy-cat",
    kind: "house",
    kicker: "From the studio",
    title: "Clappy Cat",
    text: "Tap to jump. Clap the bug.",
    href: "/apps/clappy-cat/",
    image: "/assets/icons/clappy-cat.webp",
    cta: "See the game"
  },
  {
    id: "nappy-cat",
    kind: "house",
    kicker: "From the studio",
    title: "Nappy Cat",
    text: "One sleepy cat in every row, column and cushion.",
    href: "/apps/nappy-cat/",
    image: "/assets/icons/nappy-cat.webp",
    cta: "See the game"
  },
  {
    id: "phi-bloom",
    kind: "house",
    kicker: "From the studio",
    title: "Phi Bloom",
    text: "Tap on the golden angle and grow a spiral.",
    href: "/apps/phi-bloom/",
    image: "/assets/icons/phi-bloom.webp",
    cta: "See the game"
  },
  {
    id: "block-party-smash",
    kind: "house",
    kicker: "From the studio",
    title: "Block Party Smash",
    text: "Place jewel-like blocks. Clear rows and columns.",
    href: "/apps/block-party-smash/",
    image: "/assets/icons/block-party-smash.webp",
    cta: "See the game"
  },
  {
    id: "winnow",
    kind: "house",
    kicker: "From the studio",
    title: "Winnow: Word Duel",
    text: "Shrink the dictionary until they can't name a word.",
    href: "/apps/winnow/",
    image: "/assets/icons/winnow.webp",
    cta: "See the game"
  },
  {
    id: "chaosdecide",
    kind: "house",
    kicker: "From the studio",
    title: "ChaosDecide",
    text: "Can't decide? Let chaos decide.",
    href: "/apps/chaosdecide/",
    image: "/assets/icons/chaosdecide.webp",
    cta: "See the game"
  },
  {
    id: "lamplight-mine",
    kind: "house",
    kicker: "From the studio",
    title: "Lamplight Mine",
    text: "Sound the rock, free each gem, decide how deep to go.",
    href: "/apps/lamplight-mine/",
    image: "/assets/icons/lamplight-mine.webp",
    cta: "See the game"
  },
  {
    id: "paid-spot",
    kind: "sponsor",
    active: false,
    kicker: "Featured indie",
    title: "Their game or brand",
    text: "One sentence. Stays hidden until active is true and href is filled in.",
    href: "",
    image: "",
    cta: "Visit"
  },
  {
    id: "open",
    kind: "open",
    kicker: "This spot is open",
    title: "Your indie game or cat brand here — from $15/week",
    text: "A featured week, a free AdSwap, or a Cozy Cat Picks slot.",
    href: "/advertise/",
    image: "",
    cta: "See the spots"
  }
];
