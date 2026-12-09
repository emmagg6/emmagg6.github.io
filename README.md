# emmagg6.github.io

Personal site, built by GitHub Pages with Jekyll. No build step on your machine.

## Add a blog post

Put a PDF in `blog/` and name it with the date first:

```
blog/2026-12-01-on-sequence-models.pdf
```

Commit and push. The post shows up on `/blog/`, newest first, titled from the
file name ("On sequence models", 1 Dec 2026).

To set a proper title, add a one-line summary, or give a date to a file whose name
has none, add an entry to `_data/blog.yml`:

```yaml
"2026-12-10-on-definitions-of-intelligence.pdf":
  title: "On Definitions of Intelligence"   # optional, otherwise from the file name
  summary: "One or two sentences shown under the title."
  date: 2026-12-10                          # only needed if the file name has no date
```

Avoid spaces in file names; use hyphens.

## Edit selected publications

The home page lists the papers in `_data/publications.yml`, in file order:

```yaml
- title: "Paper title"
  authors: [Emma Graham, Co Author]   # your name is bolded automatically
  url: https://doi.org/...
  venue: "Conference or journal"
  badge: Spotlight poster              # optional
```

## Add photos

Drop image files into `assets/img/` (jpg, jpeg, png or webp):

| File name        | Where it appears                                            |
| ---------------- | ----------------------------------------------------------- |
| `portrait.jpg`   | Next to your name. Shows "EG" initials until it exists. Cropped to 4:5. |
| `photo.jpg`      | Optional, under the About text. Caption via `photo_caption` in `_config.yml`. |

## Edit text and links

- Name, position, email, Scholar and LinkedIn: `_config.yml` (`author:`).
- Bio and the I–IV path boxes: `index.html`. To link a phrase in the bio, wrap it:
  `<a href="https://example.org/">Saxe Lab</a>`.
- Colours and fonts: `assets/css/style.css` (variables at the top).

## Publish

1. Push to `main`.
2. On GitHub: Settings → Pages → Build and deployment → Source: *Deploy from a branch*,
   Branch: `main`, folder `/ (root)`.
3. The site goes live at https://emmagg6.github.io within a minute or two.

## Preview locally (optional)

```
bundle install
bundle exec jekyll serve
```

Then open http://localhost:4000.

## Notes

- Fonts are Latin Modern (GUST Font License), self-hosted in `assets/fonts/`.
