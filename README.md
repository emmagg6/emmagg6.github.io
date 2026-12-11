# emmagg6.github.io

Personal site, built with Jekyll and deployed by a GitHub Action on every push to
`main`. No build step on your machine.

## Write a blog post in LaTeX

Each post is a folder in `_blog/`, named with the date and a short name:

```
_blog/2026-12-10-on-definitions-of-intelligence/
    post.tex     the post: an ordinary LaTeX article
    refs.bib     optional; cite with \cite{key} and \bibliography{refs}
    fig.png      optional figures
    post.pdf     optional; linked as "PDF" on the post page
```

Commit and push. The Action converts `post.tex` with pandoc into a page at
`/blog/on-definitions-of-intelligence/`, in the site's own fonts and layout, and lists it
on `/blog/`, newest first.

- **Title** comes from `\title{}`. **Date** comes from the folder name.
- **Summary** in the blog list comes from `\begin{abstract}…\end{abstract}`,
  which is also shown on the post page.
- **Math**: inline `$…$`, `equation`, `align` and other amsmath environments;
  `\label`/`\eqref` give numbered, linked equations. Your `\newcommand` macros work.
- **Citations**: `\cite{}` with a `.bib` file gives numbered [1] references (IEEE
  style). To use another style, put any `.csl` file from
  https://www.zotero.org/styles in the post folder.
- **Figures**: `\includegraphics{fig}` with a PNG, JPG or SVG next to the `.tex`
  (browsers can't show PDF figures; keep a PNG copy of any PDF figure). Captions are
  numbered and `\ref{fig:…}` works.
- Sections, footnotes, lists, quotes, tables and links all carry over. TikZ and
  custom packages that draw things don't; export those as images.

The same `post.tex` still compiles normally with pdflatex or Overleaf, which is how
you make `post.pdf`.

If a post fails to convert, the site keeps its previous version and the Action shows
the error under the repository's **Actions** tab.

## Add a PDF-only post

You can still put a PDF straight into `blog/`, named with the date first:

```
blog/2026-12-01-on-sequence-models.pdf
```

It's listed with a "pdf" tag and opens as the PDF. To set its title, add a summary,
or give a date to a file whose name has none, add an entry to `_data/blog.yml`:

```yaml
"2026-12-01-on-sequence-models.pdf":
  title: "On Sequence Models"   # optional, otherwise from the file name
  summary: "One or two sentences shown under the title."
  date: 2026-12-01              # only needed if the file name has no date
```

Avoid spaces in file names; use hyphens.

## Edit Research Spotlights

The home page lists the papers in `_data/publications.yml`, in file order:

```yaml
- title: "Paper title"
  authors: [Emma Graham, Co Author]   # your name is bolded automatically
  url: https://doi.org/...
  venue: "Conference or journal"
  badge: Spotlight poster              # optional
```

## Photos

The profile picture is `assets/profile.jpeg` (or `assets/img/portrait.jpg`). It is
shown as a square cropped from the top, fading out to the right into your name.
Behind the name, `assets/mountains.svg` continues the ridgelines traced from this
photo, so if you swap the photo the lines won't line up with the new one.

Other images go in `assets/img/` (jpg, jpeg, png or webp):

| File name        | Where it appears                                            |
| ---------------- | ----------------------------------------------------------- |
| `photo.jpg`      | Optional, under the About text. Caption via `photo_caption` in `_config.yml`. |

## Edit text and links

- Name, position, email, Scholar and LinkedIn: `_config.yml` (`author:`).
- Bio and the I–IV path boxes: `index.html`. To link a phrase in the bio, wrap it:
  `<a href="https://example.org/">Saxe Lab</a>`.
- Colours and fonts: `assets/css/style.css` (variables at the top).

## Analytics

Visits and link clicks are counted with GoatCounter (no cookies); see them at
https://emmagg6.goatcounter.com. Page views show under each page's path. Clicks on
links that leave the site, the email icon and PDFs show as events named after the
destination, e.g. `scholar.google.com/...`, `doi.org/...` or `email`. New links are
counted automatically. To turn counting off, delete `goatcounter:` in `_config.yml`.

## Publish

1. One-time setup: on GitHub, Settings → Pages → Build and deployment →
   Source: **GitHub Actions**. (The workflow is `.github/workflows/pages.yml`.)
2. Push to `main`. The site goes live at https://emmagg6.github.io within a
   couple of minutes; progress shows under the repository's **Actions** tab.

## Preview locally (optional)

Needs pandoc (`brew install pandoc`) and Ruby with Bundler:

```
python3 scripts/build_posts.py
bundle install
bundle exec jekyll serve
```

Then open http://localhost:4000. The generated post pages in `blog/<name>/` are
ignored by git; the Action rebuilds them on every push.

## Notes

- Fonts are Latin Modern (GUST Font License), self-hosted in `assets/fonts/`.
