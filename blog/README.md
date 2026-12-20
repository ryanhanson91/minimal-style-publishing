# Blog

Daily publishing for [minimalstylepublishing.com](https://minimalstylepublishing.com/blog/). Posts are Markdown files. One build writes the article HTML and refreshes the blog index, RSS feed, sitemap and `llms.txt`.

## Two-step workflow

1. Add one Markdown file in `blog/posts/`. Name it `YYYY-MM-DD-slug.md`. Copy the front matter from a launch post. Required fields: `title`, `description`, `date`, `tldr`. Optional: `slug`, `updated`, `games` (app slugs from `tools/build.py`), `image`, `image_alt`, `faq` (list of `q` / `a`).
2. From the repo root, run:

```bash
python3 tools/build.py
```

That command writes `blog/<slug>/index.html`, rebuilds `blog/index.html`, `blog/rss.xml`, `sitemap.xml`, `llms.txt` and `robots.txt`, and updates the rest of the static site (including the Blog link in the header and footer).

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

Ground every claim in the game pages and files already in this repository. Do not invent features, reviews or download numbers. If a game is coming soon, say so.

## Launch posts

- [How to play Clappy Cat](posts/2026-12-18-how-to-play-clappy-cat.md)
- [Phi Bloom: tap on the golden angle](posts/2026-12-19-phi-bloom-golden-angle.md)
- [Cozy and minimalist iPhone games](posts/2026-12-20-cozy-minimalist-iphone-games.md)
