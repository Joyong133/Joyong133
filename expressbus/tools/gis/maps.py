"""usage: maps.py <app/data>   small route outlines (km, EPSG:5179) + towns for the tablet map"""
import sys, json, struct, zstandard, numpy as np
D = sys.argv[1]; o = {}; T = {'busan': '여주 충주 상주 영천 경주', 'gangneung': '여주 원주 평창', 'gwangju': '천안 정안 논산 익산 전주 정읍', 'daegu': '여주 충주 상주 구미'}
for r in T:
    b = open(f'{D}/{r}.rte', 'rb').read(); rn, zn = struct.unpack('<II', b[:8]); w = zstandard.ZstdDecompressor().decompress(b[8:8 + zn], rn); _, n, ds, x0, y0 = struct.unpack('<IIfdd', w[:28]); p = 28
    def dd(p): q = np.frombuffer(w, np.uint8, n * 4, p).reshape(4, n).astype(np.uint32); v = (q[0] | q[1] << 8 | q[2] << 16 | q[3] << 24).astype(np.int32).astype(np.int64); return np.cumsum(np.cumsum(v)) * 1e-4
    x = (x0 + dd(p)) / 1e3; y = (y0 + dd(p + 4 * n)) / 1e3; k = np.linspace(0, n - 1, 200).astype(int); ev = json.load(open(f'{D}/{r}.json'))['events']; c = []
    for t in T[r].split():
        e = [q for q in ev if q['type'] != 'rest' and (q['name'].startswith(t) or q['name'].startswith('북' + t))]
        if e: c.append([t, round(float(x[e[0]['i']]), 2), round(float(y[e[0]['i']]), 2)])
    o[r] = dict(p=[round(float(v), 2) for q in zip(x[k], y[k]) for v in q], c=c); print(r, n, c, x[0], y[0])
json.dump(o, open(f'{D}/maps.json', 'w'), ensure_ascii=False, separators=(',', ':'))
