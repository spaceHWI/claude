#!/usr/bin/env python3
"""survey.json(맨 위 폴더)과 하위 폴더의 survey.json 들 + template.html → 폴더마다 index.html.
apps-script/Code.gs 의 시트 ID와 폼별 탭·열 목록(FORMS)도 맞춥니다.
사용: python3 build.py"""
import json, re, os, glob
D = os.path.dirname(os.path.abspath(__file__))

def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')

def qhtml(n, q):
    key, typ, req = q['key'], q['type'], q.get('required', False)
    h = f'<fieldset class="q" data-key="{key}" data-type="{typ}"' + (f' data-only="{q["only"]}" hidden' if q.get('only') else '') + (' data-req="1"' if req else '') + (f' data-max="{q["max"]}"' if q.get('max') else '') + (f" data-weekly='{json.dumps(q['weekly'])}'" if q.get('weekly') else '') + '>'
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
    elif typ == 'checkgrid':  # 칸마다 체크(예: 평일·주말 × 오전·오후·저녁), 값은 "평일 저녁, 주말 오후"
        h += f'<div class="grid cg" style="--cols:{len(ch)}"><div class="gr gh"><span></span>' + ''.join(f'<span>{esc(x).replace("(", "<br>").rstrip(")")}</span>' for x in ch) + '</div>'
        for r in q['rows']:
            h += f'<div class="gr"><span class="rn">{esc(r)}</span>' + ''.join(f'<label class="gc"><input type="checkbox" name="{key}" value="{esc(r)} {esc(x.split("(")[0].strip())}" aria-label="{esc(r)} {esc(x)}"><i></i></label>' for x in ch) + '</div>'
        h += '</div>'
    elif typ == 'text': h += f'<input type="text" class="tx" name="{key}" autocomplete="off" aria-labelledby="q-{key}"' + (f' placeholder="{esc(q["placeholder"])}"' if q.get('placeholder') else '') + '>'
    elif typ == 'para': h += f'<textarea class="tx" name="{key}" rows="4" aria-labelledby="q-{key}"></textarea>'
    return h + '<p class="err" role="alert"></p></fieldset>'

def build(c, outdir, root):
    for q in c['questions']:
        if q['type'] == 'grid' and q['key'] != 'plan':
            raise SystemExit('grid 문항의 key 는 지금 "plan" 하나만 지원해요.')

    def seats(s):  # 신청 인원 / 정원. count 없으면 표시 안 함, capacity 없으면 인원만
        if s.get('closed'): return '<span class="seat"><em>마감</em></span>'
        if 'count' not in s: return ''
        n, cap = s['count'], s.get('capacity')
        if not cap: return f'<span class="seat">신청 {n}명 · 정원 없음</span>'
        full = n >= cap
        dots = ''.join(f'<b{" class=f" if i < n else ""}></b>' for i in range(cap))
        return (f'<span class="seat">{"<em>마감</em> " if full else ""}{n} / {cap}명' + ('' if full else f' · {cap - n}자리 남음') +
                f'</span><span class="dots" role="img" aria-label="정원 {cap}명 중 {n}명 신청">{dots}</span>')
    def contact(s):  # 이 회차는 연락처가 필수이고, 02번 문항의 문구가 바뀜
        return f' data-contact="{esc(json.dumps(s["contact"], ensure_ascii=False))}"' if s.get('contact') else ''
    def shut(s):  # 끝났거나(closed) 정원이 찬 회차
        return bool(s.get('closed') or (s.get('capacity') and s.get('count', 0) >= s['capacity']))
    def cap(s):  # 열려 있는 정원 회차는 화면에서 신청 수를 다시 받아 옴
        return f' data-cap="{s["capacity"]}"' if s.get('capacity') and not s.get('closed') else ''
    cards = ''.join(f'''<label class="sess{' full' if shut(s) else ''}"{cap(s)} style="--c:{s["color"]}" data-id="{s["id"]}" data-color="{s["color"]}" data-area="{s["area"]}"{contact(s)}>
    <input type="radio" name="session" value="{esc(s["value"])}"{' disabled' if shut(s) else ''}><span class="chip" style="background:{s["color"]}"></span>
    <span class="sn">{esc(c["tag"])} {s["id"]} · {s["area"]}</span><span class="sd">{s["date"]}{'<br>' + s['time'] if s.get('time') else ''}</span>''' + (f'<span class="sx">{s["note"]}</span>' if s.get('note') else '') + f'''
    <span class="sp">{s["place"]}</span><span class="sa">{s["address"]}</span>{seats(s)}</label>''' for s in c['sessions'])

    def box(n, sid):
        return (f'<div class="box" data-s="{sid}">' + '<h3>' + n['title'] + '</h3>' + (f'<p class="note">{n["note"]}</p>' if n.get('note') else '') +
                '<dl>' + ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in n['rows']) + '</dl></div>')
    notice = (box(c['notice'], 'default') if c.get('notice') else '') + ''.join(box(s['notice'], s['id']) for s in c['sessions'] if s.get('notice'))
    m = c.get('more')
    more = f'<p class="help"><a href="{esc(m["url"])}">{esc(m["text"])}</a></p>' if m else ''
    h = c['handle']
    ig = f'<a class="ig" href="https://www.instagram.com/{h}/" target="_blank" rel="noopener">@{h}</a>'
    hero = open(os.path.join(D, c['hero_svg']), encoding='utf-8').read().strip() if c.get('hero_svg') else ''
    V = {'FORM_ID': c['form_id'], 'ROOT': root, 'PAGE_TITLE': esc(c['page_title']), 'DESCRIPTION': esc(c['description']), 'BASE_BG': c['base_bg'], 'URL': c['url'],
         'TAG': esc(c['tag']), 'IG_LINK': ig, 'IG_LINK_JS': ig.replace("'", "\\'"), 'HANDLE': h, 'TITLE_HTML': c['title_html'],
         'SUBTITLE': esc(c['subtitle']), 'INTRO': esc(c['intro']), 'SESSION_QUESTION': esc(c.get('session_label', c['session_question'])),  # 화면 문구. session_question 은 시트 머리글이라 바꾸지 않음
        
         'HERO': hero, 'CARDS': cards, 'QS': ''.join(qhtml(i + 3, q) for i, q in enumerate(c['questions'])),
         'NOTICE': notice, 'MORE': more, 'DONE_HTML': c['done_html'], 'YEAR': str(c['year']), 'OWNER': esc(c['owner']), 'EMAIL': c['email']}
    t = open(os.path.join(D, 'template.html'), encoding='utf-8').read()
    t = re.sub(r'\{\{([A-Z_]+)\}\}', lambda m: V[m.group(1)], t)
    t = '\n'.join(l.strip() for l in t.split('\n') if l.strip()) + '\n'
    open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8').write(t)
    return len(t)

def columns(c):
    cols = [('session', c['session_question']), ('name', '이름'), ('insta', '인스타그램 아이디')]
    for q in c['questions']:
        if q['type'] == 'grid': cols += [(f'plan_{r}', f'{q["title"]} [{r}]') for r in q['rows']]
        else: cols.append((q['key'], q['title']))
    return cols

js = lambda s: "'" + str(s).replace('\\', '\\\\').replace("'", "\\'") + "'"
main = json.load(open(os.path.join(D, 'survey.json'), encoding='utf-8'))
configs = [(main, D, '')] + [(json.load(open(p, encoding='utf-8')), os.path.dirname(p), '../') for p in sorted(glob.glob(os.path.join(D, '*', 'survey.json')))]
limits = {}  # 회차 값 → 정원(끝난 회차는 0). Apps Script 가 이 수를 넘는 신청을 받지 않음
for c, _, _ in configs:
    for s in c['sessions']:
        if s.get('closed'): limits[s['value']] = 0
        elif s.get('capacity'): limits[s['value']] = s['capacity']
forms, merged = [], {}  # form_id 가 같은 폼은 같은 탭에 쌓이므로 열을 합침
for c, outdir, root in configs:
    print(os.path.relpath(outdir, D) + '/index.html', build(c, outdir, root), 'bytes')
    tab, cols = merged.setdefault(c['form_id'], (c['sheet_tab'], []))
    if tab != c['sheet_tab']: raise SystemExit('form_id 가 같으면 sheet_tab 도 같아야 해요.')
    cols += [x for x in columns(c) if x[0] not in [k for k, _ in cols]]
for fid, (tab, cols) in merged.items():
    forms.append(f"  {js(fid)}: {{ tab: {js(tab)}, cols: [\n" + ',\n'.join(f'    [{js(k)}, {js(v)}]' for k, v in cols) + '\n  ] }')
p = os.path.join(D, 'apps-script', 'Code.gs'); g = open(p, encoding='utf-8').read()
g = re.sub(r"var SHEET_ID = '.*?';", f"var SHEET_ID = '{main['sheet_id']}';", g)
g = re.sub(r'var LIMITS = \{.*?\n\};', lambda m: 'var LIMITS = {\n' + ',\n'.join(f'  {js(k)}: {v}' for k, v in limits.items()) + '\n};', g, flags=re.S)
g = re.sub(r'var FORMS = \{.*?\n\};', lambda m: 'var FORMS = {\n' + ',\n'.join(forms) + '\n};', g, flags=re.S)
open(p, 'w', encoding='utf-8').write(g)
print('Code.gs 폼', len(forms), '개')
