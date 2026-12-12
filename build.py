#!/usr/bin/env python3
"""survey.json + template.html → index.html, 그리고 apps-script/Code.gs 의 시트 설정·열 목록을 맞춥니다.
사용: python3 build.py   (같은 폴더에서)"""
import json, re, os
D = os.path.dirname(os.path.abspath(__file__))
c = json.load(open(os.path.join(D, 'survey.json'), encoding='utf-8'))

def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')

def qhtml(n, q):
    key, typ, req = q['key'], q['type'], q.get('required', False)
    h = f'<fieldset class="q" data-key="{key}" data-type="{typ}"' + (' data-req="1"' if req else '') + (f' data-max="{q["max"]}"' if q.get('max') else '') + '>'
    h += f'<legend id="q-{key}"><span class="n">{n:02d}</span>{esc(q["title"])}' + ('' if req else ' <span class="opt">선택</span>') + '</legend>'
    if q.get('help'): h += f'<p class="help">{esc(q["help"])}</p>'
    ch = q.get('choices', [])
    if typ in ('check', 'radio'):
        t = 'checkbox' if typ == 'check' else 'radio'
        h += '<div class="opts">' + ''.join(f'<label class="o"><input type="{t}" name="{key}" value="{esc(x)}"><i></i><span>{esc(x)}</span></label>' for x in ch)
        if q.get('other'): h += f'<label class="o other"><input type="{t}" name="{key}" value="__other"><i></i><span>기타</span><input type="text" class="ot" data-for="{key}" placeholder="직접 적어 주세요" aria-label="기타 내용"></label>'
        h += '</div>'
    elif typ == 'grid':
        h += '<div class="grid"><div class="gr gh"><span></span>' + ''.join(f'<span>{esc(x)}</span>' for x in ch) + '</div>'
        for r in q['rows']:
            h += f'<div class="gr" data-row="{r}"><span class="rn">{r}</span>' + ''.join(f'<label class="gc"><input type="radio" name="plan_{r}" value="{esc(x)}" aria-label="{r} {esc(x)}"><i></i><em>{esc(x)}</em></label>' for x in ch) + '</div>'
        h += '</div>'
    elif typ == 'text': h += f'<input type="text" class="tx" name="{key}" autocomplete="off" aria-labelledby="q-{key}">'
    elif typ == 'para': h += f'<textarea class="tx" name="{key}" rows="4" aria-labelledby="q-{key}"></textarea>'
    return h + '<p class="err" role="alert"></p></fieldset>'

for q in c['questions']:
    if q['type'] == 'grid' and q['key'] != 'plan':
        raise SystemExit('grid 문항의 key 는 지금 "plan" 하나만 지원해요.')

cards = ''.join(f'''<label class="sess" data-id="{s["id"]}" data-color="{s["color"]}" data-area="{s["area"]}">
<input type="radio" name="session" value="{esc(s["value"])}"><span class="chip" style="background:{s["color"]}"></span>
<span class="sn">{esc(c["tag"])} {s["id"]} · {s["area"]}</span><span class="sd">{s["date"]}<br>{s["time"]}</span>''' + (f'<span class="sx">{s["note"]}</span>' if s.get('note') else '') + f'''
<span class="sp">{s["place"]}</span><span class="sa">{s["address"]}</span></label>''' for s in c['sessions'])

n = c.get('notice')
notice = '' if not n else ('<div class="box"><h3>' + n['title'] + '</h3>' + (f'<p class="note">{n["note"]}</p>' if n.get('note') else '') +
          '<dl>' + ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in n['rows']) + '</dl></div>')

h = c['handle']
ig = f'<a class="ig" href="https://www.instagram.com/{h}/" target="_blank" rel="noopener">@{h}</a>'
hero = open(os.path.join(D, c['hero_svg']), encoding='utf-8').read().strip() if c.get('hero_svg') else ''
V = {'PAGE_TITLE': esc(c['page_title']), 'DESCRIPTION': esc(c['description']), 'BASE_BG': c['base_bg'], 'URL': c['url'],
     'TAG': esc(c['tag']), 'IG_LINK': ig, 'IG_LINK_JS': ig.replace("'", "\\'"), 'HANDLE': h, 'TITLE_HTML': c['title_html'],
     'SUBTITLE': esc(c['subtitle']), 'INTRO': esc(c['intro']), 'SESSION_QUESTION': esc(c['session_question']),
     'HERO': hero, 'CARDS': cards, 'QS': ''.join(qhtml(i + 3, q) for i, q in enumerate(c['questions'])),
     'NOTICE': notice, 'DONE_HTML': c['done_html'], 'YEAR': str(c['year']), 'OWNER': esc(c['owner']), 'EMAIL': c['email']}
t = open(os.path.join(D, 'template.html'), encoding='utf-8').read()
t = re.sub(r'\{\{([A-Z_]+)\}\}', lambda m: V[m.group(1)], t)
t = '\n'.join(l.strip() for l in t.split('\n') if l.strip()) + '\n'
open(os.path.join(D, 'index.html'), 'w', encoding='utf-8').write(t)

# Apps Script: 시트 ID·탭·열 목록을 survey.json 과 맞춤
cols = [('session', c['session_question']), ('name', '이름'), ('insta', '인스타그램 아이디')]
for q in c['questions']:
    if q['type'] == 'grid': cols += [(f'plan_{r}', f'{q["title"]} [{r}]') for r in q['rows']]
    else: cols.append((q['key'], q['title']))
js = lambda s: "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"
colsjs = 'var COLS = [\n' + ',\n'.join(f'  [{js(k)}, {js(v)}]' for k, v in cols) + '\n];'
p = os.path.join(D, 'apps-script', 'Code.gs'); g = open(p, encoding='utf-8').read()
g = re.sub(r"var SHEET_ID = '.*?';", f"var SHEET_ID = '{c['sheet_id']}';", g)
g = re.sub(r"var TAB = '.*?';", f"var TAB = {js(c['sheet_tab'])};", g)
g = re.sub(r'var COLS = \[.*?\n\];', lambda m: colsjs, g, flags=re.S)
open(p, 'w', encoding='utf-8').write(g)
print('index.html', len(t), 'bytes · Code.gs 열', len(cols) + 1, '개')
