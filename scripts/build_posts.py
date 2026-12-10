#!/usr/bin/env python3
"""Turn LaTeX blog posts into pages of the site.

Each post lives in its own folder:

    _blog/YYYY-MM-DD-short-name/
        post.tex     the post (the .tex file containing \\documentclass)
        refs.bib     optional; used through \\bibliography{refs}
        fig.png      optional figures (PNG, JPG or SVG: browsers can't show PDF figures)
        post.pdf     optional compiled PDF, linked from the post page

Each folder becomes blog/short-name/index.html (plus its figures and PDF).
The GitHub Action runs this before Jekyll. Needs pandoc 3 or newer.
"""

import html
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_blog"
OUT = ROOT / "blog"
TEMPLATE = ROOT / "scripts" / "pandoc-template.txt"
DEFAULT_CSL = ROOT / "scripts" / "ieee.csl"

FOLDER = re.compile(r"(\d{4}-\d{2}-\d{2})-([A-Za-z0-9][A-Za-z0-9_-]*)")
WEB_IMAGES = (".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif")
COPY = set(WEB_IMAGES) | {".pdf"}


def main_tex(folder):
    texs = sorted(folder.glob("*.tex"))
    for t in texs:
        if "\\documentclass" in t.read_text(encoding="utf-8", errors="ignore"):
            return t
    return texs[0] if len(texs) == 1 else None


def main_pdf(folder, tex):
    same = folder / (tex.stem + ".pdf")
    if same.exists():
        return same.name
    pdfs = sorted(folder.glob("*.pdf"))
    return pdfs[0].name if len(pdfs) == 1 else None


def plain(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment or "")).strip()


def web_image(folder, src):
    """Point <img> at a browser-friendly file: fig -> fig.png, fig.pdf -> fig.svg/png."""
    p = pathlib.PurePosixPath(src)
    if p.suffix.lower() in WEB_IMAGES or "://" in src:
        return src
    stem = p.with_suffix("") if p.suffix else p
    for ext in WEB_IMAGES:
        if (folder / f"{stem}{ext}").exists():
            return f"{stem}{ext}"
    print(f"  warning: no PNG/JPG/SVG found for figure '{src}'", file=sys.stderr)
    return src


def tidy(body, folder):
    # Figures: number them like LaTeX and resolve \ref{fig:...}.
    fig_no = {}

    def number(m):
        n = str(len(fig_no) + 1)
        ident = re.search(r'\bid="([^"]+)"', m.group(1))
        fig_no[ident.group(1) if ident else f"__fig{n}"] = n
        return m.group(0).replace(
            "<figcaption>", f'<figcaption><span class="fig-label">Figure {n}.</span> ', 1
        )

    body = re.sub(r"<figure\b([^>]*)>.*?</figure>", number, body, flags=re.S)

    def ref(m):
        kind, label, text = m.group(2), m.group(3), m.group(4)
        if label in fig_no:
            return f'<a href="#{label}">{fig_no[label]}</a>'
        if text == f"[{label}]":  # unresolved by pandoc: most likely an equation
            cmd = "eqref" if kind == "eqref" else "ref"
            return f'<span class="math inline">\\(\\{cmd}{{{label}}}\\)</span>'
        return m.group(0)

    body = re.sub(
        r'<a href="#([^"]+)" data-reference-type="(\w+)"\s+data-reference="([^"]+)">(.*?)</a>',
        ref,
        body,
        flags=re.S,
    )
    body = re.sub(
        r'(<img src=")([^"]+)(")',
        lambda m: m.group(1) + web_image(folder, m.group(2)) + m.group(3),
        body,
    )
    return body


def convert(folder):
    m = FOLDER.fullmatch(folder.name)
    if not m:
        print(f"skip {folder.name}: folder name must look like 2026-12-10-short-name", file=sys.stderr)
        return None
    date, slug = m.groups()
    tex = main_tex(folder)
    if tex is None:
        print(f"skip {folder.name}: no .tex file with \\documentclass", file=sys.stderr)
        return None

    csl = next(iter(sorted(folder.glob("*.csl"))), DEFAULT_CSL)
    cmd = [
        "pandoc", tex.name,
        "--from=latex", "--to=html5", "--wrap=none",
        "--math-method=mathjax",
        "--citeproc", f"--csl={csl}",
        "--number-sections", "--shift-heading-level-by=1",
        "--metadata=link-citations=true",
        "--metadata=reference-section-title=References",
        f"--template={TEMPLATE}",
    ]
    run = subprocess.run(cmd, cwd=folder, capture_output=True, text=True)
    for line in run.stderr.splitlines():
        print(f"  {folder.name}: {line}", file=sys.stderr)
    if run.returncode != 0:
        sys.exit(f"pandoc failed on {folder.name}/{tex.name}")

    meta_json, body = run.stdout.split("<<<BODY>>>", 1)
    meta = json.loads(meta_json)
    body = tidy(body.strip(), folder)

    title = meta.get("title") or slug.replace("-", " ").capitalize()
    summary = meta.get("abstract")
    pdf = main_pdf(folder, tex)
    math = 'class="math' in body or 'class="math' in (summary or "")

    front = {"layout": "post", "nav": "blog", "title": title, "title_plain": plain(title), "date": date}
    if summary:
        front["summary"] = summary
    if pdf:
        front["pdf"] = pdf
    if math:
        front["math"] = True

    out = OUT / slug
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for f in folder.rglob("*"):
        if f.is_file() and f.suffix.lower() in COPY:
            dest = out / f.relative_to(folder)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)

    lines = ["---"]
    for key, value in front.items():
        lines.append(f"{key}: {value if key == 'date' else json.dumps(value, ensure_ascii=False)}")
    lines += ["---", "{% raw %}", body.replace("{% endraw %}", "{ % endraw % }"), "{% endraw %}", ""]
    (out / "index.html").write_text("\n".join(lines), encoding="utf-8")
    return slug


def main():
    if shutil.which("pandoc") is None:
        sys.exit("pandoc is not installed (https://pandoc.org/installing.html)")
    if not SRC.is_dir():
        print("no _blog/ folder; nothing to build")
        return
    slugs = [s for s in (convert(d) for d in sorted(SRC.iterdir()) if d.is_dir()) if s]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        sys.exit(f"two posts share the same short name: {', '.join(sorted(dupes))}")
    print(f"built {len(slugs)} post(s): {', '.join(slugs) or '-'}")


if __name__ == "__main__":
    main()
