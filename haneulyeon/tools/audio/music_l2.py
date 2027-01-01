"""하늘연: the music of the second land, 영등섬 - sea shells, stone chimes, wooden bars and the songs of the diving women.
All tunes are our own.  The cradle song (themes.py) is hidden in most of them and comes out in the open at the end."""
from score import *
from themes import *


def slow(notes, at, k):
    """the same tune, every step k times as long"""
    return [(at + t * k, d * k, p, v) for t, d, p, v in notes]


def slow_c(chords, at, k):
    return [(at + t * k, d * k, to, b) for t, d, to, b in chords]


def down(notes, n=12, g=0.8):
    return [(t, d, p - n, v * g) for t, d, p, v in notes]


def port():
    """물마을: a swinging twelve, a caller and the women who answer"""
    s = Song(282, 34 * 12, 4.0)
    for k, d, w, p in [("mar", -20.5, .24, .62), ("bip", -21, .22, .36), ("flute", -19, .28, .48), ("fid", -19.5, .28, .6), ("cho", -21, .36, .5), ("bass", -23, .14, .5), ("str", -26, .4, .5), ("stone", -28, .42, .68), ("jang", -23, .2, .46), ("shake", -33, .2, .64), ("wash", -35, .3, .5), ("gong", -33, .4, .44)]: s.ch(k, d, w, p)
    A = "G5:2 E5:1 D5:2 C5:1 D5:3 E5:3 | G5:2 A5:1 G5:2 E5:1 D5:6 | C5:2 D5:1 E5:2 G5:1 A5:3 G5:3 | E5:2 D5:1 C5:2 A4:1 G4:6 | G5:2 E5:1 D5:2 C5:1 D5:3 G5:3 | A5:2 C6:1 A5:2 G5:1 E5:6 | D5:2 E5:1 G5:2 E5:1 D5:3 C5:3 | A4:2 C5:1 D5:2 A4:1 C5:6"
    AC = "C:12 Am7:6 G:6 F:6 C/E:6 Dm7:6 G:6 C:12 F:6 Am7:6 Dm7:6 G7sus4:6 F:6 C:6"
    CALL = "E5:3 G5:2 A5:1 C6:6 | -:12 | C6:3 A5:2 G5:1 A5:6 | -:12 | E5:3 G5:2 A5:1 C6:3 D6:3 | -:12 | G5:3 A5:2 G5:1 E5:3 D5:3 | -:12"
    ANS = "-:12 | A4:2 G4:1 E4:3 D4:6 | -:12 | G4:2 E4:1 D4:3 E4:6 | -:12 | C5:2 A4:1 G4:3 A4:6 | -:12 | C4:2 D4:1 A3:3 C4:6"
    BC = "Am7:12 C:6 G:6 F:12 C:6 Am7:6 Am7:6 F:6 F/C:6 Dm7:6 C/E:6 Am7:3 G:3 F:3 G:3 C:6"
    i = prog("C:12 F/C:6 G/C:6"); a = prog(AC, 24); b = prog(BC, 120); a2 = prog(AC, 216); c = prog(CRADLE_C, 312); b2 = prog("C/E:6 Am7:3 G:3 F:3 G:3 C:6 F:6 C/E:6 Dm7:6 G:6", 360); al = i + a + b + a2 + c + b2
    m = mel(A, 24, .72); q = mel(CALL, 120, .76); r = mel(ANS, 120, .8); cr = mel(CRADLE, 312, .7)
    for n, h in ((m, a), (q, b), (r, b), (cr, c)): clash("port", n, h, 2)
    s.notes("bip", bipa, m); s.line("flute", danso, mel(A[:A.index("| G5:2 E5:1 D5:2 C5:1 D5:3 G5:3")], 24, .42), seed=3); s.line("flute", daegeum, mel(A[A.index("G5:2 E5:1 D5:2 C5:1 D5:3 G5:3"):], 72, .62), seed=4)
    for k in range(4): s.line("fid", haegeum, [n for n in q if 120 + 24 * k <= n[0] < 144 + 24 * k], seed=5 + k, vib=32)
    V = dict(vow="o", a=.07, r=.22); s.notes("cho", choir, r, **V); s.notes("cho", choir, [(t, d, p + 12, v * .6) for t, d, p, v in r], vow="a", a=.08, r=.22); s.line("flute", daegeum, [(t, d, p + 12, v * .6) for t, d, p, v in r], seed=9)
    s.line("flute", daegeum, mel(A, 216, .78), seed=10); s.notes("mar", marimba, mel(A, 216, .55)); s.line("fid", haegeum, mel("E5:12 | C5:6 B4:6 | A4:6 C5:6 | A4:6 D5:6 | E5:6 G4:6 | C5:6 C5:6 | A4:6 F5:6 | F5:6 E5:6", 216, .44), seed=11, vib=26)
    s.notes("mar", marimba, [(t, d, p + 12, v * .9) for t, d, p, v in cr]); s.line("flute", danso, [(t, d, p + 12, v * .55) for t, d, p, v in cr], seed=12); s.notes("bip", bipa, down(cr, 0, .6))
    q2 = mel("G5:3 A5:2 G5:1 E5:3 D5:3 | -:12 | C6:3 A5:2 G5:1 A5:3 C6:3 | D6:6 B5:6", 360, .78); s.line("fid", haegeum, q2, seed=13, vib=32); r2 = mel("-:12 | C4:2 D4:1 A3:3 C4:6 | -:12 | -:6 D4:2 E4:1 G4:3", 360, .8); s.notes("cho", choir, r2, **V); s.notes("cho", choir, [(t, d, p + 12, v * .6) for t, d, p, v in r2], vow="a", a=.08, r=.22)
    s.arp("mar", marimba, i + a + b, [0, None, 3, 2, None, 4, 3, None, 5, 4, None, 2], 1, 52, .44, accent=[1.2, 1, .8, 1, 1, .8]); s.arp("mar", marimba, c + b2, [0, None, 3, 2, None, 4], 1, 48, .36); s.arp("bip", bipa, b + a2, [0, None, 2, 3, None, 2], 1, 48, .44)
    s.bass("bass", pizz, al, [(0, 3, 0), (3, 2, 7), (5, 1, 7), (6, 3, 0), (9, 2, 7), (11, 1, 12)], 36, .8); s.pad("str", strings, b + a2 + c + b2, 4, 52, 70, .4, a=.35, r=.7)
    s.notes("stone", stone, mel("-:9 G6:3 | -:12 | -:9 E6:3 | -:6 D6:3 G6:3", 24, .5) + mel("-:9 C6:3 | -:12 | -:12 | -:6 G6:3 C7:3", 72, .5) + mel("-:6 G6:6 | -:6 D6:6 | -:6 G6:6 | -:6 C7:6", 312, .5))
    s.beat("jang", [(kung, "x..x..x..x.."), (deok, "x.g..rx.g.x.")], 24, 8, 1, g=.8); s.beat("jang", [(kung, "x..x..x..x.."), (deok, "x.g..rx.gx.r")], 120, 16, 1); s.beat("jang", [(kung, "x.....x....."), (deok, "..o..o..o..o")], 312, 4, 1, g=.7); s.beat("jang", [(kung, "x..x..x..x.."), (deok, "x.g..rx.gx.r")], 360, 4, 1)
    s.beat("shake", [(shaker, "o.xo.xo.xo.x")], 0, 34, 1); s.beat("gong", [(lambda v: gong(48, 4, v), "o" + "." * 47)], 24, 8, 1)
    for t in range(0, 34 * 12, 48): s.put("wash", wash(5.5, .8, 3 + t), t, loose=0)
    return s.mix(-17.5, 1.9)


def waves():
    """over the inner sea: wooden bars like light on the water, and the theme of the whole tale carried by the horns"""
    s = Song(108, 48 * 4, 4.5)
    for k, d, w, p in [("mar", -21, .3, .6), ("pf", -23.5, .3, .42), ("flute", -18.5, .32, .48), ("fid", -19.5, .32, .58), ("str", -22.5, .4, .5), ("bass", -23.5, .16, .5), ("brass", -20.5, .32, .44), ("harp", -26, .38, .68), ("gay", -23, .28, .34), ("stone", -27, .45, .66), ("drum", -25, .25, .5), ("shake", -33, .2, .62), ("wash", -32, .35, .5), ("cym", -31, .4, .5), ("cho", -28, .5, .5)]: s.ch(k, d, w, p)
    A = "E5:1.5 A5:.5 B5:2 | C#6:1.5 B5:.5 A5:1 F#5:1 | E5:3 C#5:1 | B4:4 | E5:1.5 A5:.5 B5:2 | C#6:1 E6:1.5 C#6:.5 B5:1 | A5:1 B5:.5 F#5:1.5 A5:1 | E5:4"; AC = "A:4 F#m7:4 A/C#:4 E:4 Dmaj7:4 A/C#:4 Bm7:4 E7sus4:4"
    B = "F#5:1 A5:.5 C#6:1.5 B5:1 | G#5:1.5 F#5:.5 E5:2 | F#5:1 A5:.5 B5:1.5 A5:1 | B5:4 | D6:1.5 C#6:.5 B5:1 A5:1 | C#6:1.5 B5:.5 A5:1 F#5:1 | E5:1 F#5:.5 A5:1.5 B5:1 | A5:4"; BC = "F#m7:4 C#m7:4 D:4 E:4 Bm7:4 F#m7:4 Dmaj7:2 E7sus4:2 A:4"
    T = "E5:1.5 F#5:.5 A5:2 | B5:3 A5:1 | C#6:1.5 B5:.5 A5:2 | F#5:4 | E5:1.5 F#5:.5 A5:2 | B5:2.5 C#6:.5 E6:1 | F#6:2 E6:1 C#6:1 | B5:4"; TC = "A:4 E/G#:4 F#m7:4 Dmaj7:4 A/C#:4 E/G#:4 Dmaj7:4 E:4"
    i = prog("A:4 Dmaj7:4 A:4 E7sus4:4"); a = prog(AC, 16); b = prog(BC, 48); a2 = prog(AC, 80); q = prog("F#m7:4 Dmaj7:4 A:4 E:4 F#m7:4 Dmaj7:4 Bm7:4 E7sus4:4", 112); t = prog(TC, 144); o = prog("Dmaj7:4 A/C#:4 Bm7:4 E7sus4:4", 176); al = i + a + b + a2 + q + t + o
    ma, mb, mt = mel(A, 16, .7), mel(B, 48, .74), mel(T, 144, .88)
    for n, h in ((ma, a), (mb, b), (mt, t)): clash("waves", n, h, 1)
    W = [0, 3, 2, 4, 3, 5, 4, 3, 2, 4, 3, 5, 4, 6, 5, 3]; s.arp("mar", marimba, i + a + b + a2, W, .25, 52, .42, accent=[1.25, .8, .9, .8]); s.arp("mar", marimba, q, [0, None, 2, None, 4, None, 3, None], .25, 57, .32); s.arp("mar", marimba, t + o, W, .25, 57, .44, accent=[1.25, .8, .9, .8])
    s.line("flute", daegeum, ma, seed=21); s.line("fid", haegeum, mb, seed=22, vib=30); s.line("flute", daegeum, mel(A, 80, .8), seed=23); s.line("fid", haegeum, mel("C#5:4 | A4:4 | C#5:4 | G#4:4 | F#5:4 | E5:4 | D5:4 | D5:2 B4:2", 80, .5), seed=24, vib=26)
    s.notes("gay", gayageum, mel("-:2 E5:.5 F#5:.5 A5:1 | -:4 | -:2 E5:.5 C#5:.5 B4:1 | -:4 | -:2 A5:.5 C#6:.5 B5:1 | -:4 | -:2 D6:.5 C#6:.5 B5:1 | -:4", 48, .6))
    s.notes("pf", piano, mel("C#6:1.5 B5:.5 A5:2 | F#5:3 E5:1 | A5:1.5 B5:.5 C#6:2 | B5:4 | A5:1.5 G#5:.5 F#5:2 | A5:3 C#6:1 | D6:2 C#6:1 B5:1 | A5:2 B5:2", 112, .5)); s.arp("pf", piano, q, [0, 2, 3, 4, 3, 2, 3, 2], .5, 45, .34); s.arp("pf", piano, a + b + a2, [0, None, 3, None, 4, None, 3, None], .5, 45, .34)
    s.notes("stone", stone, mel("E6:4 | F#6:4 | C#6:4 | B5:4 | E6:4 | F#6:4 | D6:4 | E6:4", 112, .5)); s.line("flute", danso, mel("-:4 | -:4 | E6:2 C#6:2 | B5:4 | -:4 | -:4 | F#6:2 D6:2 | E6:4", 112, .36), seed=25)
    s.line("brass", horn, down(mt, 12, .92), seed=26, voices=4); s.line("flute", daegeum, mt, seed=27); s.line("fid", haegeum, mt, seed=28, vib=30); s.line("brass", horn, mel("C#4:4 | B3:4 | A3:4 | A3:2 D4:2 | E4:4 | E4:2 G#4:2 | A4:4 | G#4:4", 144, .6), seed=29); s.pad("cho", choir, t, 4, 57, 76, .5, vow="a", a=.3, r=.8)
    s.line("flute", daegeum, mel("F#5:1.5 E5:.5 C#5:2 | E5:4 | D5:1.5 E5:.5 F#5:2 | E5:4", 176, .5), seed=30)
    s.pad("str", strings, b, 4, 52, 73, .46, a=.5, r=.9); s.pad("str", strings, a2, 4, 52, 74, .52, a=.4, r=.9); s.pad("str", strings, q, 4, 50, 69, .32, a=1.0, r=1.4, bright=.85); s.pad("str", strings, t, 5, 50, 78, .7, a=.25, r=.8, bright=1.1); s.pad("str", strings, o, 4, 50, 72, .42, a=.5, r=1.2)
    s.bass("bass", cello, b + a2 + q + t + o, [(0, 4, 0)], 33, .55, line=True); s.bass("bass", pizz, a + b + a2, [(0, 1, 0), (1.5, .5, 7), (2, 1, 12), (3.5, .5, 7)], 33, .55); s.bass("bass", pizz, t, [(0, 1, 0), (1.5, .5, 7), (2, 1, 12), (3, 1, 7)], 33, .7); s.arp("harp", harp, t, [0, 1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 3, 2, 1], .25, 57, .4)
    s.beat("shake", [(shaker, "o.xoo.xo")], 16, 24, .5); s.beat("drum", [(kung, "x..x..x."), (deok, "..o...o.")], 48, 16, .5, g=.8); s.beat("shake", [(shaker, "o.xoo.xo")], 144, 12, .5); s.beat("drum", [(daego, "X.....x....."[:8] + "x.....x."), (kung, "x..x..x.x..x..xx"), (deok, "..o.x.o...o.x.og")], 144, 4, .5)
    for k in (0, 32, 64, 96, 112, 128, 160, 176): s.put("wash", wash(6.5, .8, 50 + k), k, loose=0)
    for k in (80, 144): s.put("cym", cymbal(3, .8), k); s.put("cym", cymbal(2.4, .8, True), k - 2.4 / s.spb)
    return s.mix(-17.5, 2.5)


def camellia():
    """동백숲: stone chimes and a low breath; red flowers on white sand, nobody speaks loudly here"""
    s = Song(63, 32 * 3)
    for k, d, w, p in [("stone", -22, .48, .62), ("flute", -19.5, .44, .48), ("fid", -21, .42, .58), ("harp", -24.5, .42, .36), ("str", -24, .5, .5), ("cho", -27, .55, .5), ("bass", -26, .3, .5), ("gong", -33, .55, .46), ("gay", -23, .36, .34)]: s.ch(k, d, w, p)
    A = "B4:2 D5:1 | E5:3 | G5:1.5 F#5:.5 D5:1 | E5:3 | A4:1 B4:1 D5:1 | E5:1.5 D5:.5 B4:1 | A4:2 G4:1 | B4:3"; AC = "Em:3 Cmaj7:3 G:3 Em7:3 Am7:3 Em/G:3 Am7:3 Bm7:3"
    B = "E5:2 G5:1 | B5:3 | A5:1.5 G5:.5 E5:1 | G5:3 | F#5:1 E5:1 D5:1 | E5:1.5 G5:.5 E5:1 | D5:1 B4:1 A4:1 | E4:3"; BC = "Am7:3 Em:3 D:3 Cmaj7:3 Bm7:3 Cmaj7:3 G/D:3 Em:3"
    i = prog("Em:3 Cmaj7:3 Em:3 Cmaj7:3"); a = prog(AC, 12); b = prog(BC, 36); a2 = prog(AC, 60); o = prog("Em:3 Cmaj7:3 Am7:3 Bm7:3", 84); al = i + a + b + a2 + o; ma, mb = mel(A, 12, .58), mel(B, 36, .66); clash("camellia", ma, a); clash("camellia", mb, b)
    s.notes("stone", stone, mel("E5:1 B5:1 D6:1 | E6:3 | G5:1 B5:1 D6:1 | B5:3", 0, .62)); s.line("flute", daegeum, ma, seed=31, air=1.7, vib=36); s.line("fid", haegeum, mb, seed=32, vib=34); s.notes("gay", gayageum, mel(A, 60, .62)); s.line("flute", danso, mel(A, 60, .42, 12), seed=33)
    s.line("fid", haegeum, mel("G4:3 | G4:3 | B4:3 | G4:3 | E4:3 | G4:3 | E4:3 | F#4:3", 60, .4), seed=34, vib=30)
    s.notes("stone", stone, mel("-:2 B5:1 | -:3 | -:2 G5:1 | -:1 B5:1 E6:1 | -:3 | -:2 B5:1 | -:3 | -:1 D6:1 F#6:1", 12, .5) + mel("-:2 E6:1 | -:3 | -:3 | -:1 E6:1 G6:1 | -:3 | -:2 G6:1 | -:3 | -:1 E6:1 B6:1", 36, .5) + mel("B5:3 | G5:3 | D6:3 | B5:3 | E6:3 | B5:3 | C6:3 | D6:3", 60, .5) + mel("E5:1 B5:1 D6:1 | E6:3 | -:3 | -:3", 84, .55))
    s.arp("harp", harp, i + a + b, [0, 2, 3, 4, 3, 2], .5, 40, .42); s.arp("harp", harp, a2 + o, [0, 2, 4, 5, 4, 3], .5, 40, .46); s.pad("str", strings, a + b, 4, 47, 67, .3, a=1.0, r=1.6, bright=.8); s.pad("str", strings, a2 + o, 4, 50, 71, .38, a=.9, r=1.5, bright=.85)
    s.pad("cho", choir, b + a2, 4, 52, 69, .44, vow="u", a=1.0, r=1.6); s.bass("bass", cello, a + b + a2 + o, [(0, 3, 0)], 40, .4, line=True); s.beat("gong", [(lambda v: gong(40, 6, v, .9, .8), "o" + "." * 23)], 0, 4, 1)
    return s.mix(-19, 3.2, 4700)


def ember():
    """불머리오름: a heart under the ground, a shell blown very far down, and a song somebody has forgotten"""
    s = Song(236, 30 * 12, 5.0)
    for k, d, w, p in [("con", -19, .46, .46), ("low", -20, .28, .5), ("geo", -21.5, .28, .38), ("fid", -19.5, .38, .58), ("str", -23.5, .46, .5), ("cho", -25, .5, .5), ("drum", -20.5, .32, .5), ("bell", -25.5, .58, .64), ("stone", -28, .5, .32), ("gong", -27, .5, .5), ("wood", -31, .34, .7)]: s.ch(k, d, w, p)
    A = "C4:9 G4:3 | G4:12 | F4:9 Eb4:3 | C4:12 | Eb4:9 F4:3 | G4:9 Bb4:3 | G4:6 F4:6 | G4:12"; AC = "Cm:12 Cm:12 Ab:12 Cm:12 Ab:12 Eb:12 Eb/G:6 Fm:6 Gsus4:6 G:6"
    B = "C5:6 Eb5:3 D5:3 | C5:9 Bb4:3 | Ab4:5 Bb4:1 C5:3 F5:3 | Eb5:12 | G5:5 F5:1 Eb5:3 F5:3 | Eb5:5 D5:1 C5:6 | D5:6 Eb5:3 D5:3 | G4:12"; BC = "Cm:12 Ab:12 Fm:12 Cm/Eb:12 Eb:12 Ab:12 G:12 G:12"
    i = prog("Cm:12 Cm:12"); a = prog(AC, 24); b = prog(BC, 120); c = prog(CRADLE_MC, 216); a2 = prog(AC, 264); al = i + a + b + c + a2; m, mb, cr = mel(A, 24, .66), mel(B, 120, .7), mel(CRADLE_M, 216, .5)
    for n, h in ((m, a), (mb, b), (cr, c)): clash("ember", n, h, 2)
    for k in range(4): s.line("con", conch, [n for n in m if 24 + 24 * k <= n[0] < 48 + 24 * k], seed=40 + k); s.line("con", conch, [n for n in mel(A, 264, .76) if 264 + 24 * k <= n[0] < 288 + 24 * k], seed=44 + k)
    s.line("fid", haegeum, mb, seed=48, vib=40); s.notes("bell", bell, [(t, d, p + 12, v) for t, d, p, v in cr], kind="glass"); s.pad("cho", choir, c, 4, 51, 68, .5, vow="u", a=.8, r=1.2); s.line("fid", haegeum, mel("Eb5:9 D5:3 | C5:12 | C5:9 Bb4:3 | G4:12 | C5:9 D5:3 | Eb5:12 | C5:6 Ab4:6 | C5:6 B4:6", 264, .5), seed=49, vib=36)
    P = [(0, 2, 0), (3, 2, 0), (5, 1, 12), (6, 2, 7), (9, 2, 0), (11, 1, 10)]; s.bass("geo", geomungo, i + a + b + a2, P, 36, .7); s.bass("low", spicc, b + a2, [(0, 1, 0), (2, 1, 0), (3, 1, 0), (5, 1, 0), (6, 1, 7), (8, 1, 0), (9, 1, 0), (11, 1, 0)], 36, .6); s.bass("low", cello, al, [(0, 12, 0)], 36, .5, line=True)
    s.pad("str", strings, a, 3, 48, 63, .3, a=1.6, r=2.0, bright=.7); s.pad("str", strings, b, 4, 48, 68, .44, a=.9, r=1.4, bright=.9); s.pad("str", strings, a2, 4, 48, 70, .52, a=.7, r=1.3)
    H = [(lambda v: daego(v, 44), "x.o.........")]; s.beat("drum", H, 0, 18, 1); s.beat("drum", [(lambda v: daego(v, 44), "x.o...o....."), (buk, "...o..x..o.o")], 120, 8, 1, g=.8); s.beat("drum", H, 216, 4, 1, g=.7); s.beat("drum", [(lambda v: daego(v, 44), "X.o...x....."), (buk, "...x.ox..x.o")], 264, 8, 1, g=.9)
    s.beat("wood", [(lambda v: wood(70, v), "...o.....o.."), (lambda v: wood(63, v), ".....o.....o")], 24, 16, 1); s.beat("wood", [(lambda v: wood(70, v), "...o.....o.."), (lambda v: wood(63, v), ".....o.....o")], 264, 8, 1); s.beat("gong", [(lambda v: gong(31, 7, v, 1.1, .8), "x" + "." * 47)], 0, 8, 1, g=.9)
    s.notes("stone", stone, mel("-:9 C5:3 | -:12 | -:9 Eb5:3 | -:12 | -:9 C5:3 | -:12 | -:12 | -:6 D5:6", 24, .6) + mel("-:9 G5:3 | -:12 | -:9 Eb5:3 | -:12 | -:9 C6:3 | -:12 | -:12 | -:6 D5:6", 264, .6))
    return s.mix(-18, 3.3, 4200)


def battle2():
    """a boat race in the breakers"""
    s = Song(424, 44 * 12, 3.0)
    for k, d, w, p in [("low", -20, .16, .5), ("mar", -23, .2, .64), ("fid", -18.5, .24, .58), ("con", -21, .34, .44), ("brass", -20, .26, .46), ("flute", -21, .28, .4), ("str", -23, .32, .5), ("cho", -23, .3, .5), ("buk", -19.5, .2, .5), ("jang", -22, .16, .44), ("kk", -30, .22, .66), ("geo", -23, .2, .36), ("cym", -31, .35, .5), ("wash", -33, .3, .5)]: s.ch(k, d, w, p)
    A = "E5:3* D5:2 E5:1 G5:3 E5:3 | A5:3 G5:2 E5:1 D5:6 | E5:3* G5:2 A5:1 B5:3 G5:3 | B5:12 | D6:3* B5:2 A5:1 B5:3 G5:3 | A5:3 G5:2 E5:1 G5:6 | E5:3 D5:2 B4:1 D5:3 F#5:3 | E5:12"; AC = "Em:12 Am7:6 D:6 Em7:6 G:6 Bm:12 G:12 Am7:6 C:6 G/D:6 Bm7:6 Em:12"
    B = "D5:6 G5:3 A5:3 | B5:6 A5:6 | G5:6 A5:3 B5:3 | D6:12 | C6:6 B5:3 A5:3 | B5:6 G5:6 | A5:3 G5:3 E5:3 G5:3 | F#5:12"; BC = "G:12 D:12 Em7:12 Bm:12 C:12 G/B:6 Em:6 Am7:12 B:12"
    i = prog("Em:12 Em:12 C:12 D:12"); a = prog(AC, 48); b = prog(BC, 144); k = prog("Em:12 D:12 C:12 B:12", 240); a2 = prog(AC, 288); b2 = prog(BC, 384); e = prog("C:12 D:12 Em:12 B7sus4:6 B:6", 480); al = i + a + b + k + a2 + b2 + e
    m, mb = mel(A, 48, .78), mel(B, 144, .8); clash("battle2", m, a, 3); clash("battle2", mb, b, 3)
    s.line("con", conch, mel("E4:6 B4:6 | B4:12 | E4:6 G4:6 | A4:12", 0, .85), seed=51); s.line("fid", haegeum, m, seed=52, vib=30); s.line("brass", horn, mb, seed=53, voices=4); s.line("flute", daegeum, [(t, d, p, v * .7) for t, d, p, v in mb], seed=54)
    C = "E4:3 E4:3 B3:3 E4:3 | F#4:3 F#4:3 D4:3 F#4:3 | G4:3 G4:3 E4:3 G4:3 | F#4:6 F#4:3 F#4:3"; ch = mel(C, 240, .9); s.notes("cho", choir, ch, vow="a", a=.03, r=.12); s.notes("cho", choir, down(ch), vow="o", a=.03, r=.12)
    s.line("fid", haegeum, mel(A, 288, .84), seed=55); s.line("flute", daegeum, mel(A, 288, .78), seed=56); s.line("brass", horn, mel("B4:6 G4:6 | C5:6 A4:6 | B4:6 D5:6 | F#4:6 B4:6 | G4:6 B4:6 | C5:6 E5:6 | D5:6 B4:6 | B4:12", 288, .66), seed=57)
    m3 = mel(B, 384, .88); s.line("brass", horn, m3, seed=58, voices=4, bright=1.15); s.line("fid", haegeum, m3, seed=59, vib=32); s.line("con", conch, mel("G4:12 | F#4:12 | E4:12 | F#4:12 | E4:12 | D4:6 E4:6 | E4:12 | D#4:12", 384, .7), seed=60); s.line("brass", horn, mel("E5:6 C5:6 | D5:6 F#5:6 | G5:6 E5:6 | E5:6 D#5:6", 480, .76), seed=61)
    s.arp("mar", marimba, k, [0, 2, 3, 4, 3, 2, 3, 4, 5, 6, 5, 4], 1, 52, .7); s.arp("mar", marimba, a + a2, [None, 3, 4, None, 3, 4, None, 4, 5, None, 4, 3], 1, 55, .42); s.arp("mar", marimba, b + b2, [0, 2, 3, 4, 3, 2, 0, 2, 3, 5, 3, 2], 1, 55, .42)
    PT = [(0, 1, 0), (1, 1, 0), (2, 1, 12), (3, 1, 0), (4, 1, 7), (5, 1, 0), (6, 1, 0), (7, 1, 0), (8, 1, 12), (9, 1, 10), (10, 1, 7), (11, 1, 5)]; s.bass("low", spicc, i + a + k + a2 + e, [(o, l, v if v != 5 else 7) for o, l, v in PT], 40 - 12, .8); s.bass("low", spicc, b + b2, [(x, 1, [0, 7, 12, 7][x % 4]) for x in range(12)], 28, .7); s.bass("low", spicc, a + b + a2 + b2, [(0, 1, 12), (3, 1, 19), (6, 1, 12), (9, 1, 19)], 28, .55)
    s.bass("geo", geomungo, i + a + k + a2, [(0, 3, 0), (3, 2, 12), (6, 3, 0), (9, 3, 7)], 28 + 12, .75); s.pad("str", strings, b + a2 + b2 + e, 4, 52, 74, .6, a=.14, r=.35, bright=1.2)
    J = [(kung, "X..x..x.xx.."), (deok, "X.ox.ox.x.xo")]; K = [(buk, "X..x.xX..x.x")]; s.beat("jang", J, 0, 44, 1); s.beat("buk", [(daego, "X.....x.....")], 0, 4, 1); s.beat("buk", K, 48, 16, 1); s.beat("buk", [(buk, "X.xX.xX.xX.x"), (daego, "X.....X.....")], 240, 4, 1); s.beat("buk", K, 288, 20, 1); s.beat("buk", [(daego, "X.....x.....")], 288, 20, 1, g=.8); s.beat("kk", [(kkwaenggwari, "X.ox.xX.xx.o")], 240, 24, 1)
    for t in (48, 144, 240, 288, 384, 480): s.put("cym", cymbal(2.6, .9), t); s.put("wash", wash(3.4, .9, t), t - 1.7 / s.spb, loose=0)
    s.put("cym", cymbal(1.6, .8, True), 288 - 1.6 / s.spb); s.put("cym", cymbal(1.6, .8, True), 384 - 1.6 / s.spb)
    return s.mix(-15.5, 1.7)


def boss2():
    """the stone grandfather: the steps of something enormous, and inside it the cradle song"""
    s = Song(138, 60 * 4, 5.0)
    for k, d, w, p in [("low", -19.5, .18, .5), ("brass", -17.5, .3, .48), ("con", -20.5, .4, .42), ("cho", -20.5, .42, .5), ("buk", -17.5, .24, .5), ("jang", -25, .16, .42), ("str", -21.5, .34, .5), ("fid", -18.5, .34, .58), ("gong", -25, .42, .5), ("cym", -30, .36, .5), ("kk", -31, .22, .66), ("stone", -24, .4, .64), ("pf", -26, .3, .5)]: s.ch(k, d, w, p)
    A = "C4:3* Eb4:1 | G4:4 | F4:2 Eb4:1 D4:1 | Eb4:4 | Ab4:3* G4:1 | F4:2 G4:2 | Bb4:3 Ab4:1 | G4:4 | C5:3* Bb4:1 | Ab4:2 G4:2 | F4:3 Ab4:1 | Bb4:4 | C5:2 D5:2 | Eb5:3 D5:1 | C5:2 Bb4:1 G4:1 | C5:4"; AC = "Cm:4 Cm/Eb:4 Bb/D:4 Ab:4 Fm:4 Bb:2 Eb:2 Ab:4 Gsus4:2 G:2 Cm:4 Ab:2 Eb/G:2 Fm:4 Bb:4 Ab:2 Bb:2 Cm:4 Ab:2 Gm:2 Cm:4"
    i = prog("Cm:4 Cm:4 Ab:4 G:4"); a = prog(AC, 16); k3 = 2 / 3; b = slow_c(prog(CRADLE_MC), 80, k3); b2 = slow_c(prog(CRADLE_MC), 112, k3); k = prog("Ab:4 Bb:4 Cm:4 D:4 Ab:4 Bb:4 G:8", 144); a2 = prog(AC, 176); al = i + a + b + b2 + k + a2
    m, cr, cr2 = mel(A, 16, .82), slow(mel(CRADLE_M, 0, .62), 80, k3), slow(mel(CRADLE_M, 0, .8), 112, k3); clash("boss2", m, a, 2); clash("boss2", cr, b, 2)
    s.line("con", conch, mel("C4:4 | G4:4 | Ab4:4 | G4:4", 0, .9), seed=71); s.line("brass", horn, m, seed=72, voices=4); s.line("brass", horn, down(m, 12, .85), seed=73); s.line("con", conch, mel("C4:4 | Eb4:4 | D4:4 | C4:4 | C4:4 | Bb3:2 Eb4:2 | C4:4 | D4:4 | C4:4 | C4:2 Bb3:2 | C4:4 | D4:4 | Eb4:2 D4:2 | G4:4 | Eb4:2 D4:2 | C4:4", 16, .6), seed=74)
    s.line("fid", haegeum, cr, seed=75, vib=44); s.notes("stone", stone, [(t, d, p + 12, v * .9) for t, d, p, v in cr]); s.pad("cho", choir, b, 4, 51, 70, .5, vow="u", a=.5, r=.9); s.line("fid", haegeum, [(t, d, p + 12, v) for t, d, p, v in cr2], seed=76, vib=44); s.line("brass", horn, cr2, seed=77, voices=4); s.pad("cho", choir, b2, 5, 51, 75, .74, vow="a", a=.25, r=.7); s.notes("stone", stone, [(t, d, p + 12, v * .7) for t, d, p, v in cr2])
    mk = mel("Ab4:3 C5:1 | D5:3 F5:1 | Eb5:3 G5:1 | F#5:4 | Ab5:3 G5:1 | F5:2 D5:2 | G5:4 | B5:4", 144, .84); clash("boss2", mk, k, 2); s.line("brass", horn, mk, seed=78, voices=4); s.line("fid", haegeum, mk, seed=79); s.pad("cho", choir, k, 4, 53, 74, .74, vow="a", a=.12, r=.4)
    m2 = mel(A, 176, .94); s.line("brass", horn, m2, seed=80, voices=4, bright=1.25); s.line("brass", horn, down(m2, 12, .9), seed=81); s.line("fid", haegeum, [(t, d, p + 12, v * .8) for t, d, p, v in m2], seed=82, vib=42); s.pad("cho", choir, a2, 5, 51, 77, .88, vow="a", a=.08, r=.45); s.pad("cho", choir, a[8:], 4, 51, 72, .6, vow="o", a=.12, r=.5)
    O = [(0, .5, 0), (.5, .25, 0), (.75, .25, 0), (1, .5, 12), (1.5, .5, 0), (2, .5, 3), (2.5, .25, 0), (2.75, .25, 0), (3, .5, 7), (3.5, .5, 5)]; s.bass("low", spicc, i + a + k + a2, O, 36, .95); s.bass("low", spicc, i + a + k + a2, [(x, .5, 0) for x in range(4)], 24 + 0, .7); s.bass("low", spicc, b + b2, [(x * k3, k3, [0, 7, 12][x % 3]) for x in range(6)], 36, .62)
    s.pad("str", strings, b, 4, 50, 70, .46, a=.5, r=.9); s.pad("str", strings, b2, 5, 50, 77, .66, a=.3, r=.7, bright=1.1); s.pad("str", strings, k, 5, 50, 77, .7, a=.12, r=.3, bright=1.2); s.pad("str", strings, a2, 5, 50, 77, .74, a=.1, r=.35, bright=1.25); s.arp("pf", piano, b + b2, [0, 2, 3, 4, 3, 2], k3, 48, .42)
    G = lambda v: daego(v, 40); D = [(G, "X.......X......."), (daego, "X..x..x.X..x.xx."), (buk, "X.xxx.X.x.xxX.x.")]; s.beat("buk", [(G, "X...............")], 0, 4, .25); s.beat("buk", [(daego, "x.....x.x...x.xx")], 8, 2, .25, g=.8); s.beat("buk", D, 16, 16, .25); s.beat("buk", [(G, "x..........."), (kung, "x.....o..o..")], 80, 8, k3 / 2, g=.8); s.beat("buk", [(G, "X.....x....."), (buk, "x..x.xx..x.x")], 112, 8, k3 / 2, g=.9); s.beat("buk", D, 144, 7, .25); s.beat("buk", [(buk, "xxxxxxxxXXXXXXXX"), (G, "X...X...X.X.X.X.")], 172, 1, .25); s.beat("buk", D, 176, 16, .25)
    s.beat("jang", [(deok, "X.xxx.X.xxxxX.xx")], 16, 16, .25); s.beat("jang", [(deok, "X.xxx.X.xxxxX.xx")], 144, 24, .25); s.beat("kk", [(kkwaenggwari, "X...x.x.X...x.xx")], 144, 24, .25)
    for t in (0, 16, 48, 80, 112, 144, 176, 208): s.put("cym", cymbal(2.8, .9), t); s.put("gong", gong(36, 5.5, .95), t)
    for t in (80, 112, 144, 176): s.put("cym", cymbal(2.4, .8, True), t - 2.4 / s.spb)
    return s.mix(-15, 2.2)


def cradle():
    """the song itself: grandfather, child, and the wind that used to sing it to them"""
    s = Song(168, 24 * 12 // 2 + 48, 5.0)
    for k, d, w, p in [("bip", -22, .36, .38), ("mar", -24.5, .4, .62), ("flute", -19.5, .4, .48), ("fid", -20, .36, .58), ("str", -21, .46, .5), ("bass", -24, .24, .5), ("harp", -25, .42, .68), ("cho", -24.5, .5, .5), ("stone", -27, .5, .64), ("pf", -20, .36, .46), ("brass", -23, .36, .44), ("gong", -33, .5, .5)]: s.ch(k, d, w, p)
    i = prog("C:6 F/C:6"); a = prog(CRADLE_C, 12); b = prog("Am7:6 Em7:6 F:6 C/E:6 Dm7:6 C/E:3 F:3 G7sus4:6 G:6", 60); c = prog(CRADLE_C, 108); o = prog("F:6 C/E:6 Dm7:6 C:6 F:6 G7sus4:6", 156); al = i + a + b + c + o
    m = mel(CRADLE, 12, .56); mb = mel("E5:2 G5:1 A5:3 | G5:2 E5:1 D5:3 | C5:2 D5:1 F5:3 | E5:6 | F5:2 E5:1 D5:3 | G5:2 E5:1 C5:3 | D5:6 | -:6", 60, .62); mc = mel(CRADLE, 108, .78, 12); clash("cradle", m, a, 2); clash("cradle", mb, b, 2)
    s.notes("pf", piano, m); s.arp("bip", bipa, i + a + b, [0, 2, 3, 4, 3, 2], 1, 48, .4); s.notes("stone", stone, mel("-:3 G6:3 | -:6 | -:3 C6:3 | -:6 | -:3 G6:3 | -:6 | -:3 D6:3 | -:3 C7:3", 12, .42)); s.line("flute", daegeum, mb, seed=91, air=1.5); s.line("fid", haegeum, [(t, d, p - 12 if p > 79 else p, v * .9) for t, d, p, v in mc], seed=92, vib=34); s.line("flute", daegeum, mc, seed=93); s.notes("mar", marimba, [(t, d, p, v * .5) for t, d, p, v in mc])
    s.line("brass", horn, mel("E4:6 | F4:3 E4:3 | F4:6 | G4:6 | G4:6 | G4:3 F4:3 | F4:3 D4:3 | E4:6", 108, .6), seed=94); s.pad("cho", choir, c + o, 4, 55, 74, .5, vow="a", a=.6, r=1.2); s.pad("str", strings, a, 4, 48, 67, .28, a=1.2, r=1.6, bright=.8); s.pad("str", strings, b, 4, 50, 69, .4, a=.8, r=1.2); s.pad("str", strings, c, 5, 50, 77, .64, a=.4, r=1.0); s.pad("str", strings, o, 4, 50, 72, .4, a=.8, r=1.6)
    s.bass("bass", cello, a + b + c + o, [(0, 6, 0)], 36, .46, line=True); s.arp("harp", harp, c + o, [0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1], .5, 55, .4); s.arp("bip", bipa, c + o, [0, 2, 3, 4, 3, 2], 1, 48, .42); s.notes("pf", piano, mel("A5:3 G5:3 | E5:6 | F5:2 E5:1 D5:3 | C5:6 | A4:2 C5:1 D5:3 | G5:6", 156, .46)); s.put("gong", gong(36, 6, .6), 108)
    return s.mix(-18.5, 3.1, 4800)


ALL = [port, waves, camellia, ember, battle2, boss2, cradle]
