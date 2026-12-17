"""Builds elite.html (ליגת העל page) from template.html.

  python3 tools/elite/build_elite.py

The page carries NO results of its own. In the browser it reads, from the national rankings site
(goony663.github.io/National-Rankings/data/, repo goony663/National-Rankings):
  results.json       place of every athlete per competition (the rankings' own data)
  competitions.json  season calendar (Elite League competitions = kind "league")
  elite.json         Elite League extras: full venue, categories, registration close, Drive results folder,
                     and the joint U15+U17 list for the U17 podium cards
So after a competition, update the rankings (and elite.json there); this page follows by itself.
Rebuild only when template.html, fonts.css or logo.svg change.
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
p = lambda f: os.path.join(HERE, f)
v = re.search(r"V='([^']+)'", open(os.path.join(HERE, '..', 'build_pages.py')).read()).group(1)
t = open(p('template.html')).read()
t = t.replace('__FONTS__', open(p('fonts.css')).read()).replace('__LOGO__', open(p('logo.svg')).read())
t = t.replace('</body>', f'<script src="assets/site.js?v={v}"></script>\n</body>', 1)
assert '__RESULTS__' not in t and '__META__' not in t
open(os.path.join(ROOT, 'elite.html'), 'w').write(t)
print('elite.html built')
