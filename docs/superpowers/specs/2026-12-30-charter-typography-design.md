# Charter typography — design

Date: 2026-12-30. Status: awaiting Carlos's approval.

## Why
Carlos finds that the site's type "shouts AI". The tells are Inter in the body
text and the small, letter-spaced uppercase labels set in IBM Plex Mono
(kickers, dates, badges, captions). A serif headline alone does not cure it,
since AI brands now use serifs too. A site set in one classic reading face,
the way a book or journal is, reads as made by a person.

## Approaches considered
- **Charter throughout** (Matthew Carter, Bitstream, 1987; free license).
  Chosen by Carlos. Sturdy, scholarly, readable at small sizes, no AI or
  startup associations.
- Literata throughout (TypeTogether). Warmer and more contemporary.
- Spectral throughout (Production Type). Elegant but thin at small sizes.
- Equity + Concourse (Butterick, paid). Most distinctive; not previewable.

## Goals
- One typeface, Charter, for every piece of text: headings, body, labels.
- No uppercase letter-spaced labels anywhere.
- Same layout, sizes, colors, and palette as now.

## Non-goals
- No layout, color, or content changes.
- No change to the Spanish pages beyond the font.

## Anti-goals
- Fonts loaded from a third-party server (privacy, and the existing test
  forbids it).
- Faux small caps (Charter has none; browser-synthesized ones look poor).

## Decisions
- Font files: Butterick's distribution of Bitstream Charter
  (practicaltypography.com/charter.html, "Charter 210112.zip", 237 KB), used
  under the original Bitstream license, which the page reproduces. Self-host
  the four WOFF2 styles (regular, italic, bold, bold italic) in
  static/fonts/, with the license text in static/fonts/LICENSES/.
- Fallback stack: "Charter", "Bitstream Charter", "Iowan Old Style",
  Georgia, serif. Macs that already have Charter render the same face.
- Remove Inter, Source Serif 4, and IBM Plex Mono files and @font-face rules.
- Headings: Charter bold at the current sizes; drop the negative tracking.
- Kickers: crimson italic Charter, normal case, no tracking (preview A).
- Former mono labels (dates, "when" columns, badges, credits, counts, year
  headings, topic numbers, nav language link, CV button) and the uppercase
  sans labels (logo-wall subtitle, alumni group heads, "past" toggles): Charter
  at their current size and color, normal case, no extra tracking. Dates and
  "when" columns in italic; year headings in bold.
- Preload the regular WOFF2 to avoid a flash of fallback text.

## Tests
- Built CSS names Charter, and none of Inter, Source Serif, IBM Plex.
- Every font file the CSS references exists in the built site.
- No rule in the built CSS uses text-transform: uppercase.
- The existing "fonts are local" test is updated to expect Charter.

## Left to the builder
Exact italic/regular choice for each minor label, line-height tweaks if
Charter's larger x-height needs them, and the preload tag placement.
