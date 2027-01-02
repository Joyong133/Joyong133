"""하늘연: the music of the third land, 흰뫼 - hunters' shawms and horns, glass, sleigh bells and a lullaby against the cold.
All tunes are our own.  The lullaby (themes.py) is sung by the wrong mouth in the den, turns to stone in the fight with the lord of the mountain and comes home at the end."""
from score import *
from themes import *


def at(notes, t, k=1.0, up=0, g=1.0):
    """a tune from themes.py put somewhere else: k times as slow, higher or lower, softer"""
    return [(t + a * k, d * k, p + up, min(v * g, 1.0)) for a, d, p, v in notes]


def at_c(chords, t, k=1.0, up=0):
    return [(t + a * k, d * k, [q + up for q in to], (b + up) % 12) for a, d, to, b in chords]


def down(notes, n=12, g=0.8):
    return [(t, d, p - n, v * g) for t, d, p, v in notes]


def full(text, beats):
    n = length(text)
    assert abs(n - beats) < 1e-6, (n, beats, text[:60])
    return text


def hearth():
    """너와집 마을: snow to the eaves outside, a fire and a pot of pheasant soup inside"""
    s = Song(206, 40 * 12, 4.0)
    for k, d, w, p in [("gay", -21, .26, .36), ("bip", -24, .24, .62), ("fid", -19.5, .32, .58), ("flute", -20, .34, .46), ("cel", -21.5, .26, .44), ("bass", -23.5, .15, .5), ("str", -25.5, .42, .5), ("cho", -25.5, .46, .5), ("jang", -25, .2, .46), ("wood", -32, .25, .66), ("bell", -30, .4, .7), ("sleigh", -36, .3, .6)]: s.ch(k, d, w, p)
    A = full("B4:2 D5:1 E5:3 D5:2 B4:1 A4:3 | G4:2 A4:1 B4:3 A4:6 | B4:2 D5:1 E5:3 G5:2 E5:1 D5:3 | E5:3 D5:3 B4:6 | G5:3 E5:2 D5:1 E5:3 D5:3 | B4:2 D5:1 B4:2 A4:1 G4:6 | A4:2 B4:1 D5:2 B4:1 A4:3 G4:3 | A4:3 B4:3 G4:6", 96)
    AC = full("G:6 C:3 D:3 Em7:6 D:6 G/B:6 C:6 C:3 G/B:3 Em7:6 C:6 G/B:6 Em7:6 C:6 Am7:6 D7sus4:6 D:6 G:6", 96)
    L = full("E4:4 G4:2 A4:4 G4:2 | B4:3 A4:3 G4:6 | E4:4 G4:2 A4:4 B4:2 | D5:3 B4:3 A4:6 | B4:4 D5:2 E5:4 D5:2 | B4:3 A4:2 G4:1 A4:6 | B4:4 A4:2 G4:4 E4:2 | D4:3 E4:3 G4:6", 96)
    LC = at_c(prog(LULL_C), 0, 3)
    i = prog("G:12 C/G:6 D/G:6 G:12 C:6 D:6"); a = prog(AC, 48); a1 = prog(AC, 144); b = at_c(prog(LULL_C), 240, 3); a2 = prog(AC, 336); o = prog("C:6 G/B:6 Am7:6 D:6 C:6 G/B:6 D7sus4:6 D:6", 432); al = i + a + a1 + b + a2 + o
    m, m1, l, m2 = mel(A, 48, .7), mel(A, 144, .74), mel(L, 240, .7), mel(A, 336, .8)
    for n, h in ((m, a), (l, b)): clash("hearth", n, h, 2)
    s.line("fid", haegeum, m, seed=101, vib=30)
    s.line("flute", daegeum, [n for n in m1 if n[0] < 192], seed=102, air=1.3); s.line("fid", haegeum, [n for n in m1 if n[0] >= 192], seed=103, vib=30)
    s.line("fid", haegeum, mel("G4:6 E4:6 | G4:6 F#4:6 | G4:6 E4:6 | G4:6 E4:6", 144, .42), seed=104, vib=24); s.line("flute", danso, mel("E5:6 D5:6 | D5:6 E5:6 | C5:6 D5:6 | D5:6 D5:6", 192, .4), seed=105)
    s.line("cel", cello, down(l, 12, 1.0), seed=106); s.notes("gay", gayageum, [(t, d, p, v * .62) for t, d, p, v in l]); s.line("flute", danso, mel("-:12 | D5:6 B4:6 | -:12 | B4:6 D5:6 | -:12 | G5:6 F#5:6 | -:12 | A4:6 B4:6", 240, .36), seed=107); s.pad("cho", choir, b, 3, 52, 67, .46, vow="u", a=.6, r=1.0)
    s.line("fid", haegeum, m2, seed=108, vib=32); s.line("flute", danso, [(t, d, p + 12, v * .5) for t, d, p, v in m2], seed=109); s.line("cel", cello, mel("G3:6 C4:3 A3:3 | G3:6 F#3:6 | G3:6 E3:6 | G3:6 E3:6 | G3:6 G3:6 | E3:6 G3:6 | E3:6 G3:6 | F#3:6 G3:6", 336, .55), seed=110)
    s.line("fid", haegeum, mel("E5:3 D5:3 G5:6 | E5:2 D5:1 C5:3 A4:6 | G4:3 A4:3 B4:3 D5:3 | A4:12", 432, .46), seed=111, vib=26)
    s.arp("gay", gayageum, i + a + a1, [0, 2, 3, 4, 3, 2], 1, 43, .46, vib=0, accent=[1.2, .8, .9, 1.05, .8, .9]); s.arp("gay", gayageum, a2 + o, [0, 2, 3, 4, 3, 2], 1, 43, .5, vib=0, accent=[1.2, .8, .9, 1.05, .8, .9]); s.arp("gay", gayageum, b, [0, None, 2, 3, None, 2], 1, 43, .36, vib=0)
    s.arp("bip", bipa, a1 + a2, [None, 3, 4, None, 4, 3], 1, 55, .4); s.arp("bip", bipa, b, [0, 2, 3, 4, 3, 2], 1, 55, .3)
    s.bass("bass", pizz, a + a1 + a2 + o, [(0, 3, 0), (3, 3, 7), (6, 3, 0), (9, 3, 7)], 33, .7); s.bass("bass", pizz, b, [(0, 6, 0)], 33, .6)
    s.pad("str", strings, a1, 4, 50, 69, .32, a=.6, r=1.0, bright=.85); s.pad("str", strings, b, 4, 50, 69, .36, a=.8, r=1.1, bright=.85); s.pad("str", strings, a2, 4, 50, 72, .46, a=.35, r=.9); s.pad("str", strings, o, 4, 50, 70, .32, a=.7, r=1.2); s.pad("cho", choir, a2, 4, 55, 72, .42, vow="o", a=.4, r=.9)
    s.beat("jang", [(kung, "x.....o....."), (deok, "...o.o...o.o")], 48, 8, 1, g=.6); s.beat("jang", [(kung, "x.....x..o.."), (deok, "..xg.o..xg.o")], 144, 8, 1, g=.7); s.beat("jang", [(kung, "x.....x..o.."), (deok, "..xg.o..xg.r")], 336, 8, 1, g=.8)
    s.beat("wood", [(lambda v: wood(76, v), "..o..o..o..o")], 144, 8, 1); s.beat("wood", [(lambda v: wood(76, v), "..o..o..o..o")], 336, 8, 1); s.beat("sleigh", [(sleigh, "x..o..x..o..")], 336, 12, 1)
    s.notes("bell", bell, mel("-:9 D6:3 | -:12 | -:9 B5:3 | -:6 G6:6", 0, .5) + mel("-:9 G6:3 | -:12 | -:9 E6:3 | -:12 | -:9 D6:3 | -:12 | -:12 | -:6 B6:6", 240, .42))
    return s.mix(-18, 1.7)


def snowfield():
    """the white valley: a clear morning, bells on a sled far off, and the theme of the whole tale over the mountains"""
    s = Song(97, 48 * 4, 4.5)
    for k, d, w, p in [("pf", -21.5, .3, .44), ("flute", -18.5, .32, .48), ("fid", -19.5, .32, .58), ("str", -22.5, .4, .5), ("bass", -23.5, .16, .5), ("brass", -20, .34, .45), ("harp", -25.5, .38, .68), ("mar", -25, .26, .6), ("bell", -25.5, .44, .66), ("sleigh", -31, .24, .62), ("drum", -25.5, .24, .5), ("cym", -31, .4, .5), ("cho", -27.5, .5, .5), ("cel", -23, .28, .4)]: s.ch(k, d, w, p)
    A = full("C5:1 F5:1 G5:1.5 A5:.5 | G5:1 F5:.5 D5:.5 C5:2 | D5:1 F5:1 G5:1 A5:1 | C6:3 A5:1 | G5:1 F5:1 D5:1.5 F5:.5 | C5:1.5 D5:.5 F5:2 | Bb4:1 C5:1 D5:1 F5:1 | G5:4", 32); AC = full("F:4 Bb/D:2 F/C:2 Bb:2 C:2 F/A:4 Bb:4 F/A:2 Dm7:2 Gm7:4 C7sus4:2 C:2", 32)
    B = full("A5:2 D6:1 C6:1 | A5:1.5 G5:.5 F5:2 | G5:1 A5:1 C6:1 D6:1 | A5:4 | Bb5:1.5 A5:.5 G5:1 F5:1 | A5:1.5 G5:.5 F5:1 D5:1 | F5:1 G5:1 A5:1.5 G5:.5 | G5:4", 32); BC = full("Dm7:4 F/A:2 Bb:2 C:2 Bb/D:2 F:4 Gm7:4 Dm7:4 Bb:2 F/A:2 Gm7:2 C:2", 32)
    T = full("C5:1.5 D5:.5 F5:2 | G5:3 F5:1 | A5:1.5 G5:.5 F5:2 | D5:4 | C5:1.5 D5:.5 F5:2 | G5:2.5 A5:.5 C6:1 | D6:2 C6:1 A5:1 | G5:4", 32); TC = "F:4 C/E:4 Dm7:4 Bb:4 F/A:4 C/E:4 Bb:4 C:4"
    i = prog("F:4 Bb/F:4 F:4 C7sus4:4"); a = prog(AC, 16); b = prog(BC, 48); a2 = prog(AC, 80); q = prog("Dm7:4 Bb:4 F/A:4 C:4 Dm7:4 Bb:4 Gm7:4 C7sus4:4", 112); t = prog(TC, 144); o = prog("Bb:4 F/A:4 Gm7:4 C7sus4:4", 176); al = i + a + b + a2 + q + t + o
    ma, mb, mt = mel(A, 16, .68), mel(B, 48, .72), mel(T, 144, .88)
    for n, h in ((ma, a), (mb, b), (mt, t)): clash("snowfield", n, h, 1)
    s.arp("pf", piano, i + a + b + a2, [0, 2, 3, 4, 5, 4, 3, 2], .5, 48, .42, accent=[1.15, .85, .95, .85]); s.arp("pf", piano, t + o, [0, 2, 3, 4, 5, 4, 3, 2], .5, 48, .44, accent=[1.15, .85, .95, .85])
    s.arp("mar", marimba, b + a2 + t, [3, None, 4, 3, None, 4, 3, None], .5, 53, .36)
    s.line("flute", daegeum, ma, seed=121); s.line("fid", haegeum, mb, seed=122, vib=30); s.line("flute", daegeum, mel(A, 80, .8), seed=123); s.line("fid", haegeum, mel("A4:4 | F4:2 A4:2 | F4:2 E4:2 | F4:4 | D5:4 | A4:2 F4:2 | G4:4 | F4:2 E4:2", 80, .48), seed=124, vib=26); s.line("cel", cello, mel("F3:4 | D4:2 C4:2 | D4:2 C4:2 | C4:4 | Bb3:4 | A3:2 D4:2 | Bb3:4 | C4:4", 48, .5), seed=125)
    s.notes("pf", piano, mel("F5:1.5 E5:.5 D5:2 | F5:1 G5:1 A5:2 | C6:1.5 A5:.5 F5:2 | G5:4 | A5:1.5 G5:.5 F5:2 | D5:1 F5:1 Bb5:2 | A5:1 G5:1 F5:1 D5:1 | F5:2 G5:2", 112, .5)); s.arp("pf", piano, q, [0, None, 2, None, 3, None, 2, None], .5, 45, .30)
    s.notes("bell", bell, mel("-:3 C6:1 | F6:4 | -:3 C6:1 | G6:4", 0, .5) + mel("-:2 A6:2 | -:2 D6:2 | -:2 C6:2 | -:2 E6:2 | -:2 A6:2 | -:2 D6:2 | -:2 Bb5:2 | -:2 G6:2", 112, .5), kind="glass"); s.line("flute", danso, mel("-:8 | C6:2 A5:2 | G5:4 | -:8 | D6:2 Bb5:2 | C6:4", 112, .34), seed=126)
    s.line("brass", horn, down(mt, 12, .92), seed=127, voices=4); s.line("flute", daegeum, mt, seed=128); s.line("fid", haegeum, mt, seed=129, vib=30); s.line("brass", horn, mel("A3:4 | G3:4 | F3:4 | F3:2 Bb3:2 | C4:4 | C4:2 E4:2 | F4:4 | E4:4", 144, .6), seed=130); s.pad("cho", choir, t, 4, 57, 76, .5, vow="a", a=.3, r=.8)
    s.line("flute", daegeum, mel("D5:1.5 F5:.5 A5:2 | C6:2 A5:1 F5:1 | D5:1.5 F5:.5 G5:2 | F5:2 G5:2", 176, .5), seed=131)
    s.pad("str", strings, a, 4, 50, 69, .28, a=.8, r=1.2, bright=.85); s.pad("str", strings, b, 4, 50, 72, .46, a=.5, r=.9); s.pad("str", strings, a2, 4, 52, 74, .52, a=.4, r=.9); s.pad("str", strings, q, 4, 50, 69, .32, a=1.0, r=1.4, bright=.85); s.pad("str", strings, t, 5, 50, 78, .7, a=.25, r=.8, bright=1.1); s.pad("str", strings, o, 4, 50, 72, .42, a=.5, r=1.2)
    s.bass("bass", cello, a + b + a2 + q + t + o, [(0, 4, 0)], 33, .5, line=True); s.bass("bass", pizz, a + b + a2, [(0, 1, 0), (1.5, .5, 7), (2, 1, 12), (3.5, .5, 7)], 33, .5); s.bass("bass", pizz, t, [(0, 1, 0), (1.5, .5, 7), (2, 1, 12), (3, 1, 7)], 33, .7); s.arp("harp", harp, t, [0, 1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 3, 2, 1], .25, 53, .4)
    s.beat("sleigh", [(sleigh, "x.o.x.oo")], 0, 28, .5); s.beat("sleigh", [(sleigh, "x...o...")], 112, 8, .5); s.beat("sleigh", [(sleigh, "x.o.x.oo")], 144, 12, .5)
    s.beat("drum", [(kung, "x..x..x."), (deok, "..o...o.")], 80, 8, .5, g=.7); s.beat("drum", [(daego, "X.....x.x.....x."), (kung, "x..x..x.x..x..xx"), (deok, "..o.x.o...o.x.og")], 144, 8, .25)
    for k in (80, 144): s.put("cym", cymbal(3, .8), k); s.put("cym", cymbal(2.4, .8, True), k - 2.4 / s.spb)
    return s.mix(-17.5, 2.6)


def birch():
    """금빛 자작숲: whatever you sing comes back from between the trunks - and once it comes back wrong"""
    s = Song(88, 40 * 3, 5.0)
    for k, d, w, p in [("flute", -19, .46, .28), ("echo", -23, .62, .78), ("harp", -23, .42, .6), ("bell", -25, .5, .36), ("cho", -26.5, .56, .5), ("bass", -25, .3, .5), ("str", -25, .5, .5), ("cel", -20.5, .4, .44), ("gl", -29, .55, .5), ("stone", -28.5, .5, .7), ("gong", -34, .6, .5)]: s.ch(k, d, w, p)
    A = full("B4:2 D5:1 | E5:3 | G5:1 E5:1 D5:1 | B4:3 | A4:2 B4:1 | D5:2 E5:1 | B4:1 A4:1 G4:1 | A4:3", 24); A2 = full("B4:2 D5:1 | E5:3 | G5:1 A5:1 B5:1 | G5:3 | E5:2 D5:1 | B4:2 D5:1 | A4:1 B4:1 G4:1 | E4:3", 24); AC = "Em7:6 Em7:6 A7sus4:6 A7sus4:6"
    B = full("G3:2 A3:1 | B3:3 | A3:1 G3:1 E3:1 | F#3:3 | G3:2 B3:1 | D4:2 E4:1 | D4:1 B3:1 A3:1 | B3:3", 24); BC = full("Cmaj7:6 Am7:3 D:3 Em7:3 Bm7:3 G:3 Bm7:3", 24)
    i = prog("Em7:6 A7sus4:6"); a = prog(AC, 12); a2 = prog(AC, 36); b = prog(BC, 60); a3 = prog(AC, 84); o = prog("Em7:6 Em7:6", 108); al = i + a + a2 + b + a3 + o
    m, n, c, e = mel(A, 12, .62), mel(A2, 36, .66), mel(B, 60, .74), mel(A, 84, .6); clash("birch", c, b)
    s.line("flute", daegeum, m, seed=141, air=1.6, vib=34); s.line("echo", danso, at(m, 3, 1, 0, .8), seed=142); s.line("flute", daegeum, n, seed=143, air=1.5, vib=34); s.line("echo", haegeum, at(n, 3, 1, 0, .7), seed=144, vib=44)
    s.line("cel", cello, c, seed=145); s.notes("bell", bell, mel("-:2 B5:1 | E6:3 | -:3 | -:1 A5:1 D6:1 | -:3 | -:2 G6:1 | -:3 | -:1 B5:1 F#6:1", 60, .5), kind="glass")
    s.line("flute", daegeum, e, seed=146, air=1.8, vib=36); w = at(e, 3, 1, 0, .8); w[4] = (w[4][0], w[4][1], w[4][2] - 1, w[4][3]); w[5] = (w[5][0], w[5][1], w[5][2] - 1, w[5][3]); s.line("echo", haegeum, w, seed=147, vib=70)        # the answer sings two notes that nobody sang
    s.arp("harp", harp, i + a + a2, [6, 5, 4, 3, 2, 3], .5, 47, .44); s.arp("harp", harp, b, [0, 2, 3, 4, 3, 2], .5, 43, .46); s.arp("harp", harp, a3 + o, [6, 5, 4, 3, 2, 1], .5, 47, .40)
    s.notes("bell", bell, mel("B6:1 G6:1 E6:1 | D6:3 | -:3 | A6:1 E6:1 D6:1", 0, .5) + mel("-:3 | -:2 B6:1 | -:3 | -:1 E6:1 D6:1 | -:3 | -:3 | -:2 A6:1 | -:3", 36, .46) + mel("-:3 | -:2 B6:1 | A#6:3 | -:3 | -:3 | -:3 | -:2 A6:1 | -:3 | -:3 | B6:1 G6:1 E6:1 | D6:3", 84, .46), kind="glass")
    s.notes("stone", stone, mel("-:3 | -:3 | -:2 E5:1 | -:3 | -:3 | -:3 | -:2 D5:1 | -:3", 12, .5) + mel("-:3 | -:3 | -:2 E5:1 | -:3 | -:3 | -:3 | -:2 A5:1 | -:3", 84, .5))
    s.pad("cho", choir, a2 + b, 3, 52, 66, .44, vow="u", a=1.2, r=1.8); s.pad("cho", choir, a3, 3, 52, 66, .36, vow="u", a=1.4, r=2.0); s.pad("str", strings, b, 4, 50, 69, .36, a=1.0, r=1.5, bright=.8); s.pad("gl", glass, i + a + a3 + o, 2, 71, 83, .5, a=1.0, r=2.0)
    s.bass("bass", cello, a + a2 + b + a3 + o, [(0, 6, 0)], 40 - 12, .4, line=True); s.beat("gong", [(lambda v: gong(40, 6, v, .9, .8), "o" + "." * 23)], 12, 4, 1)
    return s.mix(-19.5, 3.4, 4600)


def summit():
    """성벽, 봉수대, 흰마루: thin air, a horn that waits for an answer, and the step of the lord of the mountain"""
    s = Song(63, 32 * 4, 5.5)
    for k, d, w, p in [("brass", -18.5, .46, .44), ("flute", -19.5, .44, .54), ("cho", -24, .52, .5), ("low", -23, .3, .5), ("str", -22.5, .48, .5), ("ice", -29, .5, .5), ("drum", -24, .42, .5), ("stone", -27.5, .5, .66), ("pf", -26, .36, .4), ("gong", -31, .55, .5), ("cym", -33, .5, .5), ("taep", -27, .7, .7)]: s.ch(k, d, w, p)
    TC = full("Dm:4 Dm/F:4 C/E:3 F:1 Bb:4 Gm:4 C:2 F:2 Dm:2 F/A:2 Asus4:2 A:2", 32); TM = TIGER[:TIGER.index("| D5:3*")]; full(TM, 32)
    B = full("A5:2 G5:1 F5:1 | E5:2 D5:2 | C5:1 D5:1 F5:1 G5:1 | A5:4 | Bb5:2 A5:1 G5:1 | F5:2 D5:2 | E5:1 F5:1 G5:1 E5:1 | D5:4", 32); BC = full("F:4 C:2 Bb:2 Am7:2 Bb:2 F/A:4 Gm7:4 Dm7:2 Bb:2 C:4 Dm:4", 32)
    C = full("F4:2 A4:1 C5:1 | D5:3 C5:1 | C5:2 A4:1 F4:1 | G4:4 | A4:2 D5:1 E5:1 | F5:3 D5:1 | D5:2 Bb4:1 G4:1 | A4:4", 32); CC = full("F:4 Bb:4 F/A:4 C:4 Dm:4 Bb:4 Gm7:4 Asus4:2 A:2", 32)
    i = prog("Dm:8 Bb:4 Asus4:4"); a = prog(TC, 16); b = prog(BC, 48); c = prog(CC, 80); o = prog("Dm:4 Bb:4 Gm7:4 Asus4:4", 112); al = i + a + b + c + o; m, mb, mc = mel(TM, 16, .6), mel(B, 48, .62), mel(C, 80, .82)
    for n, h in ((m, a), (mb, b), (mc, c)): clash("summit", n, h, 1)
    s.line("brass", horn, m, seed=161, voices=2); s.line("flute", daegeum, mb, seed=162, air=1.7, vib=34); s.line("brass", horn, mc, seed=163, voices=4); s.line("flute", daegeum, [(t, d, p + 12, v * .5) for t, d, p, v in mc], seed=164, air=1.4)
    s.line("taep", taepyeongso, mel("D5:1 A5:5", 2, .6), seed=165); s.line("taep", taepyeongso, mel("D5:1 A5:2 G5:1 F5:1 D5:4", 110, .55), seed=166)
    s.pad("cho", choir, a, 3, 50, 65, .46, vow="o", a=1.2, r=1.8); s.pad("cho", choir, c, 4, 53, 72, .62, vow="a", a=.5, r=1.2); s.pad("str", strings, b, 4, 48, 68, .38, a=1.0, r=1.6, bright=.85); s.pad("str", strings, c, 5, 48, 76, .64, a=.35, r=1.0, bright=1.1); s.pad("str", strings, o, 4, 48, 67, .36, a=1.2, r=2.0, bright=.8)
    s.pad("ice", trem, i + a, 2, 74, 86, .30, bright=1.3, a=1.5, r=2.0); s.pad("ice", trem, b, 2, 72, 84, .26, bright=1.3, a=1.5, r=2.0)
    s.bass("low", cello, al, [(0, 8, 0)], 26 + 12, .5, line=True); s.bass("low", lambda p, d, v: strings(p, d, v, .6, .6, 1.2), al, [(0, 8, 0)], 26, .5); s.arp("pf", piano, b, [0, 2, 3, 4, 3, 2, 3, 2], .5, 45, .34); s.arp("pf", piano, c, [0, 2, 3, 4, 5, 4, 3, 2], .5, 45, .4)
    s.notes("stone", stone, mel("-:3 A5:1 | -:4 | -:3 E5:1 | -:4 | -:3 D5:1 | -:4 | -:3 C6:1 | -:4", 16, .55) + mel("-:3 D6:1 | -:4 | -:3 F5:1 | -:4", 112, .5))
    s.beat("drum", [(lambda v: daego(v, 42), "x......." + "........")], 0, 12, .5, g=.8); s.beat("drum", [(lambda v: daego(v, 42), "X.....x."), (buk, "...o..oo")], 80, 8, .5, g=.8); s.beat("gong", [(lambda v: gong(38, 7, v, 1., .8), "o" + "." * 15)], 0, 8, 1)
    s.put("cym", cymbal(4, .8), 80); s.put("cym", cymbal(3, .8, True), 80 - 3 / s.spb)
    return s.mix(-18.5, 3.6, 4600)


def snownight():
    """눈 그친 밤: one lamp, a sky of slow curtains"""
    s = Song(52, 22 * 4, 6.0)
    for k, d, w, p in [("pf", -19.5, .42, .45), ("gl", -24, .6, .5), ("cho", -25.5, .58, .5), ("cel", -21.5, .38, .44), ("bell", -25.5, .55, .66), ("str", -25.5, .5, .5), ("flute", -21.5, .52, .55), ("harp", -27.5, .45, .7)]: s.ch(k, d, w, p)
    A = full("G5:1 D5:1 Bb4:2 | F5:1 D5:1 Bb4:2 | Eb5:1 D5:1 G4:2 | F4:4 | G5:1 Bb5:1 D6:2 | C6:2 A5:2 | Bb5:1 G5:1 D5:2 | F5:4", 32); AC = full("Ebmaj7:4 Bb/D:4 Cm7:4 Bb:4 Ebmaj7:4 F/A:4 Gm7:4 Bb/F:2 F:2", 32)
    B = full("D5:3 C5:1 | Bb4:2 G4:2 | C5:3 Bb4:1 | A4:4 | G4:1.5 Bb4:.5 C5:1.5 Bb4:.5 | D5:1 C5:1 Bb4:2 | G4:1.5 Bb4:.5 C5:1.5 D5:.5 | F5:1 D5:1 C5:2", 32); BC = full("Gm7:4 Ebmaj7:4 F:4 Dm7:4 Gm7:2 Ebmaj7:2 Bb:2 Gm7:2 Gm7:2 Ebmaj7:2 Bb:2 F:2", 32)
    i = prog("Ebmaj7:4 Bb/D:4"); a = prog(AC, 8); b = prog(BC, 40); o = prog("Ebmaj7:4 Bb/D:4 Cm7:4 F7sus4:4", 72); al = i + a + b + o; m, mb = mel(A, 8, .5), mel(B, 40, .58); clash("snownight", m, a, 2); clash("snownight", mb, b, 2)
    s.notes("pf", piano, m); s.arp("pf", piano, al, [0, 2, 4, None, 3, None, None, None], .5, 41, .30); s.line("flute", daegeum, [n for n in mb if n[0] < 56], seed=181, air=1.7, vib=30); s.line("cel", cello, [(t, d, p - 12, v) for t, d, p, v in mb if t >= 56], seed=182)
    s.notes("pf", piano, mel("G5:1 F5:1 D5:2 | F5:1 D5:1 Bb4:2 | Eb5:1 D5:1 C5:2 | C5:4", 72, .42))
    s.pad("gl", glass, al, 3, 62, 77, .5, a=1.6, r=2.6); s.pad("cho", choir, a[4:] + b, 4, 53, 70, .42, vow="u", a=1.6, r=2.4); s.pad("str", strings, b, 4, 48, 67, .30, a=1.5, r=2.2, bright=.75); s.bass("cel", cello, a + b[:4] + o, [(0, 4, 0)], 36, .34, line=True)
    s.notes("bell", bell, mel("-:2 F6:.5 G6:.5 Bb6:1 | -:4 | -:4 | -:2 D6:.5 F6:.5 Bb6:1 | -:4 | -:2 C7:2 | -:4 | -:2 D6:.5 F6:.5 G6:1", 8, .42) + mel("-:2 D6:2 | -:4 | -:2 A6:2 | -:4 | -:4 | -:2 F6:2 | -:4 | -:2 C7:2", 40, .4), kind="glass"); s.arp("harp", harp, b, [0, 1, 2, 3, 4, 5, 6, 7], .5, 50, .30)
    return s.mix(-20, 3.8, 4400)


def battle3():
    """wolves in the white: hunters' drums, a shawm, hooves"""
    s = Song(156, 52 * 4, 3.0)
    for k, d, w, p in [("low", -20, .14, .5), ("taep", -19.5, .26, .6), ("fid", -20.5, .24, .58), ("brass", -19, .26, .46), ("flute", -22.5, .28, .4), ("bip", -24, .2, .34), ("str", -23, .32, .5), ("cho", -23.5, .3, .5), ("buk", -18.5, .2, .5), ("jang", -23, .16, .44), ("kk", -31, .22, .66), ("sleigh", -33, .2, .36), ("geo", -23, .2, .4), ("cym", -31, .35, .5)]: s.ch(k, d, w, p)
    A = full("D5:1* D5:.5 F5:.5 A5:1 G5:1 | F5:.5 G5:.5 F5:.5 D5:.5 C5:2 | D5:1* D5:.5 F5:.5 A5:1 C6:1 | A5:4 | D6:1* C6:.5 A5:.5 C6:1 A5:1 | G5:.5 A5:.5 G5:.5 F5:.5 D5:2 | F5:1 G5:1 A5:.5 G5:.5 F5:.5 E5:.5 | D5:4", 32); AC = full("Dm:4 Bb:2 C:2 Dm:2 F/A:2 Dm:4 Dm:2 F:2 C:2 Bb:2 Bb:2 A:2 Dm:4", 32)
    B = full("F4:3 G4:1 | A4:2 C5:2 | D5:3 C5:1 | A4:4 | Bb4:3 C5:1 | D5:2 F5:2 | E5:2 C5:2 | D5:2 A4:2", 32); BC = full("Bb:4 F:4 Gm:4 Dm:4 Gm:4 Bb:4 C:4 Dm:2 A:2", 32)
    i = prog("Dm:4 Dm:4 Bb:4 A:4"); a = prog(AC, 16); b = prog(BC, 48); k = prog("Dm:4 Eb:4 Dm:4 C:4 Bb:4 C:4 A:8", 80); a2 = prog(AC, 112); b2 = prog(BC, 144); e = prog("Bb:4 C:4 Dm:4 F:4 Gm:4 Bb:4 A:8", 176); al = i + a + b + k + a2 + b2 + e
    m, mb = mel(A, 16, .8), mel(B, 48, .82); clash("battle3", m, a, 1); clash("battle3", mb, b, 1)
    s.line("taep", taepyeongso, mel("D5:1 A5:3 | -:4 | F5:1 D6:3 | C#6:2 A5:2", 0, .8), seed=201); s.line("fid", haegeum, m, seed=202, vib=30); s.line("flute", daegeum, m, seed=203); s.line("brass", horn, mb, seed=204, voices=4); s.line("fid", haegeum, mel("D5:4 | F5:4 | D5:2 Bb4:2 | F5:4 | D5:4 | F5:2 D5:2 | G5:4 | F5:2 E5:2", 48, .5), seed=205, vib=28)
    C = full("D4:1 D4:1 D4:1 F4:1 | Eb4:1 Eb4:1 G4:2 | F4:1 F4:1 D4:1 A4:1 | G4:2 E4:2 | F4:1 F4:1 D4:1 Bb4:1 | G4:1 G4:1 C5:2 | A4:4 | A4:1 A4:1 C#5:2", 32); ch = mel(C, 80, .9); s.notes("cho", choir, ch, vow="a", a=.03, r=.12); s.notes("cho", choir, down(ch), vow="o", a=.03, r=.12)
    s.line("taep", taepyeongso, mel(A, 112, .86), seed=206); s.line("fid", haegeum, mel(A, 112, .7), seed=207); s.line("brass", horn, mel("F4:2 A4:2 | D4:2 E4:2 | F4:2 C5:2 | A4:4 | A4:2 C5:2 | G4:2 F4:2 | D4:2 C#4:2 | A4:4", 112, .62), seed=208)
    m3 = mel(B, 144, .9); s.line("brass", horn, m3, seed=209, voices=4, bright=1.15); s.line("taep", taepyeongso, at(m3, 0, 1, 12, .8), seed=210); s.line("brass", horn, mel("D4:4 | F4:4 | G4:4 | F4:4 | D5:2 Bb4:2 | F4:2 Bb4:2 | G4:4 | F4:2 E4:2", 144, .62), seed=211)
    x = mel("D5:2 F5:2 | E5:2 G5:2 | F5:2 A5:2 | C6:3 A5:1 | Bb5:2 G5:2 | D6:2 Bb5:2 | A5:4 | C#6:2 A5:2", 176, .8); clash("battle3", x, e, 2); s.line("fid", haegeum, x, seed=212); s.line("flute", daegeum, x, seed=213); s.line("brass", horn, down(x, 12, .8), seed=214, voices=4)
    G = [0, 0, 12, 0, 7, 0, 12, 0, 0, 0, 12, 0, 7, 12, 10, 7]; GA = [0, 0, 12, 0, 7, 0, 12, 0, 0, 0, 12, 0, 7, 12, 7, 0]; s.bass("low", spicc, i + a + b + k + a2 + b2 + e, [(x_ * .25, .25, GA[x_]) for x_ in range(16)], 26, .8); s.bass("low", spicc, al, [(0, .5, 12), (1.5, .5, 12), (2.5, .5, 19)], 26, .55)
    s.bass("geo", geomungo, i + a + k + a2, [(0, 1.5, 0), (1.5, 1, 12), (2.5, 1.5, 7)], 38, .75); s.arp("bip", bipa, a + a2 + e, [3, 4, 5, 4, 3, 4, 5, 6], .25, 50, .42, accent=[1.2, .8, .9, .8]); s.arp("bip", bipa, b + b2, [0, 2, 3, 4, 3, 2, 3, 4], .25, 50, .42, accent=[1.2, .8, .9, .8])
    s.pad("str", strings, b + b2 + e, 4, 50, 74, .6, a=.12, r=.3, bright=1.2); s.pad("str", trem, k, 4, 53, 72, .6, bright=1.1, a=.08, r=.25); s.pad("str", strings, a2, 4, 50, 69, .44, a=.12, r=.3)
    BK = [(buk, "X..xX.x.X..xX.xx")]; D0 = [(daego, "X.......x.......")]; s.beat("buk", D0, 0, 4, .25); s.beat("buk", BK, 16, 16, .25); s.beat("buk", D0, 16, 16, .25, g=.8); s.beat("buk", [(buk, "X.x.X.x.X.x.X.xx"), (daego, "X...X...X...X...")], 80, 8, .25); s.beat("buk", BK, 112, 24, .25); s.beat("buk", D0, 112, 24, .25)
    s.beat("jang", [(kung, "X..x..x.X..x..x."), (deok, "..o.x..o..o.x.xo")], 0, 20, .25); s.beat("jang", [(kung, "X..x..x.X..x..x."), (deok, "x.oxx.xox.oxx.xr")], 112, 24, .25); s.beat("kk", [(kkwaenggwari, "X...x.x.X..xx.x.")], 80, 32, .25); s.beat("sleigh", [(sleigh, "x.x.x.x.x.x.x.x.")], 16, 48, .25)
    for t in (16, 48, 80, 112, 144, 176): s.put("cym", cymbal(2.6, .9), t)
    for t in (80, 112, 144): s.put("cym", cymbal(1.6, .8, True), t - 1.6 / s.spb)
    return s.mix(-15.5, 1.7)


def boss3():
    """산군: a mountain on four feet.  under the ice somebody still hums the old song"""
    s = Song(134, 64 * 4, 5.0)
    for k, d, w, p in [("low", -19, .18, .5), ("brass", -17, .3, .47), ("tuba", -20.5, .3, .5), ("taep", -20, .32, .62), ("cho", -20.5, .42, .5), ("buk", -17, .24, .5), ("jang", -25, .16, .42), ("str", -21.5, .34, .5), ("fid", -18.5, .36, .58), ("cel", -18.5, .34, .44), ("gong", -25, .42, .5), ("cym", -30, .36, .5), ("kk", -31, .22, .66), ("bell", -25, .46, .66), ("pf", -25.5, .32, .4)]: s.ch(k, d, w, p)
    i = prog("Dm:4 Dm:4 Eb/D:4 Dm:4 Bb:4 Asus4:2 A:2"); a = prog(TIGER_C, 24); full(TIGER, 64)
    # the lullaby a whole step lower (F), but every cadence falls back into the minor
    LC = full("Dm7:2 Bb:2 F:2 Dm7:2 Dm7:2 Bb:2 F:2 C:2 F/A:2 Bb:2 Dm7:2 C:2 F/C:2 Bb:2 C7sus4:2 Dm:2", 32); l1 = at(mel(LULL, 0, .66), 88, 1, -2); l2 = at(mel(LULL, 0, .86), 120, 1, -2); b = prog(LC, 88); b2 = prog(LC, 120)
    k = prog("Bb:4 C:4 Dm:4 Eb:4 Bb:4 C:4 Asus4:4 A:4", 152); a2 = prog(TIGER_C, 184); e = prog("Bb:4 A:4", 248); al = i + a + b + b2 + k + a2 + e
    m = mel(TIGER, 24, .84); clash("boss3", m, a, 2); clash("boss3", l1, b, 2)
    s.line("taep", taepyeongso, mel("D5:1 A5:3 | G5:1 F5:1 D5:2 | Eb5:1 Bb5:3 | A5:4 | F5:2 D5:2 | E5:4", 0, .85), seed=221); s.line("brass", horn, mel("D4:4 | D4:4 | Eb4:4 | D4:4 | F4:4 | D4:2 C#4:2", 0, .8), seed=222, voices=4)
    s.line("brass", horn, m, seed=223, voices=4); s.line("tuba", horn, down(m, 12, .9), seed=224, bright=.8); s.line("fid", haegeum, mel("-:16 | G5:3 F5:1 | E5:2 F5:2 | D5:2 F5:2 | E5:4 | F5:3 E5:1 | D5:2 F5:2 | Eb5:4 | F5:2 E5:2 | F5:2 F5:2 | Bb5:3 A5:1 | F5:2 E5:2 | A5:4", 24, .5), seed=225, vib=40)
    s.line("cel", cello, down(l1, 0, 1.0), seed=226); s.notes("bell", bell, at(l1, 0, 1, 12, .8), kind="glass"); s.pad("cho", choir, b, 3, 50, 65, .46, vow="u", a=.7, r=1.1); s.arp("pf", piano, b + b2, [0, 2, 3, 4, 3, 2, 3, 2], .5, 45, .42)
    s.line("fid", haegeum, at(l2, 0, 1, 12), seed=227, vib=42); s.line("brass", horn, l2, seed=228, voices=4); s.line("cel", cello, mel("D3:2 F3:2 | C4:2 A3:2 | A3:2 F3:2 | C4:2 E4:2 | C4:2 D4:2 | F4:2 E4:2 | C4:2 Bb3:2 | G3:2 A3:2", 120, .7), seed=229); s.pad("cho", choir, b2, 4, 53, 74, .74, vow="a", a=.25, r=.7)
    mk = mel(full("F4:3 D4:1 | G4:3 E4:1 | A4:3 F4:1 | Bb4:4 | D5:3 Bb4:1 | E5:3 C5:1 | D5:4 | E5:2 C#5:2", 32), 152, .86); clash("boss3", mk, k, 2); s.line("brass", horn, mk, seed=230, voices=4); s.line("fid", haegeum, at(mk, 0, 1, 12, .8), seed=231); s.pad("cho", choir, k, 4, 53, 74, .74, vow="a", a=.12, r=.4); s.pad("str", trem, k, 5, 50, 77, .7, bright=1.2, a=.1, r=.3)
    m2 = mel(TIGER, 184, .95); s.line("brass", horn, m2, seed=232, voices=4, bright=1.25); s.line("tuba", horn, down(m2, 12, .95), seed=233); s.line("taep", taepyeongso, at(m2, 0, 1, 12, .8), seed=234); s.pad("cho", choir, a2, 5, 50, 77, .88, vow="a", a=.08, r=.45); s.pad("cho", choir, a[11:], 4, 50, 72, .6, vow="o", a=.12, r=.5); s.line("brass", horn, mel("D4:3 F4:1 | E4:4", 248, .9), seed=235, voices=4)
    O = [(0, .5, 0), (.5, .25, 0), (.75, .25, 0), (1, .5, 12), (1.5, .5, 0), (2, .5, 0), (2.5, .25, 0), (2.75, .25, 0), (3, .5, 7), (3.5, .5, 12)]; s.bass("low", spicc, i + a + k + a2 + e, O, 38, .95); s.bass("low", spicc, i + a + k + a2 + e, [(x, .5, 0) for x in range(4)], 26, .75); s.bass("low", spicc, b2, [(x * .5, .5, [0, 7, 12, 7][x % 4]) for x in range(8)], 38, .6); s.bass("low", cello, b, [(0, 2, 0)], 26, .5, line=True)
    s.pad("str", strings, b, 4, 50, 69, .44, a=.6, r=1.0); s.pad("str", strings, b2, 5, 50, 77, .68, a=.25, r=.7, bright=1.1); s.pad("str", strings, a2 + e, 5, 50, 77, .74, a=.1, r=.35, bright=1.25); s.pad("str", strings, a[7:], 4, 50, 70, .46, a=.15, r=.4)
    G = lambda v: daego(v, 38); D = [(G, "X.......X..x...."), (daego, "X..x..x.X..x.xx."), (buk, "X.xxx.X.x.xxX.x.")]; s.beat("buk", [(G, "X.......x.......")], 0, 6, .25); s.beat("buk", [(daego, "..x...x...x.x.xx")], 8, 4, .25, g=.8); s.beat("buk", D, 24, 16, .25); s.beat("buk", [(G, "x..............."), (kung, "x.......o.......")], 88, 8, .25, g=.8); s.beat("buk", [(G, "X.......x......."), (buk, "x...x.x.x...x.xx")], 120, 8, .25, g=.9); s.beat("buk", D, 152, 7, .25); s.beat("buk", [(buk, "xxxxxxxxXXXXXXXX"), (G, "X...X...X.X.X.X.")], 180, 1, .25); s.beat("buk", D, 184, 18, .25)
    s.beat("jang", [(deok, "X.xxx.X.xxxxX.xx")], 24, 16, .25); s.beat("jang", [(deok, "X.xxx.X.xxxxX.xx")], 152, 26, .25); s.beat("kk", [(kkwaenggwari, "X...x.x.X...x.xx")], 152, 26, .25)
    for t in (0, 24, 56, 88, 120, 152, 184, 216): s.put("cym", cymbal(2.8, .9), t); s.put("gong", gong(38, 5.5, .95), t)
    for t in (88, 120, 152, 184): s.put("cym", cymbal(2.4, .8, True), t - 2.4 / s.spb)
    return s.mix(-15, 2.3)


def boss_voice():
    """장산범: seven beats that never stand still, the lullaby on a music box that has learned it wrong"""
    s = Song(318, 56 * 7, 4.0)
    for k, d, w, p in [("low", -20, .18, .5), ("piz", -23, .24, .4), ("fid", -18.5, .36, .6), ("fid2", -23, .48, .3), ("bell", -21.5, .42, .64), ("bel2", -25.5, .6, .26), ("cho", -22, .48, .5), ("gl", -27, .5, .5), ("buk", -19, .24, .5), ("wood", -26, .24, .66), ("kk", -30, .26, .36), ("str", -22.5, .36, .5), ("gong", -26, .5, .5), ("cym", -31, .4, .5), ("taep", -22, .42, .58)]: s.ch(k, d, w, p)
    A = full("E5:3* F5:2 E5:2 | Bb4:7 | E5:3* G5:2 F5:2 | E5:7 | A5:3* G5:2 F5:2 | E5:3 D5:2 Bb4:2 | C5:3 D5:2 F5:2 | E5:7", 56); AC = full("Em:7 Edim:7 Em:7 Em:7 F:7 Edim:7 Bb:7 Em:7", 56)
    B = full("B4:3 E5:2 G5:2 | F5:7 | G5:3 Bb5:2 A5:2 | G5:7 | A5:3 Bb5:2 D6:2 | C6:3 Bb5:2 G5:2 | F5:3 G5:2 A5:2 | B5:7", 56); BC = full("Em:7 F:7 Gm:7 Em:7 Dm:7 C:7 F:7 B:7", 56)
    L = full("E5:2 G5:1 A5:2 G5:2 | Bb5:2 A5:1 G5:4 | E5:2 G5:1 A5:2 Bb5:2 | D6:2 Bb5:1 A5:4 | Bb5:2 D6:1 E6:2 D6:2 | Bb5:2 A5:1 A5:4 | Bb5:2 A5:1 G5:2 E5:2 | D5:2 F5:1 E5:4", 56); LC = full("Em7:7 Edim:7 Em7:7 Dm:7 Em:7 Dm:7 C:7 Em:7", 56)
    i = prog("Em:7 Em:7 F/E:7 Em:7"); a = prog(AC, 28); b = prog(BC, 84); q = prog(LC, 140); a2 = prog(AC, 196); b2 = prog(BC, 252); k = prog("Em:7 F:7 Gm:7 F:7 Em:7 F:7 Edim:7 B:7", 308); e = prog("Em:7 F/E:7 Edim:7 B:7", 364); al = i + a + b + q + a2 + b2 + k + e
    m, mb, l = mel(A, 28, .8), mel(B, 84, .82), mel(L, 140, .6); clash("boss_voice", m, a, 3); clash("boss_voice", mb, b, 3)
    s.line("fid", haegeum, m, seed=241, vib=62); s.line("fid2", haegeum, at(m, 1, 1, .32, .8), seed=242, vib=80); s.line("fid", haegeum, mb, seed=243, vib=56); s.line("taep", taepyeongso, mel(B, 252, .84), seed=244, vib=60)
    s.notes("bell", bell, l, kind="celesta"); s.notes("bel2", bell, at(l, 1, 1, -.28, .8), kind="celesta"); s.pad("cho", choir, q, 3, 58, 72, .5, vow="u", a=.8, r=1.4); s.pad("gl", glass, q + i, 3, 70, 85, .5, a=.7, r=1.4)
    s.line("fid", haegeum, mel(A, 196, .88), seed=245, vib=62); s.line("fid2", haegeum, at(mel(A, 196, .8), 1, 1, .32, .8), seed=246, vib=80); s.notes("bell", bell, mel(A, 196, .5, 12), kind="celesta"); s.line("fid", haegeum, mel("G4:7 | C5:7 | D5:7 | B4:7 | F5:7 | E5:7 | C5:7 | D#5:7", 252, .6), seed=247, vib=50)
    x = mel("E5:7 | F5:7 | G5:7 | A5:7 | G5:3 B5:4 | A5:3 C6:4 | Bb5:7 | B5:7", 308, .84); s.line("fid", haegeum, x, seed=248, vib=60); s.line("fid2", haegeum, at(x, 1, 1, .4, .8), seed=249, vib=80); s.pad("cho", choir, k, 4, 55, 76, .8, vow="a", a=.12, r=.5); s.pad("cho", choir, a2, 3, 55, 70, .6, vow="i", a=.15, r=.5); s.pad("cho", choir, b2, 4, 55, 74, .72, vow="e", a=.12, r=.5)
    P = [(0, 1, 0), (1, 1, 0), (2, 1, 12), (3, 1, 0), (4, 1, 7), (5, 1, 0), (6, 1, 12)]; s.bass("low", spicc, i + a + b + a2 + b2 + k + e, [(o, d, 0 if v == 7 else v) for o, d, v in P], 28, .85); s.bass("low", spicc, a + b + a2 + b2 + k, [(0, 1, 12), (3, 1, 12), (5, 1, 12)], 28, .6); s.bass("low", cello, q, [(0, 7, 0)], 28, .5, line=True)
    s.arp("piz", pizz, a + a2, [0, None, 3, 2, None, 3, None], 1, 52, .6); s.arp("piz", pizz, b + b2 + k, [0, 2, 3, 4, 3, 2, 3], 1, 52, .6); s.pad("str", trem, b + a2 + b2 + k + e, 4, 52, 76, .6, bright=1.2, a=.1, r=.35)
    BK = [(buk, "X..x.x."), (lambda v: daego(v, 44), "X......")]; s.beat("buk", [(lambda v: daego(v, 44), "X..o...")], 0, 4, 1); s.beat("buk", BK, 28, 16, 1); s.beat("buk", [(lambda v: daego(v, 44), "x......")], 140, 8, 1, g=.6); s.beat("buk", BK, 196, 24, 1); s.beat("buk", [(buk, "X.xX.xx"), (lambda v: daego(v, 44), "X..X.X.")], 364, 4, 1)
    s.beat("wood", [(lambda v: wood(79, v), "x.ox.x."), (lambda v: wood(72, v), ".o..o.o")], 28, 16, 1); s.beat("wood", [(lambda v: wood(86, v), "o......")], 140, 8, 1); s.beat("wood", [(lambda v: wood(79, v), "x.ox.x."), (lambda v: wood(72, v), ".o..o.o")], 196, 28, 1); s.beat("kk", [(lambda v: kkwaenggwari(v, damp=True), "X.xx.x.")], 196, 24, 1)
    for t in (0, 28, 84, 140, 196, 252, 308): s.put("gong", gong(40, 5.0, .9), t); s.put("cym", cymbal(2.4, .8), t)
    for t in (28, 196, 308): s.put("cym", cymbal(2.0, .8, True), t - 2.0 / s.spb)
    return s.mix(-15.5, 2.5)


def lullaby():
    """자장가: a mother sings it, a father hums it, and in the end the whole mountain knows it"""
    s = Song(67, 40 * 4, 6.0)
    for k, d, w, p in [("gay", -22, .36, .37), ("flute", -19.5, .42, .5), ("fid", -19.5, .38, .58), ("cel", -19, .34, .44), ("pf", -22.5, .36, .42), ("str", -22, .46, .5), ("cho", -23.5, .5, .5), ("bass", -25, .24, .5), ("harp", -26, .42, .68), ("bell", -27.5, .5, .64), ("brass", -24, .38, .46), ("gong", -34, .5, .5)]: s.ch(k, d, w, p)
    full(LULL, 32); full(LULL_B, 32); full(LULL_C, 32); full(LULL_BC, 32)
    i = prog("G:4 C/G:4"); a = prog(LULL_C, 8); a1 = prog(LULL_C, 40); b = prog(LULL_BC, 72); a2 = prog(LULL_C, 104); o = prog("C:4 G/B:4 Am7:4 D7sus4:4 C:4 G:4", 136); al = i + a + a1 + b + a2 + o
    m, m1, mb, m2 = mel(LULL, 8, .58), mel(LULL, 40, .7), mel(LULL_B, 72, .66), mel(LULL, 104, .8); clash("lullaby", m, a, 1); clash("lullaby", mb, b, 1)
    s.arp("gay", gayageum, i + a, [0, 2, 3, 4], .5, 43, .44, vib=0, accent=[1.1, .85, .95, .85]); s.arp("gay", gayageum, a1 + b, [0, 2, 3, 4], .5, 43, .36, vib=0, accent=[1.1, .85, .95, .85]); s.arp("gay", gayageum, a2 + o, [0, 2, 3, 4], .5, 43, .42, vib=0, accent=[1.1, .85, .95, .85])
    s.line("flute", daegeum, at(m, 0, 1, 12), seed=261, air=1.7, vib=26); s.notes("bell", bell, mel("-:2 D6:1 G6:1 | -:4", 0, .44), kind="glass")
    s.line("cel", cello, at(m1, 0, 1, -12), seed=262); s.line("fid", haegeum, mel("B4:2 C5:2 | D5:2 B4:2 | B4:2 E5:2 | G5:2 F#5:2 | G5:2 G5:2 | E5:2 F#5:2 | D5:2 E5:2 | C5:2 B4:2", 40, .42), seed=263, vib=28)
    s.notes("pf", piano, at(mb, 0, 1, 0, .85)); s.line("flute", daegeum, [(t, d, p, v) for t, d, p, v in at(mb, 0, 1, 12, .8) if t < 88], seed=264, air=1.5); s.line("fid", haegeum, [(t, d, p, v) for t, d, p, v in mb if t >= 88], seed=265, vib=34); s.arp("pf", piano, b, [0, 2, 3, 4, 3, 2, 3, 2], .5, 43, .3)
    s.line("fid", haegeum, at(m2, 0, 1, 12, .95), seed=266, vib=34); s.line("flute", daegeum, at(m2, 0, 1, 12, .8), seed=267); s.line("cel", cello, at(m2, 0, 1, 0, .8), seed=268); s.line("brass", horn, mel("G3:2 E4:2 | D4:2 B3:2 | B3:2 C4:2 | D4:2 D4:2 | D4:2 E4:2 | E4:2 D4:2 | D4:2 C4:2 | C4:2 B3:2", 104, .6), seed=269, voices=3); s.pad("cho", choir, a2, 4, 55, 74, .6, vow="a", a=.5, r=1.1)
    s.line("flute", daegeum, mel("E5:2 G5:1 E5:1 | D5:4 | C5:2 E5:1 C5:1 | D5:4", 136, .46), seed=270, air=1.5); s.notes("bell", bell, mel("-:4 | -:2 G6:2 | -:4 | -:2 C7:2 | -:2 E6:1 G6:1 | B6:4", 136, .42), kind="glass")
    s.pad("cho", choir, a1, 3, 52, 67, .36, vow="u", a=1.0, r=1.5); s.pad("str", strings, a1, 4, 48, 67, .28, a=1.1, r=1.6, bright=.8); s.pad("str", strings, b, 4, 50, 70, .42, a=.7, r=1.2); s.pad("str", strings, a2, 5, 50, 77, .62, a=.4, r=1.0); s.pad("str", strings, o, 4, 48, 69, .36, a=.9, r=1.8, bright=.85)
    s.bass("bass", cello, a1 + b + a2 + o, [(0, 4, 0)], 31, .46, line=True); s.arp("harp", harp, a2, [0, 1, 2, 3, 4, 5, 6, 5], .25, 55, .36); s.put("gong", gong(43, 6, .6), 104)
    return s.mix(-18.5, 3.1, 4800)


ALL = [hearth, snowfield, birch, summit, snownight, battle3, boss3, boss_voice, lullaby]
