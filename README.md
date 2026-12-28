# ILCA Leagues pages

Public competition pages of the Israel Climbing Federation (התאחדות הטיפוס בישראל), season 2026/27.
Design by Noam ("דף תוצאות התאחדות הטיפוס"); built as plain HTML for GitHub Pages and embedded in ilca.org.il with an iframe (`embed.html`).

Pages
- `index.html` – landing page, all leagues (תחרויות לאומיות)
- `open.html` – הליגה הפתוחה (its results and the student league are on ligaartzit.github.io/open-league)
- `national.html`, `national-results.html`, `national-season.html` – הליגה הארצית, its results and the full season list
- `elite.html` – ליגת העל
- `championships.html` – אליפויות ישראל

Data (routine updates change only these)
- `data/calendar.json` – all competitions of all leagues (league, kind, dates, registration…)
- `data/results.json` – results PDF links and Drive folders per league
- `data/updates.json` – lines for the updates bar on the landing page
- `data/national-photos.json` – the slideshow at the bottom of the landing page
- הליגה הארצית leaders (מובילי הליגה) are read live from the published cumulative-points Google Sheet behind ligaartzit.github.io/ligaartzit; nothing to update here

Where pages link to: `ILCA_PAGES` at the top of `assets/site.js` (ilca.org.il address of each page).
`tools/build_pages.py` regenerates the league pages.
