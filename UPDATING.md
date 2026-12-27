# Updating the ILCA Leagues pages

Instructions for whoever updates this site, a person or Claude. Read all of it before changing anything.

The site is plain HTML on GitHub Pages: https://goony663.github.io/ILCA-Leagues/ (repo `goony663/ILCA-Leagues`, branch `main`).
Each page is embedded in its own ilca.org.il WordPress page with an iframe (`embed.html` holds the snippet).
**Pushing to `main` is publishing.** GitHub Pages redeploys in about a minute, and the WordPress pages show the change right away (visitors may need Ctrl+Shift+R).
Nothing has to be changed in WordPress for a routine update.

## Who updates what

Two people update this site, each through their own Claude: the federation's competitions manager and Noam.
They keep their updates separate, so always:
1. `git pull` (or clone fresh) before starting. The other person may have pushed since your last update.
2. Change only what the request asks for.
3. Make one commit per update and describe it clearly in the commit message, e.g. "Calendar: add National League boulder 5.12".
4. If `git push` is rejected, run `git pull --rebase` and push again. Never force-push.

## Map of the repo

| Page | File | Built from |
|---|---|---|
| תחרויות לאומיות (landing) | `index.html` | hand-written; reads `data/calendar.json`, `data/updates.json` |
| ליגת העל | `elite.html` | **generated** by `tools/elite/build_elite.py` (never edit elite.html by hand) |
| הליגה הפתוחה / results | `open.html`, `open-results.html` | **generated** by `tools/build_pages.py` |
| הליגה הפתוחה: results and student (אס"א) league | Noam's pages in repo `ligaartzit/open-league` (`index.html`, `asa.html`), linked from the two cards in `open.html` (opens as a full page, `?from=league` makes their back button return here). `open-results.html` is no longer linked. | not in this repo |
| הליגה הארצית / results / full season list | `national.html`, `national-results.html`, `national-season.html` | **generated** by `tools/build_pages.py` |
| אליפויות ישראל | `championships.html` | **generated** by `tools/build_pages.py` |

The generated pages load their data in the browser, so **changing a file in `data/` needs no rebuild.**
Rebuild only when you change a page's layout or text, which means editing `tools/build_pages.py` and running `python3 tools/build_pages.py`.

The shared files:
- `assets/site.css`: design.
- `assets/site.js`: helpers and `ILCA_PAGES`, the ilca.org.il address of every page. Links between pages use these addresses, so if a WordPress page address changes, update it there.

**After any change to `assets/site.css` or `assets/site.js`, bump the version:**
1. Set `V` at the top of `tools/build_pages.py` to a new value, e.g. `20261120a`.
2. Replace the old `?v=` value in `index.html` (search for `?v=`).
3. Run both build scripts.

Otherwise browsers keep the old cached files, which already caused broken back-links once.

Design: Noam's "דף תוצאות התאחדות הטיפוס" (Claude Design). Keep the existing look; don't restyle when updating data.

## Data files

### `data/calendar.json`: all competitions, all leagues

Sources (two Google Sheets):
- **הליגה הפתוחה**: "רשימת תחרויות הליגה הפתוחה- עונת 2027-2026" (id `1t7v-caJJMWF6D6ToL2j2286n3eHruvNp1NIqUqOy0k8`), tab **תחרויות לפרסום** only. Ignore the סטודנטים tab and the "תחרויות נוספות יפתחו בקרוב" row. When registration opening is "בקרוב", add `"note": "פתיחת הרישום: בקרוב"`. A month with no exact date gets `approx`.
- **All other leagues** (national, elite, championships): "רשימת תחרויות ליגה ארצית וסימולציות- עונת 2027-2026" (id `1nf2STPq1VxF4VZF2PKiMU252FJIoy8kPzrXVWVB2T_E`), one tab per league.
The sheet does not update the site by itself. When asked to update the calendar, read the sheet, then rewrite the matching items and set `"updated"` to today.

Each item looks like this:

```json
{"league": "national", "kind": "boulder", "start": "2026-12-05", "end": "2026-12-05",
 "title": "venue", "sub": "short description", "cats": "categories",
 "regClose": "2026-11-28", "hours": "...", "note": "..."}
```

| Field | Meaning |
|---|---|
| `league` | `national` / `elite` / `open` / `champ` |
| `kind` | `boulder` / `lead` / `sim` (simulation) |
| `status` | `"בוטלה"` for a cancelled competition. Keep the item; it is shown struck through. |
| `approx` | text such as `"מאי–יוני"` when there's no exact date yet. It isn't shown as an upcoming competition. |
| `fee`, `feeMember` | Open League only |
| `info` | link to the competition's info page (the Open League sheet's "קישור לדף מידע" column); shown as "לדף המידע" |
| `regOpen`, `regCloseTime`, `link` | championships; registration status is computed from these |

Quirks of the sheet:
- Merged cells mean a value applies to several rows.
- Some dates are text, not dates.
- In the adults boulder championship row the start and end dates were swapped. Always sanity-check that start ≤ end.

### `data/updates.json`: the scrolling updates bar (chyron) on the landing page

`items` is a list of `[title, text]` pairs, e.g. `["ליגת העל בולדר 2 · בוגרים", "X במקום הראשון, Y במקום השני, Z במקום השלישי"]`.
After every competition, replace the old podium lines with the new ones and remove lines that are no longer current.

### `data/results.json`: results links for the Open and National leagues

Per league there is a `drive` folder link and `items`. Each item is one competition: `kind`, `start`, `title`, `sub`, `cats`, `pdf` (link to the results PDF; empty = not yet).


**Linking a results PDF (Open / National League)** — the usual request after a competition ("I uploaded the results of X to the folder, link them"):
1. Find the PDF in the league's Drive results folder (National League: folder `1jJgn8b1U44_tK8pYW7FPU0GSjuxUbxlo`, subfolders בולדר / הובלה; Open League: the `drive` folder in `data/results.json`). File names carry the venue and the date, e.g. "תוצאות לפרסום - מאנקיז אשדוד 8.12.26.pdf".
2. Check that the file is viewable by anyone with the link (Drive visibility "UNLISTED"/"anyone with the link"). If not, ask the person to change its sharing first.
3. Find the competition in `data/calendar.json` (same league and date). In `data/results.json`, under that league's `items`, update the item with the same `start` and `title`, or add one copying `kind`, `start`, `title`, `sub`, `cats` from the calendar item, and set `"pdf": "https://drive.google.com/file/d/<fileId>/view"`. Keep items sorted newest first. No rebuild needed.
4. Privacy check, commit, push, and check the results page: the competition shows "לתוצאות (PDF)". A competition held today appears as soon as its PDF is linked.

There is no automatic linking: someone has to ask (the competition manager or Noam, each through their own Claude).

### `data/national-photos.json`

`national-photos.json` holds the slideshow photos, shown at the bottom of the landing page (`index.html`); the page hides it when empty.
The National League leaders (מובילי הליגה) need no updating: `national.html` reads them live from the published cumulative-points Google Sheet (the same source as ligaartzit.github.io/ligaartzit), top 3 per category, for boulder and lead.
Photo credit: הילארי חכמון.

## Elite League (ליגת העל) after each competition

**The Elite page has no results of its own.** `elite.html` reads everything in the browser from the national rankings site (repo `goony663/National-Rankings`, folder `data/`):
- `results.json`: every athlete's place per competition. This is the rankings' own data, updated with the rankings procedure (the "israel-climbing-rankings-update" skill).
- `competitions.json`: the season calendar. Elite League competitions are those with `kind: "league"`.
- `elite.json`: Elite-page extras per competition: full `venue`, `cats`, `regClose`, and the Drive results `folder` (the "כל התוצאות" button).

The page shows podiums for בוגרים, בוגרות (the open pool) and U17 (the U17 pool: U17 only, U15 athletes are not shown).

So after an Elite League competition:
1. **Update the national rankings** as usual (results computed once, checked against the official PDFs).
2. In the rankings repo's `data/elite.json`, set the competition's `folder` (Drive folder id of its results). For a new competition, also add `venue`, `cats`, `regClose`.
3. Update the podium lines in this repo's `data/updates.json` (the landing page's updates bar). The Elite page builds its own updates bar.

Nothing in this repo needs rebuilding. `tools/elite/build_elite.py` is only for changes to the page's design (`template.html`).

## Naming rules (Hebrew text)

- A round is always **סבב** (סבב 1, סבב 2), never "סיבוב" or "גמר".
- Groups are **בוגרים** and **בוגרות**, not "גברים פתוח" / "נשים פתוח".
- Competition names: "ליגת העל בולדר 1", "ליגת העל בולדר 2", "ליגת העל הובלה 1", and so on.
- Never use Times New Roman for Hebrew. The site's fonts are Karantina (headings) and Heebo, in `assets/fonts/`.

## Privacy (required)

- ID numbers (ת.ז) and birth dates must never appear in the repo.
- Before every push, run `grep -rlE '[0-9]{9}' --include=*.json --include=*.html .`. It must print nothing.
- Never commit xlsx files.

## Checking

- After pushing, wait about a minute, then open the changed page at https://goony663.github.io/ILCA-Leagues/<page>.html.
  If possible, also open its ilca.org.il page, and check that the change is there and nothing else broke.
- WordPress admin is for reading only. Don't change WordPress pages unless explicitly asked.

## For Claude: before you push

Tell the person what you are about to publish, in a short summary:
- which pages and files change;
- for results, the podiums;
- for the calendar, the competitions added, changed or removed.

Push after they confirm.
