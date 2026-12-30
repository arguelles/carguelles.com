# carguelles.com

Personal and research-group website of Carlos A. Argüelles Delgado (Harvard Physics).
Hugo + a custom theme, deployed to GitHub Pages by GitHub Actions.

## Preview

```bash
pixi run serve        # http://localhost:1313/
```

## Test

```bash
pixi run test         # builds the site into a temp dir and checks the HTML
```

## Deploy

Push to `main`. The `deploy.yml` workflow builds and publishes the site. Follow it with
`gh run list --limit 1` then `gh run watch <id> --exit-status`.

## Semester update checklist

1. Replace `static/cv/ArguellesDelgado-CV.pdf` and bump `cv_updated` in `content/cv.md`.
2. Add news items in `content/news/` (one Markdown file each; `date`, `title`, optional `link`, `blurb`).
3. Update `data/people.yaml`: new members, departed members moved to `alumni` with `next`.
   Photos go in `assets/img/people/` (web-sized JPEG, 800 px wide is enough).
4. Add talks to `data/talks.yaml`, outreach to `data/outreach.yaml`, awards to `data/awards.yaml`,
   press coverage to `data/press.yaml` (with URLs).
5. Refresh generated data: `pixi run fetch-inspire` and `pixi run fetch-stars`
   (the monthly `inspire.yml` workflow also does this).
6. Check `data/selected_publications.yaml` for new papers that belong in the selected lists; for new papers on the research pages,
   run `pixi run python scripts/fetch_arxiv_figures.py --out <Dropbox>/assets-src/arxiv --ids <id>`, pick a figure from the contact sheet,
   export it to `assets/img/papers/<id>.jpg` and add it to `data/paper_figures.yaml`.
7. `pixi run test`, then `scripts/screenshots.sh` and look at `screenshots/`.
8. `python scripts/check_release.py public --allow-drafts` to list remaining placeholders.
9. Commit and push.

## Layout

See `CLAUDE.md` for the folder map and conventions.

## Selected publications by topic

The five categories at the top of `/publications/` come from the CV's "Selected Publications in ..." sections. After a CV update run `pixi run cv-selected <CV.pdf>`; it rewrites `data/cv_selected.yaml` and refuses if a paper is neither on INSPIRE nor described in `data/cv_selected_extra.yaml`. The "Most significant" block above them stays in `data/selected_publications.yaml`.
