# Blog

Daily publishing for [minimalstylepublishing.com](https://minimalstylepublishing.com/blog/). The rest of the site is hand-maintained HTML. Blog posts are Markdown files. One build writes the article HTML and refreshes the blog index, RSS feed, sitemap, `llms.txt`, and the Blog and Advertise links in the site footer.

## Two-step workflow

1. Add one Markdown file in `blog/posts/`. Name it `YYYY-MM-DD-slug.md`. Copy the front matter from a launch post. Required fields: `title`, `description`, `date`, `tldr`. Optional: `slug`, `updated`, `games` (app slugs such as `phi-bloom` or `nappy-cat`), `image`, `image_alt`, `faq` (list of `q` / `a`), `cat_picks` (`yes` adds one “For cat lovers” card after the FAQ, linking to `/cozy-cat-picks/`).
2. From the repo root, run:

```bash
python3 tools/build.py
```

That command writes `blog/<slug>/index.html`, rebuilds `blog/index.html`, `blog/rss.xml`, `sitemap.xml`, `llms.txt` and `robots.txt`, and adds the Blog, Advertise, and Cozy cat picks links to the existing footers. Sponsor cards live in `assets/sponsors.js`. A GA4 measurement ID in `site.config.json` (or `GA_MEASUREMENT_ID` / `NEXT_PUBLIC_GA_MEASUREMENT_ID`) is written into pages by this same command; leave it empty and no analytics tag is rendered. The optional Adsly badge slot is `adslyBadgeHtml` in `tools/blog.py`; leave it empty and the footer shows no badge.

Commit the new post and the generated files, then push. GitHub Pages serves the repo as static HTML.

## Markdown the build understands

- `##` and `###` headings (do not put an `#` H1 in the body; the title is the H1)
- Paragraphs, `**bold**`, `*italic*`, `` `code` ``
- Links: `[label](/path/)` or `[label](https://example.com)`
- `-` bullet lists and `1.` numbered lists
- Pipe tables with a header row
- `>` block quotes

The build inserts the TL;DR under the H1, renders the FAQ from front matter, and adds `BlogPosting`, `BreadcrumbList` and `FAQPage` JSON-LD.

## Facts

Ground every claim in the game and app pages already in this repository. Do not invent features, reviews or download numbers. If a title is coming soon, say so.

## Launch posts

- [How to play Nappy Cat](posts/2026-12-18-how-to-play-nappy-cat.md)
- [Phi Bloom: tap on the golden angle](posts/2026-12-19-phi-bloom-golden-angle.md)
- [Cozy and minimalist iPhone games](posts/2026-12-20-cozy-minimalist-iphone-games.md)
- [How to play Clappy Cat](posts/2026-12-21-how-to-play-clappy-cat.md)
- [How to play Winnow: Word Duel](posts/2026-12-22-how-to-play-winnow-word-duel.md)
- [How to play The Deep: Text Dungeon](posts/2026-12-24-how-to-play-the-deep-text-dungeon.md)
