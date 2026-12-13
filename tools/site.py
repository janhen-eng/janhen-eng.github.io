import json, sys, html
# Aufruf: python3 site.py briefing.json briefing.html liste.json outdir
d = json.load(open(sys.argv[1], encoding='utf-8'))
body = open(sys.argv[2], encoding='utf-8').read()
try:
    liste = json.load(open(sys.argv[3], encoding='utf-8'))
except Exception:
    liste = []
out = sys.argv[4]
E = lambda s: html.escape(str(s or ''))
date = d['date']
title = (d.get('wissen') or {}).get('title', '')
liste = [x for x in liste if x.get('date') != date]
liste.append({'date': date, 'edition': d.get('edition', ''), 'wissen': title,
              'brief': (d.get('brief') or [{}])[0].get('text', '')})
liste.sort(key=lambda x: x['date'], reverse=True)

def page(inner, ttl, prefix):
    return f'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Briefing">
<title>{E(ttl)}</title>
<style>body{{margin:0;background:#fff;padding:0 12px 24px}}a{{word-break:break-word}}
nav{{max-width:680px;margin:0 auto;padding:10px 0;display:flex;gap:16px;font:600 15px -apple-system,Helvetica,Arial,sans-serif}}
nav a{{color:#14213d;text-decoration:none;padding:8px 0}}</style></head><body>
<nav><a href="{prefix}index.html">Heute</a><a href="{prefix}archiv.html">Archiv</a></nav>
{inner}</body></html>'''

def wd(ds):
    import datetime
    t = datetime.date.fromisoformat(ds)
    return ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'][t.weekday()] + t.strftime(' %d.%m.%Y')

import os
os.makedirs(os.path.join(out, 'ausgaben'), exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page(body, 'Tägliches Briefing', ''))
open(os.path.join(out, 'ausgaben', date + '.html'), 'w', encoding='utf-8').write(page(body, 'Briefing ' + date, '../'))
rows = ''.join(
    f'<a href="ausgaben/{E(x["date"])}.html" style="display:block;padding:12px 4px;border-bottom:1px solid #e5e5e5;color:#1a1a1a;text-decoration:none">'
    f'<b style="color:#14213d">{E(wd(x["date"]))}</b><br><span style="color:#0b6e6e">Wissen: {E(x.get("wissen"))}</span><br>'
    f'<span style="font-size:14px;color:#555">{E(x.get("brief"))}</span></a>' for x in liste)
arch = (f'<div style="font-family:-apple-system,Helvetica,Arial,sans-serif;max-width:680px;margin:0 auto">'
        f'<h1 style="font-size:26px">Archiv</h1>{rows}</div>')
open(os.path.join(out, 'archiv.html'), 'w', encoding='utf-8').write(page(arch, 'Briefing-Archiv', ''))
json.dump(liste, open(os.path.join(out, 'liste.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(out, '.nojekyll'), 'w').write('')
print('ok', len(liste), 'Ausgaben')
