import json, sys, re, html
d = json.load(open(sys.argv[1], encoding='utf-8'))
E = lambda s: html.escape(str(s or ''))
COL = {'tech': '#1f5fbf', 'agrar': '#2f7d32', 'markt': '#b26a00', 'welt': '#7a3fa0', 'de': '#b0302a'}
NAME = {'tech': 'Technik & Innovation', 'agrar': 'Landtechnik & Agrar', 'markt': 'Markt & Wirtschaft', 'welt': 'Weltpolitik', 'de': 'Deutschland'}
F = "font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;"
def src(ss):
    if not ss: return ''
    return '<div style="font-size:13px;color:#666;margin-top:6px">Quellen: ' + ' · '.join(
        f'<a href="{E(s.get("url"))}" style="color:#1f5fbf">{E(s.get("label"))}</a>' for s in ss) + '</div>'
def tags(t, c):
    return ''.join(f'<span style="display:inline-block;font-size:12px;color:{c};border:1px solid {c};border-radius:10px;padding:1px 8px;margin:0 4px 4px 0">{E(x)}</span>' for x in (t or []))
def expr(s):
    s = E(s)
    s = re.sub(r'_\{([^}]*)\}', r'<sub>\1</sub>', s)
    s = re.sub(r'\^\{([^}]*)\}', r'<sup>\1</sup>', s)
    return s
o = []
o.append(f'<div style="{F}max-width:680px;margin:0 auto;color:#1a1a1a;font-size:16px;line-height:1.55">')
o.append(f'<div style="background:#14213d;color:#fff;padding:20px 18px;border-radius:8px"><div style="font-size:26px;font-weight:800">Tägliches Briefing</div><div style="opacity:.85">{E(d.get("date"))} · {E(d.get("edition"))}</div></div>')
# brief
o.append('<h2 style="font-size:20px;margin:22px 0 8px">Das Wichtigste</h2><ul style="padding-left:20px;margin:0">')
for b in d.get('brief', []):
    c = COL.get(b.get('cat'), '#333')
    o.append(f'<li style="margin-bottom:6px"><b style="color:{c}">{E(NAME.get(b.get("cat"), b.get("cat")))}:</b> {E(b.get("text"))}</li>')
o.append('</ul>')
# fitness (nur wenn als 3. Argument übergeben; nur für die E-Mail, nie für die Website)
fit = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else None
if fit:
    c = '#c2185b'
    AMP = {'gruen': ('#2f7d32', 'Bereit für Belastung'), 'gelb': ('#b26a00', 'Moderat belasten'), 'rot': ('#b0302a', 'Erholung priorisieren')}
    ac, at = AMP.get(fit.get('ampel'), ('#666', ''))
    o.append(f'<h2 style="font-size:22px;margin:30px 0 10px;padding-bottom:4px;border-bottom:3px solid {c};color:{c}">Schlaf & Training</h2>')
    o.append(f'<div style="border-left:6px solid {ac};background:#fafafa;padding:10px 12px;margin-bottom:12px"><div style="font-weight:800;color:{ac}">{E(at)}</div>{E(fit.get("fazit"))}</div>')
    sl = fit.get('schlaf')
    if sl:
        o.append(f'<div style="font-weight:700;font-size:17px;margin:10px 0 4px">Letzte Nacht: {E(sl.get("dauer"))}' + (f' · Score {E(sl.get("score"))}' if sl.get('score') not in (None, '') else '') + '</div>')
        if sl.get('phasen'): o.append(f'<div style="font-size:14px;color:#555;margin-bottom:4px">{E(sl["phasen"])}</div>')
        if sl.get('text'): o.append(f'<p style="margin:0 0 10px">{E(sl["text"])}</p>')
    if fit.get('werte'):
        o.append('<table style="width:100%;border-collapse:collapse;font-size:15px;margin-bottom:10px">' + ''.join(
            f'<tr style="border-bottom:1px solid #eee"><td style="padding:6px 4px"><b>{E(v.get("label"))}</b><br><span style="font-size:12px;color:#777">{E(v.get("sub"))}</span></td><td style="padding:6px 4px;text-align:right;font-weight:700;white-space:nowrap">{E(v.get("value"))}</td></tr>' for v in fit['werte']) + '</table>')
    if fit.get('woche'):
        o.append('<div style="font-weight:700;margin:10px 0 4px">Letzte Einheiten</div><table style="width:100%;border-collapse:collapse;font-size:14px">' + ''.join(
            f'<tr><td style="padding:3px 4px;white-space:nowrap;color:{c};vertical-align:top">{E(a.get("when"))}</td><td style="padding:3px 4px">{E(a.get("text"))}</td></tr>' for a in fit['woche']) + '</table>')
    em = fit.get('empfehlung')
    if em:
        o.append(f'<div style="background:#fce4ec;border-radius:8px;padding:12px 14px;margin:14px 0 6px"><div style="font-size:13px;color:{c};font-weight:700">Trainingsempfehlung heute</div><div style="font-size:18px;font-weight:800;margin:2px 0 6px">{E(em.get("titel"))}</div>')
        if em.get('text'): o.append(f'<p style="margin:0 0 6px">{E(em["text"])}</p>')
        if em.get('alternativ'): o.append(f'<p style="margin:0 0 6px"><b>Alternative:</b> {E(em["alternativ"])}</p>')
        if em.get('morgen'): o.append(f'<p style="margin:0"><b>Ausblick:</b> {E(em["morgen"])}</p>')
        o.append('</div>')
    o.append(f'<div style="font-size:12px;color:#777">{E(fit.get("stand"))}' + (f' · {E(fit["hinweis"])}' if fit.get('hinweis') else '') + ' · Keine medizinische Beratung.</div>')
# markets
m = d.get('markets') or {}
if m.get('quotes'):
    o.append('<h2 style="font-size:20px;margin:22px 0 8px">Märkte</h2><table style="width:100%;border-collapse:collapse;font-size:15px">')
    for q in m['quotes']:
        ch = q.get('chg')
        cs = '–' if ch is None else (f'{ch:+.2f} %'.replace('.', ','))
        cc = '#666' if ch is None else ('#2f7d32' if ch >= 0 else '#b0302a')
        o.append(f'<tr style="border-bottom:1px solid #e5e5e5"><td style="padding:6px 4px"><b>{E(q.get("name"))}</b><br><span style="font-size:12px;color:#777">{E(q.get("sub"))}</span></td><td style="padding:6px 4px;text-align:right">{E(q.get("value"))}</td><td style="padding:6px 4px;text-align:right;color:{cc};white-space:nowrap">{cs}</td></tr>')
    o.append(f'</table><div style="font-size:12px;color:#777;margin-top:4px">{E(m.get("asOf"))}</div>')
# sections
for s in d.get('sections', []):
    c = COL.get(s.get('cat'), '#333')
    o.append(f'<h2 style="font-size:22px;margin:30px 0 10px;padding-bottom:4px;border-bottom:3px solid {c};color:{c}">{E(NAME.get(s.get("cat"), s.get("cat")))}</h2>')
    for it in s.get('items', []):
        o.append(f'<div style="margin:0 0 22px">{tags(it.get("tags"), c)}<div style="font-size:18px;font-weight:700;margin:2px 0 6px">{E(it.get("title"))}</div>')
        if it.get('text'): o.append(f'<p style="margin:0 0 8px">{E(it["text"])}</p>')
        if it.get('points'): o.append('<ul style="margin:0 0 8px;padding-left:20px">' + ''.join(f'<li style="margin-bottom:4px">{E(p)}</li>' for p in it['points']) + '</ul>')
        if it.get('how'): o.append(f'<div style="background:#f3f6fb;border-left:3px solid {c};padding:8px 10px;margin:0 0 8px"><b>So funktioniert’s:</b> {E(it["how"])}</div>')
        if it.get('why'): o.append(f'<p style="margin:0 0 8px"><b>Warum es zählt:</b> {E(it["why"])}</p>')
        notes = [x for x in [it.get('note'), 'Nur eine Quelle' if it.get('single') else None] if x]
        if notes: o.append(f'<div style="font-size:13px;color:#8a5a00">Hinweis: {E(" · ".join(notes))}</div>')
        o.append(src(it.get('sources')) + '</div>')
    r = s.get('radar')
    if r and r.get('rows'):
        o.append(f'<div style="background:#f7f7f7;border-radius:8px;padding:12px 14px;margin-bottom:10px"><div style="font-weight:800;font-size:17px;margin-bottom:8px;color:{c}">{E(r.get("title"))}</div>')
        for row in r['rows']:
            col = '#999' if row.get('quiet') else '#1a1a1a'
            o.append(f'<div style="margin-bottom:10px;color:{col}"><b>{E(row.get("label"))}:</b> {E(row.get("text"))}{src(row.get("sources"))}</div>')
        o.append('</div>')
# wissen
w = d.get('wissen')
if w:
    c = '#0b6e6e'
    o.append(f'<h2 style="font-size:22px;margin:30px 0 10px;padding-bottom:4px;border-bottom:3px solid {c};color:{c}">Wissen des Tages</h2>{tags(w.get("tags"), c)}')
    o.append(f'<div style="font-size:21px;font-weight:800;margin:4px 0 8px">{E(w.get("title"))}</div><p style="font-style:italic;margin:0 0 12px">{E(w.get("lede"))}</p>')
    if w.get('numbers'):
        o.append('<table style="width:100%;border-collapse:collapse;margin-bottom:12px">' + ''.join(
            f'<tr><td style="padding:6px 8px;font-size:20px;font-weight:800;color:{c};white-space:nowrap;vertical-align:top">{E(n.get("value"))}</td><td style="padding:6px 8px;font-size:14px;color:#444">{E(n.get("label"))}</td></tr>' for n in w['numbers']) + '</table>')
    for p in w.get('parts', []):
        o.append(f'<div style="font-weight:700;font-size:17px;margin:14px 0 4px">{E(p.get("heading"))}</div><p style="margin:0">{E(p.get("text"))}</p>')
    if w.get('formulas'):
        o.append('<div style="font-weight:700;font-size:17px;margin:16px 0 6px">Formeln</div>')
        for f in w['formulas']:
            o.append(f'<div style="background:#f3f8f8;border-radius:6px;padding:8px 10px;margin-bottom:8px"><div style="font-size:13px;color:#555">{E(f.get("label"))}</div><div style="font-family:Georgia,serif;font-size:18px;margin:4px 0">{expr(f.get("expr"))}</div><div style="font-size:14px;color:#444">{E(f.get("legend"))}</div></div>')
    pr = w.get('practice')
    if pr: o.append(f'<div style="background:#eef6ee;border-left:3px solid #2f7d32;padding:10px 12px;margin:14px 0"><b>{E(pr.get("heading"))}</b><br>{E(pr.get("text"))}</div>')
    if w.get('takeaway'): o.append(f'<div style="font-weight:700;border:2px solid {c};border-radius:8px;padding:10px 12px;margin:10px 0">Merksatz: {E(w["takeaway"])}</div>')
    o.append(src(w.get('sources')))
# agenda
if d.get('agenda'):
    o.append('<h2 style="font-size:20px;margin:28px 0 8px">Termine</h2><table style="width:100%;border-collapse:collapse">')
    for a in d['agenda']:
        c = COL.get(a.get('cat'), '#333')
        o.append(f'<tr style="border-bottom:1px solid #eee"><td style="padding:6px 4px;white-space:nowrap;vertical-align:top;color:{c};font-weight:700">{E(a.get("when"))}</td><td style="padding:6px 4px">{E(a.get("text"))}</td></tr>')
    o.append('</table>')
fd = d.get('find')
if fd:
    o.append(f'<div style="background:#fff7e0;border-radius:8px;padding:12px 14px;margin-top:24px"><div style="font-weight:800;margin-bottom:4px">Fundstück: {E(fd.get("title"))}</div>{E(fd.get("text"))}{src(fd.get("sources"))}</div>')
o.append('<div style="font-size:12px;color:#999;margin:24px 0 8px;text-align:center">Automatisch erstellt von Claude</div></div>')
out = sys.argv[2]
open(out, 'w', encoding='utf-8').write(''.join(o))
print('ok', out, len(''.join(o)), 'Zeichen')
