"""usage: signs.py <app/data dir> <font dir> <app/tex>   Korean expressway sign atlases (one per route) + common signs
atlas 2048x4096: cells 512x224 (4 columns), last 64 px row = distance tabs.  json: data/<route>_signs.json"""
import sys, json, re
from PIL import Image, ImageDraw, ImageFont
D, F, O = sys.argv[1:4]; EB = F + '/NanumGothic-ExtraBold.ttf'; SS = 2; G = (0, 92, 58); W = (244, 246, 244); BL = (16, 74, 150); BR = (120, 72, 30)
ft = {}
def font(z, f=EB):
    k = (int(z * SS), f); ft[k] = ft.get(k) or ImageFont.truetype(f, k[0]); return ft[k]
ROM = {'ㄱ': 'g'}
CHO = 'g kk n d tt r m b pp s ss  j jj ch k t p h'.split(' '); JUNG = 'a ae ya yae eo e yeo ye o wa wae oe yo u wo we wi yu eu ui i'.split(' '); JONG = ['', 'k', 'k', 'k', 'n', 'n', 'n', 't', 'l', 'k', 'm', 'l', 'l', 'l', 'p', 'l', 'm', 'p', 'p', 't', 't', 'ng', 't', 't', 'k', 't', 'p', 't']
FIX = {'판교': 'Pangyo', '신갈': 'Singal', '수원신갈': 'Suwon·Singal', '대왕판교': 'Daewang Pangyo', '북대구': 'Bukdaegu', '북구미': 'Bukgumi', '남구미': 'Namgumi', '북상주': 'Buksangju', '북충주': 'Bukchungju', '서울': 'Seoul', '부산': 'Busan', '대전': 'Daejeon', '강릉': 'Gangneung', '광주': 'Gwangju', '대구': 'Daegu', '동대구': 'Dongdaegu', '천안': 'Cheonan', '원주': 'Wonju', '경주': 'Gyeongju', '서울주': 'Seo-Ulju', '서울만남의광장': 'Seoul Mannam'}
def rom(s):
    if s in FIX: return FIX[s]
    syl = []
    for c in s:
        k = ord(c) - 0xAC00
        syl.append((k // 588, k // 28 % 21, k % 28) if 0 <= k < 11172 else c)
    o = ''
    for i, q in enumerate(syl):
        if isinstance(q, str): o += q; continue
        a, b, c = q; pv = syl[i - 1][2] if i and not isinstance(syl[i - 1], str) else -1; nx = syl[i + 1] if i + 1 < len(syl) and not isinstance(syl[i + 1], str) else None
        h = CHO[a]
        if a == 5 and pv in (4, 21, 16): h = 'n'                      # nasalised rieul
        if a == 5 and pv == 8: h = 'l'
        t = JONG[c]
        if nx and nx[0] == 11 and c: t = {1: 'g', 4: 'n', 7: 'd', 8: 'r', 16: 'm', 17: 'b', 19: 's', 21: 'ng', 22: 'j', 23: 'ch'}.get(c, t)
        elif nx and nx[0] in (2, 6) and t in ('k', 't', 'p'): t = {'k': 'ng', 't': 'n', 'p': 'm'}[t]
        elif nx and nx[0] == 5 and c == 4: t = 'l'; 
        o += h + JUNG[b] + t
    return o[:1].upper() + o[1:]
def board(bg, w=512, h=224):
    im = Image.new('RGB', (w * SS, h * SS), bg); d = ImageDraw.Draw(im); m = 7 * SS; d.rounded_rectangle((m, m, w * SS - m, h * SS - m), 16 * SS, outline=W, width=4 * SS); return im, d
def fit(d, s, z, mw, f=EB):
    while z > 14 and d.textlength(s, font(z, f)) > mw * SS: z -= 2
    return font(z, f)
def txt(d, x, y, s, z, mw=470, a='lm', c=W): f = fit(d, s, z, mw); d.text((x * SS, y * SS), s, font=f, fill=c, anchor=a)
def arrow(d, x, y, r, ang='ur', c=W):
    import math; a = {'ur': -45, 'u': -90, 'r': 0}[ang]; R = lambda px, py: ((x + px * math.cos(math.radians(a)) - py * math.sin(math.radians(a))) * SS, (y + px * math.sin(math.radians(a)) + py * math.cos(math.radians(a))) * SS)
    d.polygon([R(-r, -r * .2), R(r * .25, -r * .2), R(r * .25, -r * .62), R(r, 0), R(r * .25, r * .62), R(r * .25, r * .2), R(-r, r * .2)], fill=c)
def exit_sign(n, no):
    im, d = board(G); b = re.sub('(IC|TG)$', '', n); d.rounded_rectangle((26 * SS, 24 * SS, 150 * SS, 66 * SS), 8 * SS, fill=W); txt(d, 88, 46, '출구 %d' % no, 27, 112, 'mm', G); txt(d, 30, 116, b, 76, 370); txt(d, 32, 180, rom(b), 38, 370); arrow(d, 446, 118, 46); return im
def jc_sign(n, no, rd, to):
    im, d = board(G); txt(d, 30, 50, to, 54, 350); txt(d, 32, 92, ' '.join(rom(x) for x in to.split()), 24, 350); d.line((26 * SS, 114 * SS, 380 * SS, 114 * SS), fill=W, width=2 * SS); txt(d, 30, 152, n.replace('JC', '분기점'), 48, 350); txt(d, 32, 194, rom(n.replace('JC', '')) + ' Junction', 24, 350); arrow(d, 446, 118, 46); return im
def rest_sign(n):
    im, d = board(G); b = n.replace('휴게소', ''); txt(d, 30, 62, b, 56, 440); txt(d, 30, 116, '휴게소', 42); txt(d, 170, 118, 'Service Area', 30); x = 34
    for k in ('P', '식사', '주유', 'LPG', 'EV'):
        d.rounded_rectangle((x * SS, 146 * SS, (x + 78) * SS, 200 * SS), 8 * SS, fill=W); txt(d, x + 39, 174, k, 34 if k == 'P' else 25, 70, 'mm', BL); x += 88
    return im
def guide(rows):
    im, d = board(G); y = 46
    for a, k in rows: txt(d, 30, y, a, 44, 220); txt(d, 262, y + 3, rom(a), 22, 88); txt(d, 484, y, '%d km' % k, 38, 130, 'rm'); y += 66
    return im
BIG = {'busan': [('여주', None), ('충주', None), ('상주', None), ('영천', None), ('경주', None), ('부산', 1)], 'gangneung': [('여주', None), ('원주', None), ('평창', None), ('강릉', 1)], 'gwangju': [('천안', None), ('공주', None), ('논산', None), ('익산', None), ('전주', None), ('정읍', None), ('광주', 1)], 'daegu': [('여주', None), ('충주', None), ('상주', None), ('구미', None), ('대구', 1)]}
JCTO = {'금토JC': '성남 인천', '신갈JC': '수원 인천', '호법JC': '대전 하남', '여주JC': '원주 강릉', '만종JC': '춘천 대구', '낙동JC': '당진 영덕', '김천JC': '김천 창원', '영천JC': '대구 포항', '천안JC': '대전 부산', '논산JC': '대전 회덕', '익산JC': '장수 포항', '강릉JC': '삼척 속초', '금호JC': '춘천 창원', '칠곡JC': '안동 춘천'}
for r in ('busan', 'gangneung', 'gwangju', 'daegu'):
    j = json.load(open(f'{D}/{r}.json')); L = j['len']; at = Image.new('RGB', (2048, 4096), G); out = []; k = 0; no = 0
    def put(im, s, kind, name):
        global k
        if k >= 72: return
        at.paste(im.resize((512, 224), Image.LANCZOS), (k % 4 * 512, k // 4 * 224)); out.append(dict(c=k, s=int(s), k=kind, n=name)); k += 1
    for e in j['events']:
        n = e['name']; no += e['type'] != 'rest'; put(rest_sign(n) if e['type'] == 'rest' else (jc_sign(n, no, '', JCTO.get(n, n.replace('JC', ''))) if e['type'] == 'jc' else exit_sign(n, no)), e['i'] * 4, e['type'], n)
    ics = [(e['i'] * 4, re.sub('(IC|JC)$', '', e['name'])) for e in j['events'] if e['type'] != 'rest' and len(re.sub('(IC|JC)$', '', e['name'])) < 5]; s = 26000.; big = []
    for nm, m in BIG[r]:
        c = [a for a, b in ics if b.endswith(nm) or b.startswith(nm)]; big.append((L if m else (c[0] if c else None), nm))
    big = [b for b in big if b[0]]
    while s < L - 14000 and k < 72:
        a = [q for q in ics if q[0] > s + 4000]; b = [q for q in big if q[0] > s + 9000]; rows = []
        if a: rows.append(a[0])
        for q in b[:-1][:1] + b[-1:]:
            if q[1] not in [x[1] for x in rows]: rows.append(q)
        put(guide([(q[1], round((q[0] - s) / 1000)) for q in rows[:3]]), s, 'guide', ''); s += max(17000., L / 16)
    t = Image.new('RGB', (2048 * SS, 64 * SS), G); d = ImageDraw.Draw(t)
    for i, q in enumerate(('2 km', '1 km', '500 m', '출구 EXIT', '전방 2 km', '', '', '')): d.rectangle((i * 256 * SS, 0, i * 256 * SS + 256 * SS, 64 * SS), fill=(238, 196, 0) if i == 3 else G); txt(d, i * 256 + 128, 34, q, 46, 230, 'mm', (15, 15, 15) if i == 3 else W)
    at.paste(t.resize((2048, 64), Image.LANCZOS), (0, 4032)); at.save(f'{O}/signs_{r}.png'); json.dump(out, open(f'{D}/{r}_signs.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(r, k, 'cells')
# common: 1024x512: speed 110/100/80/60, bus lane, tunnel headlights, distance check, school etc.
cm = Image.new('RGBA', (1024 * SS, 512 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(cm); R = (196, 24, 30)
for i, v in enumerate((110, 100, 80, 60)): x = i * 256 + 128; d.ellipse(((x - 122) * SS, 6 * SS, (x + 122) * SS, 250 * SS), fill=R); d.ellipse(((x - 92) * SS, 36 * SS, (x + 92) * SS, 220 * SS), fill=(245, 245, 242)); txt(d, x, 130, str(v), 106 if v < 100 else 92, 170, 'mm', (18, 18, 18))
def pn(i, c, ls, tc=W):
    x = i * 256; d.rounded_rectangle(((x + 6) * SS, 262 * SS, (x + 250) * SS, 506 * SS), 18 * SS, fill=c); d.rounded_rectangle(((x + 14) * SS, 270 * SS, (x + 242) * SS, 498 * SS), 12 * SS, outline=tc, width=5 * SS)
    for q, (s, z) in enumerate(ls): txt(d, x + 128, 262 + 244 * (q + 1) / (len(ls) + 1), s, z, 210, 'mm', tc)
pn(0, BL, [('버스', 66), ('전용차로', 50)]); pn(1, (242, 196, 10), [('안전거리', 50), ('확보', 66)], (20, 20, 20)); pn(2, (242, 196, 10), [('터널', 66), ('라이트 켬', 46)], (20, 20, 20)); pn(3, G, [('졸음쉼터', 50), ('1 km', 60)])
cm.resize((1024, 512), Image.LANCZOS).save(f'{O}/signs_common.png')
