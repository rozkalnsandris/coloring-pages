# Ausmal-Kalender #196 — current source contract

The current calendar is a mobile-first visual seasonal browser rather than a one-result-per-theme text list.

- All 12 months remain directly selectable.
- The current month is selected using `Europe/Berlin`.
- A “Jetzt” block above the month browser shows the current season and the next three dated observances (fixed dates plus Easter-derived dates, Mother's Day, Erntedank and the Advent Sundays) with a relative label; each entry jumps to its month.
- The month tab bar is sticky and carries a “Heute” button that re-selects the current month; the current month keeps a dot marker plus `aria-current="date"`.
- Month galleries render lazily: only the selected month is rendered, other months render on first selection. All month panels stay in the DOM.
- Each theme renders at most six matching published catalogue entries as a horizontally scrollable preview shelf; the complete set stays one click away via the theme link. Preview selection is deduplicated (an activity id or a title never appears twice in one shelf — the catalogue contains distinct pages that share a title, and identical titles side by side read as a duplication error) and the shelf is backfilled with the next unique entries. In January and February the Winter shelf puts non-Christmas designs first; Christmas/Advent/Nikolaus entries only fill remaining slots, so the shelf does not look like a leftover Christmas shelf. December is unchanged.
- A theme that repeats across months (Winter, Frühling, Sommer, Herbst, Meerestiere) renders its shelf only in its first month; later months show a short note saying the designs already appear in the first month of the season, with a link to the full theme.
- Scrollable shelves and (below desktop width) the month tab bar fade out at the right edge as a scroll hint. Month tab buttons are at least 44px tall (46px).
- A theme without published entries shows a clearly boxed notice instead of a silent blank shelf.
- Every published preview keeps the normal `detail.html?id=...` → A4 print flow.
- A theme with results exposes a shareable `index.html?topic=<id>#neu` link to the full catalogue filter.
- Seasonal matching prefers explicit reviewed `topics` metadata. Ambiguous observances such as Nikolaus, Advent, Sankt Martin, Muttertag, Ostern, Fasching and Silvester require explicit topic metadata instead of broad title-only guesses.
- Broader non-ambiguous themes may retain legacy-term fallback for older catalogue entries without `topics`.
- Missing results stay empty and do not expose a misleading “Alle ansehen” link.
- Unavailable catalogues fail visibly without demo cards.

The Gregorian Easter computus keeps Easter and Carnival/Fasching in their year-dependent months. The page does not publish state-specific school-holiday dates or imply nationwide German school-calendar accuracy.

The UI uses semantic HTML, plain CSS and vanilla JavaScript only. Responsive card shelves use native CSS Grid plus horizontal overflow/scroll snapping; no carousel framework, new API, database, account, tracking or external artwork is introduced.

GitHub remains canonical for this source. Merge and any resulting LIVE application release still require the normal owner gate and exact-head CI/review checks.
