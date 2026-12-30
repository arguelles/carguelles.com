# Charter Typography Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set every piece of text on carguelles.com in self-hosted Charter and remove the uppercase letter-spaced labels.

**Architecture:** One font stack variable replaces `--serif`, `--sans`, and `--mono` in `assets/css/main.css`; four Charter WOFF2 files are served from `static/fonts/`; label rules lose `text-transform: uppercase` and wide tracking.

**Tech Stack:** Hugo extended 0.173.1, plain CSS, pytest + BeautifulSoup via pixi.

**Spec:** docs/superpowers/specs/2026-12-30-charter-typography-design.md

## Global Constraints
- Font source: "Charter 210112.zip" from practicaltypography.com/charter.html, Bitstream Charter license kept in `static/fonts/LICENSES/`.
- Stack: `"Charter", "Bitstream Charter", "Iowan Old Style", Georgia, serif`.
- No third-party font hosts. No faux small caps. No layout, color, or content changes.

## Review Focus
- A font URL in the built CSS that 404s under the site's base path → text falls back silently. (Task 1 test: every referenced font file exists in `public/`.)
- Italic or bold rendered as browser-synthesized faux styles because a face is missing. (Task 1 test: four @font-face rules, two weights × two styles.)
- An uppercase label left in a rule the sweep missed. (Task 2 test: no `text-transform: uppercase` in built CSS.)
- Spanish pages using a different stylesheet. (Covered: one CSS bundle for both languages; Task 1 test reads the bundle linked from `/es/`.)
- Mobile menu and CV button sizing after tracking is removed. (Screenshot check in Task 2.)

---

### Task 1: Self-host Charter and point every family at it

**Files:**
- Create: `static/fonts/Charter-{Regular,Italic,Bold,BoldItalic}.woff2`, `static/fonts/LICENSES/Charter.txt`
- Delete: Inter, Source Serif 4, IBM Plex Mono WOFF2 files and their licenses
- Modify: `assets/css/main.css` (@font-face block, lines 54–56 variables), `layouts/partials/head.html` (preload)
- Test: `tests/test_layout.py`

**Interfaces:**
- Produces: CSS variable `--text` holding the Charter stack; `--serif`, `--sans`, `--mono` removed.

- [ ] Step 1: Replace `test_fonts_are_local` assertion `"Source Serif 4" in css` with `"Charter" in css`; add `test_only_charter_is_loaded` (built CSS contains none of "Inter", "Source Serif", "IBM Plex"; exactly four `@font-face` rules naming Charter covering (400, normal), (400, italic), (700, normal), (700, italic)) and `test_font_files_exist` (every `url(...)` in the built CSS resolves to a file in the built site, for both `/` and `/es/` pages).
- [ ] Step 2: `pixi run pytest -q tests/test_layout.py` — Expected: the three tests FAIL.
- [ ] Step 3: Unzip the WOFF2 files into `static/fonts/` under the names above, copy the license, rewrite @font-face and variables, add `<link rel="preload" as="font" type="font/woff2" crossorigin href=".../Charter-Regular.woff2">`.
- [ ] Step 4: `pixi run test` — Expected: all pass.
- [ ] Step 5: Commit "Fonts: self-host Charter, drop Inter, Source Serif and Plex Mono".

### Task 2: Labels in normal case

**Files:**
- Modify: `assets/css/main.css` (`.kicker` and every rule that had `--mono`, plus `.affiliations .wall-sub`, `.alumni-group h3`, `details.past summary`)
- Test: `tests/test_layout.py`

- [ ] Step 1: Add `test_no_uppercase_labels` (built CSS has no `text-transform: uppercase`) and `test_kicker_is_crimson_italic` (`.kicker` rule has `font-style: italic` and `color: var(--crimson)`).
- [ ] Step 2: Run them — Expected: FAIL.
- [ ] Step 3: `.kicker` → italic, crimson, 15px, no tracking. Other labels: drop uppercase and tracking above .02em; dates and "when" columns italic; year headings bold. Headings: remove `letter-spacing: -.01em`.
- [ ] Step 4: `pixi run test` — Expected: all pass. Screenshots of home, research topic, publications, group at 1280 px and 390 px, before and after.
- [ ] Step 5: Commit "Type: labels in normal case, kicker in crimson italic".
