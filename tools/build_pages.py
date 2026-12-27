# Generates the league pages of the ILCA-Leagues site (design: Noam). Run: python3 build.py
import os
import os
V='20261117b'  # bump after changing assets/site.css or site.js, so browsers load the new version
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
ARROW_L='<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6"></path></svg>'
ARROW_L22=ARROW_L.replace('width="18" height="18"','width="22" height="22"')
BACK_SVG='<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"></path></svg>'
CHEV='<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"></path></svg>'
PDF_SVG='<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"></path><path d="M14 3v5h5"></path><path d="M9 13h6"></path><path d="M9 17h6"></path></svg>'
FOLDER_SVG='<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path></svg>'

def page(fname, title, h1, sub, back, body, script, gap=40):
    back_html = ''
    if back:
        attr = f'data-page="{back[0]}"' if not back[0].endswith('.html') else f'href="{back[0]}"'
        back_html = f'<a class="back" {attr}>{BACK_SVG}<span>{back[1]}</span></a>\n'
    html = f'''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="assets/site.css?v={V}">
</head>
<body>
<div class="wrap" style="gap:{gap}px">
{back_html}<header class="site-head">
  <div>
    <h1 class="disp">{h1}</h1>
    <div class="sub">{sub}</div>
  </div>
  <img class="logo" style="height:64px" src="assets/logo.svg" alt="התאחדות הטיפוס בישראל">
</header>
{body}
</div>
<script src="assets/site.js?v={V}"></script>
<script>
{script}
</script>
</body>
</html>
'''
    open(OUT+fname,'w').write(html)

# ---------- shared JS snippets ----------
UPCOMING_JS = r'''
function upcomingRow(c, opts = {}){
  const meta = [];
  if (c.cats) meta.push(`<span>קטגוריות: <strong>${ILCA.esc(c.cats)}</strong></span>`);
  meta.push(ILCA.regText(c));
  if (c.hours) meta.push(`<span>שעות: <strong>${ILCA.esc(c.hours)}</strong></span>`);
  if (c.fee) meta.push(`<span>דמי רישום: <strong>${ILCA.esc(c.fee)}</strong>${c.feeMember ? ' · ' + ILCA.esc(c.feeMember) : ''}</span>`);
  if (c.info && /^https:\/\//.test(c.info)) meta.push(`<span><a href="${ILCA.esc(c.info)}" target="_blank" rel="noopener" style="color:var(--steel);font-weight:600">לדף המידע</a></span>`);
  return `<article class="item">${ILCA.dateBox(c)}<div class="body"><h3>${ILCA.esc(c.title)}</h3><div class="vn">${ILCA.esc(c.sub)}</div>
    <div class="meta">${meta.join('')}</div>${c.note ? `<div class="note">${ILCA.esc(c.note)}</div>` : ''}</div></article>`;
}
function nextOf(items, league, n){
  return items.filter(c => c.league === league && !c.status && !c.approx && ILCA.dayDiff(c.end || c.start) >= 0)
              .sort((a, b) => ILCA.D(a.start) - ILCA.D(b.start)).slice(0, n);
}
'''
RESULTS_JS = r'''
// Past competitions of a league (from the calendar), newest first, each with its results PDF when there is one
function resultsPage(league){
  let disc = 'boulder', cal = [], res = { items: [], drive: '' };
  const pick = d => { disc = d; draw(); };
  function draw(){
    ILCA.discButtons(document.getElementById('discs'), disc, pick);
    const label = ILCA.KIND[disc];
    document.getElementById('htitle').textContent = `תחרויות ${label} שהתקיימו`;
    const kindOk = c => c.kind === disc || (disc === 'boulder' && c.kind === 'sim' && /בולדר/.test(c.sub)) || (disc === 'lead' && c.kind === 'sim' && /הובלה/.test(c.sub));
    const pdfOf = c => { const r = (res.items || []).find(x => x.start === c.start && x.title === c.title); return r && r.pdf; };
    /* held = ended before today, or held today and its results are already up */
    const held = c => { const dd = ILCA.dayDiff(c.end || c.start); return dd < 0 || (dd <= 0 && ILCA.dayDiff(c.start) <= 0 && !!pdfOf(c)); };
    const past = cal.filter(c => c.league === league && !c.status && kindOk(c) && held(c))
                    .sort((a, b) => ILCA.D(b.start) - ILCA.D(a.start));
    document.getElementById('list').innerHTML = past.map(c => {
      const d = ILCA.D(c.start), e = c.end && c.end !== c.start ? ILCA.D(c.end) : null, pdf = pdfOf(c);
      return `<article class="item" style="flex-wrap:wrap;padding:12px 0">
        <div class="date"><span class="n disp ltr">${e ? `${d.getDate()}–${e.getDate()}` : d.getDate()}</span><span class="m">${ILCA.MONTHS[d.getMonth()]}</span></div>
        <div class="body" style="flex:1 1 170px"><h3>${ILCA.esc(c.title)}</h3><div class="vn">${ILCA.esc(c.sub)}</div>
          ${c.cats ? `<div style="font-size:13px;color:var(--muted);margin-top:2px">קטגוריות: <strong style="color:var(--navy);font-weight:600">${ILCA.esc(c.cats)}</strong></div>` : ''}</div>
        ${pdf ? `<a class="btn" href="${pdf}" target="_blank" rel="noopener">__PDF__<span>לתוצאות (PDF)</span></a>` : '<span class="chip">התוצאות יעלו בקרוב</span>'}
      </article>`;
    }).join('');
    const next = cal.filter(c => c.league === league && !c.status && kindOk(c) && ILCA.dayDiff(c.start) >= 0).sort((a, b) => ILCA.D(a.start) - ILCA.D(b.start))[0];
    document.getElementById('empty').hidden = past.length > 0;
    document.getElementById('empty').textContent = `עוד לא התקיימו תחרויות ${label} העונה.` + (next ? ` התחרות הראשונה: ${next.title}, ${ILCA.dm(ILCA.D(next.start))}.` : '');
  }
  Promise.all([ILCA.json('data/calendar.json'), ILCA.json('data/results.json')]).then(([c, r]) => {
    cal = c.items || []; res = r[league] || res;
    if (res.drive) document.getElementById('drive').href = res.drive;
    draw();
  }).catch(() => { document.getElementById('list').innerHTML = '<div class="empty">לא ניתן לטעון את התוצאות.</div>'; });
  draw();
}
'''.replace('__PDF__', PDF_SVG)

def results_body():
    return f'''<div class="dgroup" role="group" aria-label="ענף" id="discs"></div>
<section class="main" style="flex:none">
  <h2 class="disp" id="htitle" style="margin-bottom:8px">תחרויות שהתקיימו</h2>
  <div class="list" id="list"></div>
  <div class="empty" id="empty" hidden></div>
  <div class="foot"><p>התוצאות מתפרסמות כאן אחרי כל תחרות. התחרות האחרונה מופיעה ראשונה.</p>
    <a class="tlink" id="drive" href="#" target="_blank" rel="noopener">{FOLDER_SVG}<span>לכל קבצי התוצאות בדרייב</span></a></div>
</section>'''

def panel(title, links):
    out = f'<aside class="side panel" aria-label="{title}"><div class="stripe s1" aria-hidden="true"></div><div class="stripe s2" aria-hidden="true"></div><h2 class="disp">{title}</h2>'
    for kind, label, href, extra in links:
        if kind == 'big':
            out += f'<a class="bigbtn" href="{href}" target="_blank" rel="noopener"><span><strong>{label}</strong>{ARROW_L22}</span></a>'
        else:
            out += f'<a class="plink" href="{href}" target="_blank" rel="noopener"><strong>{label}</strong>{f"<span>{extra}</span>" if extra else ""}</a>'
    return out + '</aside>'

def accordion(aid, title, subtitle, inner):
    return f'''<section class="acc"><button type="button" aria-expanded="false" aria-controls="{aid}">
  <span class="acc-t"><b>{title}</b>{f"<span>{subtitle}</span>" if subtitle else ""}</span>
  <span class="acc-s"><span class="acc-lbl">פתיחה</span>{CHEV}</span></button>
  <div class="acc-p" id="{aid}" hidden>{inner}</div></section>'''

def navcard(title, text, go, href=None, page=None, bar='var(--steel)', plain=False, target='_blank'):
    # target '_top' opens the link as a whole page even when this page is shown inside the federation site's frame
    attr = f'href="{href}" target="{target}" rel="noopener"' if href else (f'data-page="{page}"' if page else '')
    tag = 'a' if attr else 'div'
    cls = 'lcard' + (' plain' if plain else '')
    gocls = 'go' if attr else 'go" style="color:var(--slate)'
    return f'<{tag} class="{cls}" {attr}><div class="bar" aria-hidden="true" style="background:{bar}"></div><h3 class="disp">{title}</h3><p><span>{text}</span></p><span class="{gocls}">{go}</span></{tag}>'

# ---------- Open League ----------
open_cats = '''<div style="overflow-x:auto"><table class="simple"><thead><tr><th scope="col">קטגוריה</th><th scope="col">גיל</th><th scope="col">שנתונים</th></tr></thead><tbody>
<tr><th scope="row">U30</th><td>19–29</td><td>1998–2008</td></tr>
<tr><th scope="row">U40</th><td>30–39</td><td>1988–1997</td></tr>
<tr><th scope="row">Seniors</th><td>40 ומעלה</td><td>1987 ומטה</td></tr>
<tr><th scope="row">PRO</th><td>19 ומעלה</td><td>2008 ומטה</td></tr></tbody></table></div>
<ul>
<li><strong>חלוקה לגברים ונשים</strong> בכל הקטגוריות.</li>
<li><strong>קטגוריית PRO:</strong> מיועדת למטפסים ומטפסות בעלי ניסיון תחרותי משמעותי, אשר במהלך חמש השנים האחרונות השתתפו באחד או יותר מהבאים: ליגת העל, נבחרת ישראל, תחרויות בינלאומיות רשמיות, חצי גמר אליפות ישראל. הקטגוריה פתוחה גם למטפסים המעוניינים לאתגר את עצמם ולהתחרות בה.</li>
<li><strong>איחוד קטגוריות:</strong> קטגוריה שבה לא יהיו לפחות 8 משתתפים או משתתפות עשויה להתאחד עם קטגוריית גיל אחרת, בהתאם לשיקול דעת צוות ההתאחדות. קטגוריית הפרו לא תאוחד עם קטגוריה אחרת.</li>
</ul>'''
open_champ = '''<p style="margin:0;font-size:17px;font-weight:600">האליפות הפתוחה היא אירוע השיא של עונת הליגה.</p>
<p style="margin:0">בסיום העונה, בחודשים <strong>יוני–יולי</strong>, יתקיים אירוע השיא של הליגה – האליפות הפתוחה בבולדר ובהובלה. האליפות תתקיים במתכונת תחרות רשמית, בדומה לפורמט הנהוג באליפויות ישראל, ובסיומה יוענקו פרסים לזוכות ולזוכים שיעפילו לפודיום.</p>
<div style="display:flex;flex-direction:column;gap:6px"><strong>כדי להשתתף באליפות הפתוחה, יש לעמוד בתנאים הבאים:</strong>
<ul><li>רישום בהתאחדות הטיפוס.</li><li>אישור מרופא ספורט בתוקף לעונת התחרויות (שהתקבל לפני התחרות הראשונה בה אתם מעוניינים להשתתף).</li><li>השתתפות בלפחות <strong>3 תחרויות</strong> של הליגה הפתוחה במהלך העונה.</li></ul></div>
<div role="note" class="callout">אם אתם מתכננים להשתתף באליפות הפתוחה, מומלץ להסדיר את האישור הרפואי ולהתחיל לצבור את 3 תחרויות הליגה הנדרשות כבר בתחילת העונה.</div>'''
FULL = 'https://open-climbing-league.base44.app/'
page('open.html','הליגה הפתוחה – התאחדות הטיפוס','הליגה הפתוחה','הליגה הפתוחה לבוגרים ולבוגרות (18+)',('landing','חזרה לתחרויות לאומיות'),
f'''<div class="row2">
  <section class="main">
    <div class="shead"><h2 class="disp">התחרויות הקרובות</h2>
      <a class="btn" href="{FULL}" target="_blank" rel="noopener"><span>רשימת התחרויות המלאה</span>{ARROW_L}</a></div>
    <div class="list" id="upcoming"><div class="empty">טוען…</div></div>
  </section>
  {panel('הרשמה ומידע',[('big','הרשמה לתחרויות הליגה','https://loglig.com/Activity/Form/63270?seasonId=1762',''),('p','רשימת התחרויות המלאה',FULL,''),('p','מידע על הליגה','https://drive.google.com/file/d/1wagU9MQNMxekRhep0qeBUp07LfQnT6cF/view','')])}
</div>
<div class="row2" style="align-items:stretch">
  <div class="main" style="gap:18px">
    {accordion('cats','הקטגוריות','U30 · U40 · Seniors · PRO',open_cats)}
    {accordion('open-champ','האליפות הפתוחה','אירוע השיא של העונה',open_champ)}
  </div>
  <nav class="side-nav" aria-label="תוצאות וליגות נוספות">
    {navcard('תוצאות התחרויות','התוצאות המלאות של כל תחרות, בבולדר ובהובלה','לתוצאות',href='https://ligaartzit.github.io/open-league/?from=league',target='_top')}
    {navcard('ליגת הסטודנטים','בשיתוף אס״א ישראל. ניקוד מצטבר לספורטאים ולמוסדות האקדמיים.','לתוצאות ולדירוג',href='https://ligaartzit.github.io/open-league/asa.html?from=league',bar='var(--slate)',target='_top')}
  </nav>
</div>''',
UPCOMING_JS + r'''
ILCA.accordions();
ILCA.json('data/calendar.json').then(cal => {
  const n = nextOf(cal.items || [], 'open', 3);
  document.getElementById('upcoming').innerHTML = n.length ? n.map(c => upcomingRow(c)).join('') : '<div class="empty">אין תחרויות קרובות כרגע.</div>';
}).catch(() => { document.getElementById('upcoming').innerHTML = '<div class="empty">לא ניתן לטעון את רשימת התחרויות.</div>'; });
''')

page('open-results.html','תוצאות התחרויות – הליגה הפתוחה','תוצאות התחרויות','הליגה הפתוחה · עונת <span class="ltr">2026/27</span>',('open','חזרה לליגה הפתוחה'),
results_body(), RESULTS_JS + "resultsPage('open');", gap=28)

# ---------- National League ----------
page('national.html','הליגה הארצית – התאחדות הטיפוס','הליגה הארצית','ליגת הילדים והנוער, קטגוריות: U11 עד U19 (שנתונים 2009 עד 2018)',('landing','חזרה לתחרויות לאומיות'),
f'''<div class="row2">
  <section class="main">
    <div class="shead"><h2 class="disp">התחרויות הקרובות</h2>
      <a class="tlink" data-page="nationalSeason"><span>לרשימה המלאה</span>{ARROW_L}</a></div>
    <div class="list" id="upcoming"><div class="empty">טוען…</div></div>
  </section>
  {panel('הרשמה ומידע',[('big','הרשמה לתחרויות הליגה','https://loglig.com/Activity/Form/62989?seasonId=1762',''),('big','הרשמה לסימולציות מזכות','https://loglig.com/Activity/Form/63057?seasonId=1762',''),('p','מידע על הליגה','https://drive.google.com/file/d/1UrtAh3AUyAHpVd7kk7866ywP-9Vo0WlQ/view',''),('p','תקנון הליגה הארצית בבולדר','https://drive.google.com/file/d/1Uifrd67mOIvQqn55A7LkGWIWy8ZeGSMJ/view',''),('p','תקנון הליגה הארצית בהובלה','https://drive.google.com/file/d/11wfNcS_49COjTQXKWt13NESmXUJ7uGfZ/view','')])}
</div>
<div class="row2" style="align-items:stretch">
  <section class="main" id="leaders-sec">
    <div class="shead" style="align-items:center"><h2 class="disp">מובילי הליגה</h2>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px"><div class="dgroup" style="border:0;padding:0" role="group" aria-label="ענף" id="ldiscs"></div>
      <label style="display:flex;align-items:center;gap:8px;font-size:14px;color:var(--slate)"><span>קטגוריה</span><select class="sel" id="lcat"></select></label></div></div>
    <ol class="list" id="leaders" style="list-style:none;margin:0;padding:0"></ol>
    <div style="margin-top:8px;font-size:13px;color:var(--muted)" id="lnote"></div>
  </section>
  <nav class="side-nav" aria-label="תוצאות">
    {navcard('תוצאות התחרויות','התוצאות המלאות של כל תחרות, בבולדר ובהובלה','לתוצאות',page='nationalResults')}
    {navcard('תוצאות הליגה','הניקוד המצטבר בבולדר ובהובלה, לפי קטגוריה','לניקוד המצטבר',href='https://ligaartzit.github.io/ligaartzit/',bar='var(--navy)')}
  </nav>
</div>''',
UPCOMING_JS + r'''
ILCA.json('data/calendar.json').then(cal => {
  const n = nextOf(cal.items || [], 'national', 6);
  document.getElementById('upcoming').innerHTML = n.length ? n.map(c => upcomingRow(c)).join('') : '<div class="empty">אין תחרויות קרובות כרגע.</div>';
}).catch(() => { document.getElementById('upcoming').innerHTML = '<div class="empty">לא ניתן לטעון את רשימת התחרויות.</div>'; });

/* league leaders: live from the published cumulative-points sheet (same source as ligaartzit.github.io/ligaartzit) */
(function(){
  const SRC = {
    boulder: 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQUStnbf1_ODv8oLUjTQUEA616Uw-RP1bLdj9r6I-5n0qc-TqpyIF9bdQd1dCImH5GpkjL5eKU0NbIa/pub?gid=1628112734&single=true&output=csv',
    lead:    'https://docs.google.com/spreadsheets/d/e/2PACX-1vQUStnbf1_ODv8oLUjTQUEA616Uw-RP1bLdj9r6I-5n0qc-TqpyIF9bdQd1dCImH5GpkjL5eKU0NbIa/pub?gid=615586315&single=true&output=csv'
  };
  const cats = []; ['U11','U13','U15','U17','U19'].forEach(a => { cats.push(a + ' בנות'); cats.push(a + ' בנים'); });
  let disc = 'boulder', cat = cats[0];
  const data = {}, state = {};
  const sel = document.getElementById('lcat');
  sel.innerHTML = cats.map(c => `<option>${c}</option>`).join('');
  sel.onchange = () => { cat = sel.value; draw(); };
  const fills = ['var(--navy)','var(--slate)','var(--steel)'];
  function parseCSV(t){
    const out = []; let row = [], cur = '', q = false;
    for (let i = 0; i < t.length; i++) {
      const c = t[i];
      if (q) { if (c === '"') { if (t[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
      else if (c === '"') q = true;
      else if (c === ',') { row.push(cur); cur = ''; }
      else if (c === '\n' || c === '\r') { if (c === '\r' && t[i + 1] === '\n') i++; row.push(cur); out.push(row); row = []; cur = ''; }
      else cur += c;
    }
    if (cur || row.length) { row.push(cur); out.push(row); }
    return out;
  }
  const num = v => { const x = parseFloat(String(v == null ? '' : v).replace(/,/g, '').trim()); return isNaN(x) ? null : x; };
  function rowsOf(grid){
    const h = grid.findIndex(r => (r[0] || '').trim() === 'מזהה'); if (h < 0) return [];
    const H = grid[h].map(x => (x || '').trim()), col = n => H.indexOf(n);
    const cName = col('שם'), cCat = col('קטגוריה'), cClub = col('מועדון'), cTot = col('סה"כ ניקוד'), cRank = col('דירוג בקטגוריה');
    return grid.slice(h + 1).map(r => ({ name: (r[cName] || '').trim(), cat: (r[cCat] || '').trim(), club: (r[cClub] || '').trim(), total: num(r[cTot]), rank: num(r[cRank]) }))
               .filter(r => r.name && r.total !== null && r.rank !== null);
  }
  const fmt = n => Number.isInteger(n) ? n.toLocaleString('he-IL') : (Math.round(n * 10) / 10).toLocaleString('he-IL');
  function draw(){
    ILCA.discButtons(document.getElementById('ldiscs'), disc, d => { disc = d; draw(); });
    const el = document.getElementById('leaders');
    if (state[disc] !== 'ok') {
      el.innerHTML = `<li class="empty">${state[disc] === 'err' ? 'לא ניתן לטעון את טבלת הניקוד כרגע.' : 'טוען…'}</li>`;
      document.getElementById('lnote').textContent = '';
      return;
    }
    const rows = data[disc].filter(r => r.cat === cat && r.rank <= 3).sort((a, b) => a.rank - b.rank);
    el.innerHTML = rows.length ? rows.map(r => `
      <li class="item" style="gap:16px"><span class="lead-badge" style="background:${fills[Math.min(r.rank, 3) - 1]}"><span>${r.rank}</span></span>
        <div class="body"><strong style="font-size:17px">${ILCA.esc(r.name)}</strong><span style="font-size:13px;color:var(--muted)">${ILCA.esc(r.club)}</span></div>
        <div style="display:flex;flex-direction:column;align-items:flex-end"><strong class="disp" style="font-size:30px">${fmt(r.total)}</strong><span style="font-size:12px;color:var(--muted)">נקודות בליגה</span></div></li>`).join('')
      : '<li class="empty">אין עדיין ניקוד בקטגוריה הזו.</li>';
    document.getElementById('lnote').textContent = `${ILCA.KIND[disc]} · ${cat} · מתעדכן אוטומטית מטבלת הניקוד המצטבר`;
  }
  ['boulder', 'lead'].forEach(k => {
    state[k] = 'loading';
    fetch(SRC[k]).then(r => { if (!r.ok) throw 0; return r.text(); })
      .then(t => { data[k] = rowsOf(parseCSV(t)); state[k] = 'ok'; })
      .catch(() => { state[k] = 'err'; })
      .then(() => { if (k === disc) draw(); });
  });
  draw();
})();

''')

page('national-results.html','תוצאות התחרויות – הליגה הארצית','תוצאות התחרויות','הליגה הארצית וסימולציות · עונת <span class="ltr">2026/27</span>',('national','חזרה לליגה הארצית'),
results_body(), RESULTS_JS + "resultsPage('national');", gap=28)

page('national-season.html','כל תחרויות העונה – הליגה הארצית','כל תחרויות העונה','הליגה הארצית וסימולציות · עונת <span class="ltr">2026/27</span>',('national','חזרה לליגה הארצית'),
'''<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 20px;border-top:3px solid var(--navy);border-bottom:1px solid var(--mist);padding:12px 0">
  <div role="group" aria-label="סוג תחרות" style="display:flex;flex-wrap:wrap;gap:6px" id="filters"></div>
  <label style="display:inline-flex;align-items:center;gap:8px;min-height:44px;font-size:15px;color:var(--slate);cursor:pointer">
    <input type="checkbox" id="hide" style="width:20px;height:20px;accent-color:var(--navy);margin:0"><span>להסתיר תחרויות שכבר התקיימו</span></label>
</div>
<div id="months" style="display:flex;flex-direction:column;gap:28px"></div>
<div class="empty" id="empty" hidden>אין תחרויות שמתאימות לסינון.</div>
<div style="display:flex;flex-wrap:wrap;gap:10px">
  <a class="btn" href="https://loglig.com/Activity/Form/62989?seasonId=1762" target="_blank" rel="noopener">הרשמה לתחרויות הליגה</a>
  <a class="btn ghost" href="https://loglig.com/Activity/Form/63057?seasonId=1762" target="_blank" rel="noopener">הרשמה לסימולציות מזכות</a>
</div>''',
r'''
let kind = 'all', hidePast = false, items = [];
const FIL = [['all','הכל'],['boulder','ליגה · בולדר'],['lead','ליגה · הובלה'],['sim','סימולציות']];
function draw(){
  const f = document.getElementById('filters');
  f.innerHTML = FIL.map(([id, l]) => `<button type="button" class="fbtn" data-k="${id}" aria-pressed="${id === kind}">${l}</button>`).join('');
  f.querySelectorAll('button').forEach(b => b.onclick = () => { kind = b.dataset.k; draw(); });
  const months = [];
  items.filter(c => c.league === 'national').sort((a, b) => ILCA.D(a.start) - ILCA.D(b.start)).forEach(c => {
    const past = ILCA.dayDiff(c.end || c.start) < 0;
    if (kind !== 'all' && c.kind !== kind) return;
    if (hidePast && past) return;
    const d = ILCA.D(c.start), title = `${ILCA.MONTHS[d.getMonth()]} ${d.getFullYear()}`;
    let m = months[months.length - 1]; if (!m || m.title !== title) { m = { title, rows: [] }; months.push(m); }
    m.rows.push({ c, past });
  });
  document.getElementById('months').innerHTML = months.map(m => `<section><h2 class="disp" style="margin-bottom:8px">${m.title}</h2><div class="list">${m.rows.map(({c, past}) => {
    const s = ILCA.D(c.start), e = c.end ? ILCA.D(c.end) : null;
    const day = e ? `${s.getDate()}–${e.getDate()}` : `${s.getDate()}`;
    const wd = e ? `${ILCA.DAYS[s.getDay()]}-${ILCA.DAYS[e.getDay()]}` : `יום ${ILCA.DAYS[s.getDay()]}`;
    return `<article class="item ${past || c.status ? 'off' : ''}" style="align-items:flex-start">
      <div class="date" style="min-width:72px"><span class="n disp ltr" style="font-size:32px">${day}</span><span class="w" style="margin-top:3px">${wd}</span></div>
      <div class="body"><div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px"><h3 style="${c.status ? 'text-decoration:line-through' : ''}">${ILCA.esc(c.title)}</h3>${ILCA.kindTag(c.kind)}
        ${c.status ? `<span class="status">${ILCA.esc(c.status)}</span>` : past ? '<span class="past-tag">התקיימה</span>' : ''}</div>
        <div class="vn">${ILCA.esc(c.sub)}</div>
        <div class="meta"><span>קטגוריות: <strong>${ILCA.esc(c.cats)}</strong></span><span>סגירת רישום: <strong class="ltr">${ILCA.dm(ILCA.D(c.regClose))}</strong></span>${c.hours ? `<span>שעות: <strong>${ILCA.esc(c.hours)}</strong></span>` : ''}</div>
        ${c.note ? `<div class="note">${ILCA.esc(c.note)}</div>` : ''}</div></article>`;
  }).join('')}</div></section>`).join('');
  document.getElementById('empty').hidden = months.length > 0;
}
document.getElementById('hide').onchange = e => { hidePast = e.target.checked; draw(); };
ILCA.json('data/calendar.json').then(cal => { items = cal.items || []; draw(); })
  .catch(() => { document.getElementById('months').innerHTML = '<div class="empty">לא ניתן לטעון את רשימת התחרויות.</div>'; });
''', gap=28)

# ---------- Championships ----------
crit = '''<div style="display:flex;flex-wrap:wrap;gap:14px">
<div style="flex:1 1 300px;background:var(--mist);padding:16px 18px;display:flex;flex-direction:column;gap:4px"><strong class="disp" style="font-size:26px">אליפות ישראל בבולדר</strong><p style="margin:0">השלמת לפחות <strong>3 תחרויות מזכות</strong> לפני מועד האליפות.</p></div>
<div style="flex:1 1 300px;background:var(--mist);padding:16px 18px;display:flex;flex-direction:column;gap:4px"><strong class="disp" style="font-size:26px">אליפות ישראל בהובלה</strong><p style="margin:0">השלמת לפחות <strong>3 תחרויות מזכות</strong> לפני מועד האליפות, כאשר <strong>לפחות אחת מהן היא תחרות הובלה</strong>.</p></div></div>
<div style="display:flex;flex-direction:column;gap:6px"><strong style="font-size:17px">תחרויות מזכות הן:</strong>
<ul style="gap:2px"><li>תחרויות הליגה הארצית</li><li>סימולציות נוער-בוגרים שהוגדרו כתחרויות מזכות</li><li>תחרויות ליגת העל (לזכאים)</li></ul></div>
<div role="note" class="callout warn"><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex:0 0 auto;margin-top:2px"><path d="M12 9v4"></path><path d="M12 17h.01"></path><path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"></path></svg>
<div style="display:flex;flex-direction:column;gap:4px"><strong style="font-size:17px">שימו לב</strong><p style="margin:0">החל מהעונה הקרובה יבוטל הפטור הגורף שניתן למשתתפי ליגת העל מחובת השתתפות ב-3 תחרויות כתנאי סף לרישום לאליפות.</p><p style="margin:0">על כל הספורטאים המעוניינים להשתתף באליפויות ישראל להשלים את מספר התחרויות הנדרש לפני מועד האליפות.</p></div></div>'''
page('championships.html','אליפויות ישראל – התאחדות הטיפוס','אליפויות ישראל','בבולדר ובהובלה: ילדים, נוער, בוגרים · עונת <span class="ltr">2026/27</span>',('landing','חזרה לתחרויות לאומיות'),
f'''<section class="main" style="flex:none">
  <h2 class="disp" style="margin-bottom:10px">אליפויות העונה</h2>
  <div class="list" id="champs"><div class="empty">טוען…</div></div>
</section>
{accordion('criteria','קריטריונים להשתתפות באליפויות ישראל','',crit)}''',
r'''
ILCA.accordions();
ILCA.json('data/calendar.json').then(cal => {
  const now = new Date();
  const list = (cal.items || []).filter(c => c.league === 'champ').sort((a, b) => ILCA.D(a.start) - ILCA.D(b.start));
  document.getElementById('champs').innerHTML = list.map(c => {
    const s = ILCA.D(c.start), e = c.end ? ILCA.D(c.end) : null;
    const days = c.approx || (e ? `${s.getDate()}–${e.getDate()}` : `${s.getDate()}`);
    const month = c.approx ? 'מועד מדויק יפורסם' : ILCA.MONTHS[s.getMonth()];
    const closeAt = c.regClose ? new Date(c.regClose + 'T' + (c.regCloseTime || '23:59')) : null;
    const isClosed = closeAt && now > closeAt;
    const isOpen = !isClosed && c.regOpen && ILCA.dayDiff(c.regOpen) <= 0;
    const soon = !isOpen && !isClosed && (ILCA.D(c.start) - now) / 864e5 <= 92;
    const meta = [`<span>קטגוריות: <strong>${ILCA.esc(c.cats)}</strong></span>`];
    if (c.regOpen && !isOpen && !isClosed) meta.push(`<span>פתיחת רישום: <strong class="ltr">${ILCA.dm(ILCA.D(c.regOpen))}</strong></span>`);
    if (c.regClose && !isClosed) meta.push(`<span>סגירת רישום: <strong><span class="ltr">${ILCA.dm(ILCA.D(c.regClose))}</span>${c.regCloseTime ? ' בשעה <span class="ltr">' + c.regCloseTime + '</span>' : ''}</strong></span>`);
    let act = '';
    if (isOpen && c.link) act = `<a class="btn steel" href="${c.link}" target="_blank" rel="noopener"><span>להרשמה</span><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6"></path></svg></a>`;
    else if (isClosed) act = '<span class="chip" style="background:#f1f4f6;color:var(--muted)">ההרשמה נסגרה</span>';
    else if (soon) act = '<span class="chip">ההרשמה תיפתח בקרוב</span>';
    return `<article class="item" style="flex-wrap:wrap;gap:14px 18px;padding:12px 0">
      <div class="date" style="min-width:76px"><span class="n disp ltr" style="font-size:${c.approx ? 22 : 32}px">${days}</span><span class="m">${month}</span></div>
      <div class="body" style="flex:1 1 280px"><div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px"><h3 style="font-size:18px">${ILCA.esc(c.title)}</h3>${ILCA.kindTag(c.kind)}</div>
        <div class="meta">${meta.join('')}</div></div>${act}</article>`;
  }).join('');
}).catch(() => { document.getElementById('champs').innerHTML = '<div class="empty">לא ניתן לטעון את רשימת האליפויות.</div>'; });
''', gap=36)
print('built')
