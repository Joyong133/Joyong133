"""하늘연: the score. One main theme (first heard on the title screen) returns in many shapes.
usage: python music.py OUT_DIR [names...]"""
import subprocess
import sys
import time
import wave
from score import *

THEME_A = "A4:1.5 B4:.5 D5:1 | E5:2 D5:1 | F#5:1.5 E5:.5 D5:1 | B4:3 | A4:1.5 B4:.5 D5:1 | E5:1.5 F#5:.5 A5:1 | B5:1 A5:1 F#5:1 | E5:3"
THEME_B = "F#5:1.5 A5:.5 B5:1 | D6:2 B5:1 | A5:1.5 F#5:.5 E5:1 | F#5:2 D5:1 | E5:1.5 F#5:.5 E5:1 | D5:1 B4:1 D5:1 | E5:1 D5:1 B4:1 | D5:3"
CH_A = "D:3 A/C#:2 G/B:1 Bm7:3 Gmaj7:3 D/F#:3 A/C#:3 Gmaj7:3 A:3"
CH_B = "Bm7:3 G:3 D/F#:3 Bm7:3 Em7:3 G:3 Asus4:3 D:3"


def title():
    s = Song(80, 36 * 3)
    s.ch("gay", -23, .30, .34); s.ch("flute", -18.5, .34, .46); s.ch("fid", -21, .32, .62); s.ch("str", -23, .42); s.ch("bass", -25, .2); s.ch("harp", -27, .4, .66); s.ch("drum", -27, .32); s.ch("bell", -31, .5, .6)
    intro = prog("D:3 G/D:3 D:3 Gmaj7:3"); a = prog(CH_A, 12); b = prog(CH_B, 36); a2 = prog(CH_A, 60); o = prog("Bm7:3 Gmaj7:3 Em7:3 Asus4:3", 84); o2 = prog("D:3 G/D:3 D:3 Asus4:3", 96)
    al = intro + a + b + a2 + o + o2
    s.arp("gay", gayageum, al, [0, 2, 3, 4, 3, 2], .5, 50, .55, vib=0)
    m1 = mel(THEME_A, 12, .62); m2 = mel(THEME_B, 36, .74); m3 = mel(THEME_A, 60, .80); m4 = mel("D6:2 B5:1 | A5:1.5 F#5:.5 E5:1 | F#5:1 E5:1 D5:1 | E5:3 | D5:3 | -:3 | A4:1.5 B4:.5 D5:1 | E5:3", 84, .62)
    for n, c in [(m1, a), (m2, b), (m3, a2), (m4, o + o2)]: clash("title", n, c)
    s.line("flute", daegeum, m1 + m2 + m3 + m4, seed=3)
    s.line("fid", haegeum, mel("D5:3 | C#5:3 | B4:3 | D5:3 | F#5:3 | E5:3 | D5:2 F#5:1 | C#5:3", 60, .5) + mel("F#5:3 | D5:2 E5:1 | B4:3 | D5:2 E5:1", 84, .4), seed=5)
    s.pad("str", strings, intro + a, 4, 50, 69, .34, a=.8, r=1.2); s.pad("str", strings, b, 4, 52, 72, .5, a=.6, r=1.0); s.pad("str", strings, a2 + o, 5, 50, 76, .62, a=.45, r=1.0); s.pad("str", strings, o2, 4, 50, 69, .34, a=.8, r=1.2)
    s.bass("bass", cello, a + b + a2 + o, [(0, 3, 0)], 38, .6, line=True)
    s.arp("harp", harp, b + a2, [0, 1, 2, 3, 4, 5], .5, 62, .4)
    s.beat("drum", [(buk, "x.....o.....")], 36, 4, .5, g=.8); s.beat("drum", [(kung, "x..o..x..o.."), (deok, "....o......g")], 60, 6, .5, g=.8)
    s.notes("bell", bell, mel("F#6:3 | E6:3 | D6:3 | -:3 | F#6:3 | A6:3 | F#6:3 | E6:3", 60, .5), kind="celesta")
    return s.mix(-18.5, 2.9)


VA = "D5:3 E5:2 D5:1 | B4:2 D5:1 E5:3 | G5:3 E5:2 D5:1 | B4:3 A4:3 | B4:3 D5:2 E5:1 | D5:2 B4:1 A4:3 | G4:2 A4:1 B4:2 A4:1 | G4:6 | D5:3 E5:2 G5:1 | A5:2 G5:1 E5:3 | G5:2 A5:1 B5:2 A5:1 | G5:3 E5:3 | D5:2 E5:1 G5:2 E5:1 | D5:2 B4:1 A4:3 | B4:2 A4:1 G4:2 A4:1 | G4:6"
VAC = "G:6 Em7:6 Cadd9:6 G:3 D:3 G:6 D:6 C:6 G:6 G:6 Am7:6 Em7:6 C:6 Em7:6 D:6 G/B:3 D7sus4:3 G:6"
VB = "E5:3 D5:2 B4:1 | D5:2 E5:1 G5:3 | A5:3 G5:2 E5:1 | G5:3 D5:3 | E5:2 G5:1 A5:2 B5:1 | A5:2 G5:1 E5:3 | D5:2 E5:1 D5:2 B4:1 | A4:6 | B4:3 D5:2 E5:1 | G5:2 E5:1 D5:3 | E5:3 G5:2 A5:1 | B5:3 A5:3 | G5:2 E5:1 D5:2 B4:1 | A4:2 B4:1 D5:3 | B4:2 A4:1 G4:2 A4:1 | G4:6"
VBC = "Em:6 G:6 Am7:6 G/B:6 Em:6 Am7:6 G/B:6 D:6 G:6 Em7:6 C:6 G:3 D:3 Em:6 D:6 G/B:3 D7sus4:3 G:6"


def village():
    s = Song(288, 26 * 12)                       # eighth notes, 12/8 goodgeori
    s.ch("gay", -20, .24, .36); s.ch("flute", -19.5, .28, .52); s.ch("fid", -20.5, .26, .62); s.ch("jang", -22.5, .2, .5); s.ch("bass", -24, .14); s.ch("str", -27, .4); s.ch("comp", -26, .24, .64); s.ch("gong", -31, .4, .45); s.ch("shake", -33, .2, .6)
    i = prog("G:12 D7sus4:12"); a = prog(VAC, 24); b = prog(VBC, 24 + 96); a2 = prog(VAC, 24 + 192); al = i + a + b + a2
    ma = mel(VA, 24, .8); mb = mel(VB, 120, .72); mc = mel(VA, 216, .84); clash("village", ma, a, 2); clash("village", mb, b, 2)
    s.notes("gay", gayageum, ma); s.notes("gay", gayageum, [(t, d, p - 12, v * .6) for t, d, p, v in ma[::2]]); s.line("fid", haegeum, mb, seed=2); s.line("flute", daegeum, mel(VA[VA.index("D5:3 E5:2 G5:1"):], 24 + 48, .5) + mc, seed=4); s.notes("gay", gayageum, [(t, d, p, v * .8) for t, d, p, v in mc])
    s.line("fid", haegeum, mel("B4:6 | G4:6 | E5:6 | D5:3 F#5:3 | D5:6 | F#5:6 | E5:6 | D5:6 | B4:6 | C5:6 | B4:6 | C5:6 | B4:6 | F#5:6 | D5:3 C5:3 | B4:6", 216, .45), seed=8)
    s.arp("comp", pizz, al, [0, None, 2, 1, None, 2], 1, 55, .55); s.bass("bass", pizz, al, [(0, 3, 0), (3, 2, 7), (5, 1, 7), (6, 3, 0), (9, 3, 7)], 36, .8)
    s.pad("str", strings, b + a2, 4, 52, 70, .4, a=.3)
    G1 = [(kung, "x..x..x..x.."), (deok, "x.g..rx.g..r")]; s.beat("jang", G1, 0, 26, 1); s.beat("shake", [(shaker, "o.oo.oo.oo.o")], 24, 24, 1); s.beat("gong", [(lambda v: gong(50, 4, v), "o" + "." * 47)], 24, 6, 1); s.beat("gong", [(kkwaenggwari, "x..o..x.xo..")], 216, 8, 1, g=.5)
    return s.mix(-17.5, 1.8)


FA = "A4:1 B4:.5 D5:1.5 E5:1 | F#5:2 E5:1 D5:1 | B4:1 D5:.5 E5:1.5 D5:1 | A4:4 | A4:1 B4:.5 D5:1.5 E5:1 | F#5:1.5 A5:.5 F#5:1 E5:1 | D5:1 E5:.5 F#5:1.5 E5:1 | E5:4"
FAC = "D:4 D/F#:4 G:4 D:4 Bm7:4 D/F#:4 G:4 A:4"
FB = "F#5:1 A5:.5 B5:1.5 A5:1 | B5:1.5 D6:.5 B5:1 A5:1 | F#5:1 E5:.5 D5:1.5 E5:1 | F#5:4 | B4:1 D5:.5 E5:1.5 F#5:1 | A5:1.5 B5:.5 A5:1 F#5:1 | E5:1 F#5:.5 E5:1.5 D5:1 | D5:4"
FBC = "Bm7:4 G:4 D/F#:4 Bm7:4 G:4 D/F#:4 Em7:2 A7sus4:2 D:4"


def field():
    s = Song(100, 40 * 4)
    s.ch("pf", -22, .28, .42); s.ch("flute", -19, .32, .5); s.ch("gay", -22, .28, .34); s.ch("str", -23, .4); s.ch("vio", -20.5, .36, .6); s.ch("bass", -24, .16); s.ch("drum", -28, .25); s.ch("bell", -30, .45, .66)
    a = prog(FAC); b = prog(FBC, 32); c = prog("G:4 A/G:4 F#m7:4 Bm7:4", 64); a2 = prog(FAC, 80); b2 = prog(FBC, 112); o = prog("Gmaj7:4 D/F#:4 Em7:4 Asus4:4", 144); al = a + b + c + a2 + b2 + o
    s.arp("pf", piano, a + b, [0, 2, 3, 4, 5, 4, 3, 2], .5, 50, .42); s.arp("pf", piano, a2 + b2, [0, 3, 2, 4, 3, 5, 4, 3], .5, 50, .5); s.arp("pf", piano, c + o, [0, 2, 3, 4, None, 4, 3, None], .5, 50, .36)
    ma = mel(FA, 0, .6); mb = mel(FB, 32, .74); clash("field", ma, a); clash("field", mb, b)
    s.line("flute", daegeum, ma + mb, seed=6); s.notes("gay", gayageum, mel("B4:1 D5:.5 F#5:1.5 E5:1 | E5:1 C#5:.5 A4:2.5 | A4:1 C#5:.5 E5:1.5 F#5:1 | D5:4", 64, .8)); s.notes("gay", gayageum, mel("-:2 A5:.5 F#5:.5 D5:1 | -:4 | -:2 G5:.5 E5:.5 D5:1 | -:2 F#5:.5 E5:.5 D5:1", 80, .5) + mel("-:2 D5:.5 F#5:.5 A5:1 | -:4 | -:2 B5:.5 A5:.5 G5:1 | -:4", 96, .5))
    s.line("vio", lambda n, t, **k: haegeum(n, t, **k), mel(FA, 80, .62), seed=9, vib=30); s.line("flute", daegeum, mel(FB, 112, .8), seed=7); s.line("vio", haegeum, mel("D5:4 | D5:4 | A4:4 | B4:4 | D5:4 | F#5:4 | E5:2 C#5:2 | D5:4", 112, .42), seed=10, vib=26)
    s.pad("str", strings, b, 4, 52, 71, .4, a=.5, r=.9); s.pad("str", strings, c + a2, 4, 50, 72, .46, a=.5, r=.9); s.pad("str", strings, b2, 5, 50, 76, .6, a=.35, r=.9); s.pad("str", strings, o, 4, 50, 71, .36, a=.6, r=1.0)
    s.bass("bass", cello, b + c + a2 + b2 + o, [(0, 4, 0)], 36, .55, line=True); s.notes("bell", bell, mel("A5:4 | F#5:4 | B5:4 | -:4", 144, .5))
    s.beat("drum", [(kung, "x.....o.x..o...."), (shaker, "o.o.o.oxo.o.o.ox")], 80, 16, .25, g=.8); s.beat("drum", [(deok, "....o......o.g..")], 112, 7, .25, g=.6)
    return s.mix(-18, 2.4)


def south():
    s = Song(228, 32 * 9)                        # 세마치 9/8
    s.ch("fid", -18.5, .3, .56); s.ch("gay", -22, .28, .36); s.ch("flute", -20, .32, .44); s.ch("jang", -24.5, .22); s.ch("bass", -23.5, .18); s.ch("str", -24, .4); s.ch("pf", -25, .3, .5); s.ch("gong", -31, .45)
    A = "E5:3 D5:2 C5:1 D5:3 | E5:4 G5:2 E5:3 | D5:3 C5:2 A4:1 C5:3 | D5:6 -:3 | E5:3 G5:2 A5:1 G5:3 | E5:4 D5:2 C5:3 | A4:3 C5:2 D5:1 E5:3 | A4:9"; AC = "Am:9 C:9 F:9 G:9 C:9 F:9 Dm7:9 Am:9"
    B = "A5:3 G5:2 E5:1 G5:3 | A5:4 C6:2 A5:3 | G5:3 E5:2 D5:1 E5:3 | G5:6 E5:3 | D5:3 E5:2 G5:1 E5:3 | D5:4 C5:2 A4:3 | C5:3 D5:2 E5:1 D5:3 | A4:9"; BC = "Am:9 F:9 C:9 Em:9 G:9 F:9 Dm7:6 Em:3 Am:9"
    a = prog(AC); b = prog(BC, 72); a2 = prog(AC, 144); b2 = prog(BC, 216); m = mel(A, 0, .66); clash("south", m, a, 2); clash("south", mel(B), prog(BC), 2)
    s.line("fid", haegeum, m + mel(B, 72, .8), seed=11); s.line("flute", daegeum, mel(A, 144, .72), seed=12); s.line("fid", haegeum, mel(B, 216, .84), seed=13); s.line("flute", daegeum, mel("C5:9 | C5:6 F5:3 | E5:9 | B4:9 | B4:9 | A4:9 | F4:6 G4:3 | A4:9", 216, .5), seed=14)
    al = a + b + a2 + b2; s.arp("gay", gayageum, al, [0, 2, 3, 4, 3, 2, 3, 4, 3], 1, 45, .5, vib=0); s.arp("pf", piano, a2 + b2, [None, None, 3, None, 4, None, 5, None, 4], 1, 57, .4)
    s.bass("bass", cello, b + a2 + b2, [(0, 6, 0), (6, 3, 7)], 36, .55, line=True); s.pad("str", strings, b, 4, 50, 69, .4, a=.5, r=.9); s.pad("str", strings, a2, 4, 50, 69, .42, a=.5, r=.9); s.pad("str", strings, b2, 5, 48, 74, .58, a=.4, r=.9)
    s.beat("jang", [(kung, "x..x..x.."), (deok, "x..x.ox.g")], 72, 24, 1, g=.8); s.beat("gong", [(lambda v: gong(45, 5, v), "o" + "." * 35)], 0, 8, 1)
    return s.mix(-18, 2.3)


def north():
    s = Song(60, 20 * 4)
    s.ch("flute", -19, .46, .5); s.ch("bell", -24, .5, .62); s.ch("str", -23, .5); s.ch("harp", -25, .44, .36); s.ch("bass", -26, .3); s.ch("choir", -29, .55); s.ch("gong", -32, .6)
    c = prog("Em7:4 Em7:4 Cmaj7:4 Cmaj7:4 G:4 D:4 Cmaj7:4 Bm7:4 Em:4 Em7:4 Am7:4 Am7:4 Cmaj7:4 G:4 D:2 G/B:2 Am7:4 Bm7:4 Em:4 Em7:4 Em7:4")
    m = mel("-:4 | B4:3 D5:1 | E5:4 | -:1 G5:1.5 E5:.5 D5:1 | B4:4 | -:1 A4:1 B4:1 D5:1 | E5:3 D5:1 | B4:2 A4:2 | E4:4 | -:4 | E5:2 G5:2 | A5:3 G5:1 | E5:4 | -:1 D5:1 E5:1 G5:1 | A5:2 B5:2 | A5:1 G5:1 E5:2 | D5:2 B4:2 | E5:4 | -:4 | -:4", 0, .62); clash("north", m, c)
    s.line("flute", daegeum, m, seed=15, air=1.5, vib=36); s.arp("bell", bell, c, [2, None, 4, None, 3, None, 5, None, 4, None, 6, None, 5, 4, None, None], .25, 64, .42); s.pad("str", strings, c, 4, 47, 67, .34, a=1.2, r=1.8, bright=.8)
    s.arp("harp", harp, c, [0, None, 2, None, 3, None, 4, None], .5, 40, .5); s.bass("bass", cello, c, [(0, 4, 0)], 28 + 12, .4, line=True); s.pad("choir", choir, prog("Em7:8 Cmaj7:8 G:4 D:4 Cmaj7:4 Bm7:4 Em:8 Am7:8 Cmaj7:4 G:4 D:4 Am7:4 Bm7:4 Em:12"), 3, 60, 74, .4, vow="u", a=1.6, r=2.0)
    s.beat("gong", [(lambda v: gong(40, 6, v, .8, .8), "o" + "." * 15)], 0, 5, 1)
    return s.mix(-19.5, 3.6, 4600)


def west():
    s = Song(132, 48 * 3)
    s.ch("bell", -20.5, .32, .58); s.ch("pf", -23, .28, .42); s.ch("piz", -23.5, .22, .5); s.ch("str", -24.5, .4); s.ch("flute", -19.5, .3, .5); s.ch("gay", -22.5, .26, .34); s.ch("wood", -31, .22, .66); s.ch("fid", -21.5, .3, .6)
    A = "C5:2 D5:1 | F5:2 A5:1 | G5:1 F5:1 D5:1 | C5:3 | D5:2 F5:1 | G5:2 A5:1 | G5:3 | -:3 | C5:2 D5:1 | F5:2 A5:1 | C6:1 A5:1 G5:1 | F5:3 | G5:2 A5:1 | G5:1 F5:1 D5:1 | F5:3 | -:3"; AC = "F:3 F/A:3 Bb:3 F/C:3 Bb:3 Gm7:3 C:3 C7:3 F:3 Dm:3 F/A:3 Bb:3 Gm7:3 C7sus4:3 F:3 C7sus4:3"
    B = "A5:2 C6:1 | D6:2 C6:1 | A5:1 G5:1 F5:1 | G5:3 | A5:2 C6:1 | D6:1 C6:1 A5:1 | G5:1 A5:1 F5:1 | D5:3 | F5:2 G5:1 | A5:2 C6:1 | G5:2 F5:1 | D5:3 | C5:1 D5:1 F5:1 | G5:2 A5:1 | F5:3 | -:3"; BC = "Dm:3 Bb:3 F/A:3 C:3 Dm:3 Bb:3 Gm7:3 Bb:3 Bb:3 F/A:3 Gm7:3 Bb:3 F/C:3 C7sus4:3 F:3 F:3"
    a = prog(AC); b = prog(BC, 48); a2 = prog(AC, 96); m = mel(A, 0, .7); mb = mel(B, 48, .72); clash("west", m, a, 2); clash("west", mb, b, 2); al = a + b + a2
    s.notes("bell", bell, m, kind="music"); s.notes("bell", bell, [(t, d, p + 12, v * .4) for t, d, p, v in m], kind="celesta"); s.line("flute", daegeum, mb, seed=16, buzz=.2); s.notes("gay", gayageum, mel(A, 96, .8)); s.line("flute", danso, mel(A, 96, .55, 12), seed=17); s.notes("bell", bell, mel(A, 96, .4), kind="music")
    s.arp("pf", piano, al, [None, 3, 4], 1, 50, .42); s.arp("pf", piano, al, [None, 5, 5], 1, 50, .34); s.bass("piz", pizz, al, [(0, 1, 0)], 41, .85); s.arp("piz", pizz, b + a2, [None, None, None, 4, None, 3], .5, 53, .4)
    s.pad("str", strings, b, 4, 53, 72, .42, a=.4, r=.8); s.pad("str", strings, a2, 4, 53, 72, .4, a=.4, r=.8); s.line("fid", haegeum, mel("F5:3 | F5:3 | F5:3 | E5:3 | F5:3 | F5:3 | D5:3 | F5:3 | D5:3 | C5:3 | D5:3 | F5:3 | C5:3 | C5:3 | A4:3 | -:3", 48, .4), seed=18)
    s.beat("wood", [(lambda v: wood(86, v), "x..ox.x..o.."), (lambda v: wood(79, v), "...x.....x..")], 48, 24, .5, g=.7)
    return s.mix(-18.5, 2.2)


def east():
    s = Song(284, 32 * 10)                       # 엇모리 10/8 = 3+2+3+2
    s.ch("flute", -18.5, .34, .48); s.ch("gay", -22, .28, .34); s.ch("wood", -27, .28, .62); s.ch("jang", -25, .22); s.ch("str", -24, .42); s.ch("bass", -24, .18); s.ch("fid", -20.5, .3, .6); s.ch("mar", -26, .3, .68)
    A = "F#5:3 E5:2 D5:3 B4:2 | D5:3 E5:2 F#5:5 | A5:3 F#5:2 E5:3 D5:2 | E5:10 | F#5:3 E5:2 D5:3 B4:2 | A4:3 B4:2 D5:5 | E5:3 D5:2 B4:3 A4:2 | B4:10"; AC = "Bm7:10 G:10 D:10 A:10 Bm7:10 D/F#:10 Em7:10 Bm:10"
    B = "B5:3 A5:2 F#5:5 | E5:3 F#5:2 A5:5 | B5:3 D6:2 B5:3 A5:2 | F#5:10 | E5:3 F#5:2 A5:3 F#5:2 | E5:3 D5:2 B4:5 | D5:3 E5:2 D5:3 A4:2 | B4:10"; BC = "Bm7:10 D/F#:10 G:10 D:10 A:10 Em7:10 G:5 Asus4:5 Bm:10"
    a = prog(AC); b = prog(BC, 80); a2 = prog(AC, 160); b2 = prog(BC, 240); al = a + b + a2 + b2; m = mel(A, 0, .62); mb = mel(B, 80, .76); clash("east", m, a, 3); clash("east", mb, b, 3)
    s.line("flute", daegeum, m + mb, seed=19, air=1.4); s.line("fid", haegeum, mel(A, 160, .7), seed=20); s.line("flute", daegeum, mel(B, 240, .84), seed=21, air=1.3); s.line("fid", haegeum, mel("D5:10 | D5:10 | D5:10 | D5:10 | C#5:10 | B4:10 | B4:5 C#5:5 | B4:10", 240, .45), seed=22)
    s.arp("gay", gayageum, al, [0, 2, 3, 1, 3, 0, 2, 4, 3, 2], 1, 47, .56, vib=0, accent=[1.2, .8, .8, 1.1, .8, 1.15, .8, .8, 1.1, .8]); s.arp("mar", pizz, b + a2 + b2, [None, 5, None, 4, None, None, 5, None, 6, None], 1, 59, .5)
    s.bass("bass", cello, b + a2 + b2, [(0, 5, 0), (5, 5, 0)], 35, .5, line=True); s.pad("str", strings, b, 4, 50, 69, .38, a=.7, r=1.0); s.pad("str", strings, a2, 4, 50, 69, .42, a=.6, r=1.0); s.pad("str", strings, b2, 5, 50, 76, .56, a=.4, r=1.0)
    s.beat("wood", [(lambda v: wood(81, v), "x..o.x..o."), (lambda v: wood(88, v), "..o.x..o.x")], 0, 32, 1, g=.8); s.beat("jang", [(kung, "x....x...."), (deok, "x..g...x.o")], 80, 24, 1, g=.8)
    return s.mix(-18, 2.5)


def night():
    s = Song(64, 20 * 4)
    s.ch("pf", -19.5, .4, .48); s.ch("str", -25, .5); s.ch("flute", -23, .5, .58); s.ch("bell", -29, .55, .64); s.ch("bass", -27, .3); s.ch("harp", -27, .45, .36)
    c = prog("Bm7:4 Gmaj7:4 D:4 A:4 Bm7:4 Gmaj7:4 Em7:4 Bm:4 G:4 D/F#:4 Em7:4 F#m7:4 G:4 D/F#:4 Em7:4 Bm:4 Gmaj7:4 A:4 Bm7:4 Bm7:4")
    m = mel("F#5:2 E5:1 D5:1 | B4:4 | A4:1 B4:1 D5:2 | E5:4 | F#5:2 A5:1 F#5:1 | E5:2 D5:2 | B4:1 D5:1 E5:1 D5:1 | B4:4 | D5:1 E5:1 F#5:2 | A5:3 F#5:1 | E5:1 D5:1 B4:2 | A4:4 | B4:1 D5:1 E5:2 | F#5:2 E5:1 D5:1 | E5:2 D5:1 B4:1 | B4:4 | -:4 | -:4 | -:4 | -:4", 0, .56); clash("night", m, c)
    s.notes("pf", piano, m); s.arp("pf", piano, c, [0, 2, 3, 4, 3, 2, 3, 2], .5, 42, .28); s.pad("str", strings, c, 4, 50, 67, .3, a=1.4, r=1.8, bright=.75); s.line("flute", daegeum, mel("F#5:4 | D5:4 | -:4 | C#5:4", 32, .4) + mel("F#5:2 A5:2 | E5:4 | D5:2 E5:1 F#5:1 | B4:4", 64, .55), seed=24, air=1.6)
    s.notes("bell", bell, mel("-:3 B5:1 | -:4 | -:2 F#6:1 A6:1 | -:4 | -:3 F#6:1 | -:4 | -:2 G6:1 B6:1 | -:4", 0, .4) + mel("-:3 D6:1 | -:4 | -:2 B5:1 E6:1 | -:4 | -:3 G6:1 | -:4 | -:4 | -:2 D6:1 F#6:1", 32, .4)); s.bass("bass", cello, c, [(0, 4, 0)], 35, .36, line=True); s.arp("harp", harp, c, [None, None, None, None, 4, 5, 6, None], .5, 57, .32)
    return s.mix(-20.5, 3.3, 4200)


BA = "E5:3* E5:2 G5:1 E5:3 D5:3 | C5:3 D5:2 C5:1 A4:6 | C5:3* C5:2 D5:1 E5:3 G5:3 | E5:12 | A5:3* A5:2 G5:1 E5:3 G5:3 | A5:3 C6:2 A5:1 G5:6 | E5:3 G5:2 E5:1 D5:3 C5:3 | A4:12"
BAC = "Am:12 F:12 C:12 Em:12 Am:12 F:6 C:6 C:6 G:3 Am:3 Am:12"
BB = "D5:6 E5:3 G5:3 | A5:6 G5:6 | E5:6 G5:3 A5:3 | C6:6 A5:6 | D6:6 C6:3 A5:3 | G5:6 E5:6 | A5:3 G5:3 E5:3 D5:3 | E5:12"
BBC = "Dm:12 Am7:12 C:12 F:12 Dm:12 C:12 G:12 Em:12"


def battle():
    s = Song(414, 36 * 12, 3.0)                  # 자진모리
    s.ch("low", -20, .16); s.ch("fid", -18.5, .24, .58); s.ch("brass", -20.5, .26, .46); s.ch("buk", -20, .2); s.ch("jang", -22, .16, .44); s.ch("kk", -29, .22, .64); s.ch("str", -23, .32); s.ch("flute", -21, .28, .4); s.ch("geo", -22.5, .2, .36); s.ch("cym", -31, .35)
    i = prog("Am:12 Am:12 F:12 G:12"); a = prog(BAC, 48); b = prog(BBC, 144); k = prog("Am:12 Am:12 F:12 E5:12", 240); a2 = prog(BAC, 288); e = prog("F:12 G:12 Am:12 Em:12", 384); al = i + a + b + k + a2 + e
    m = mel(BA, 48, .78); mb = mel(BB, 144, .8); clash("battle", m, a, 3); clash("battle", mb, b, 3)
    s.line("fid", haegeum, m, seed=25, vib=30); s.line("brass", horn, mb, seed=26); s.line("fid", haegeum, mel(BB, 144, .5, 0), seed=27); s.line("fid", haegeum, mel(BA, 288, .84), seed=28); s.line("flute", daegeum, mel(BA, 288, .8, 0), seed=29); s.line("brass", horn, mel("A4:6 E4:6 | F4:6 C5:6 | G4:12 | B4:6 G4:6 | A4:6 E5:6 | F5:6 E5:6 | D5:6 B4:6 | A4:12", 288, .66), seed=30)
    s.line("brass", horn, mel("C5:6 A4:6 | B4:6 D5:6 | E5:12 | E4:6 B4:6", 384, .75), seed=31)
    pat = [(0, 1, 0), (1, 1, 0), (2, 1, 7), (3, 1, 12), (4, 1, 7), (5, 1, 0), (6, 1, 0), (7, 1, 0), (8, 1, 7), (9, 1, 12), (10, 1, 10), (11, 1, 7)]
    s.bass("low", spicc, al, pat, 33, .8); s.bass("low", spicc, a + b + a2 + e, [(0, 1, 12), (3, 1, 19), (6, 1, 12), (9, 1, 19)], 33, .6)
    s.bass("geo", geomungo, i + a + k + a2, [(0, 3, 0), (3, 2, 12), (6, 3, 0), (8, 1, 7), (9, 3, 12)], 33, .8)
    s.pad("str", strings, b + a2 + e, 4, 52, 74, .62, a=.14, r=.35, bright=1.2)
    J = [(kung, "X..x..x.xx.."), (deok, "X.ox.ox.x.xo")]; K = [(buk, "X..x..X.xx.x")]
    s.beat("jang", J, 0, 36, 1); s.beat("buk", K, 0, 4, 1, g=.8); s.beat("buk", K, 48, 16, 1); s.beat("buk", [(buk, "X.xx.xX.xX.x"), (daego, "X.....X.....")], 240, 4, 1); s.beat("buk", K, 288, 12, 1); s.beat("buk", [(daego, "X..........." + "......X.....")], 48, 6, 1, g=.8); s.beat("buk", [(daego, "X.....x.....")], 288, 12, 1, g=.8)
    s.beat("kk", [(kkwaenggwari, "X.ox.xX.xx.o")], 144, 8, 1); s.beat("kk", [(kkwaenggwari, "X.ox.xX.xx.o")], 240, 16, 1)
    for t in (48, 144, 288, 384): s.put("cym", cymbal(2.6, .9), t)
    s.put("cym", cymbal(1.6, .8, True), 288 - 1.6 / s.spb)
    return s.mix(-15.5, 1.6)


def boss():
    s = Song(150, 52 * 4, 4.0)                   # 휘모리
    s.ch("low", -20, .18); s.ch("brass", -18, .3, .48); s.ch("choir", -21, .42); s.ch("buk", -18.5, .22); s.ch("jang", -24.5, .16, .42); s.ch("str", -22, .34); s.ch("fid", -19, .34, .58); s.ch("gong", -27, .4); s.ch("cym", -30, .36); s.ch("kk", -30, .22, .64); s.ch("pf", -27, .3)
    A = "D4:4* | F4:3 G4:1 | A4:4* | G4:2 F4:2 | D4:4* | C4:3 D4:1 | F4:2 G4:2 | A4:4 | D5:3* C5:1 | A4:4 | G4:3 F4:1 | G4:2 A4:2 | D5:3* F5:1 | C5:2 A4:2 | G4:2 F4:2 | D4:4"; AC = "Dm:4 Bb:4 F:4 Gm:4 Bb:4 C:4 Bb:4 Asus4:2 A:2 Dm:4 F:4 Gm:4 C:4 Dm:4 F:4 Gm:4 Dm:4"
    B = "F5:3 G5:1 | A5:4 | G5:2 F5:2 | D5:4 | F5:3 G5:1 | C6:3 A5:1 | G5:2 F5:2 | A5:4 | D6:3 C6:1 | A5:4 | G5:3 F5:1 | D5:4 | C5:2 D5:2 | F5:2 G5:2 | F5:2 D5:2 | D5:4"; BC = "Bb:4 F/A:4 Gm:4 Dm:4 Bb:4 F/A:4 Gm:2 Bb:2 Asus4:2 A:2 Bb:4 F/A:4 Gm:4 Dm:4 C:2 Bb:2 F:2 C:2 Gm:2 Bb:2 Dm:4"
    i = prog("Dm:4 Dm:4 Bb:4 A:4"); a = prog(AC, 16); b = prog(BC, 80); a2 = prog(AC, 144); al = i + a + b + a2; m = mel(A, 16, .8); mb = mel(B, 80, .66); clash("boss", m, a, 2); clash("boss", mb, b, 2)
    s.line("brass", horn, m, seed=32, voices=4); s.line("brass", horn, [(t, d, p - 12, v * .8) for t, d, p, v in m], seed=33); s.line("fid", haegeum, mb, seed=34, vib=46); s.line("brass", horn, mel(A, 144, .9), seed=35, voices=4, bright=1.2); s.line("brass", horn, [(t, d, p + 12, v * .6) for t, d, p, v in mel(A, 144, .9)], seed=36); s.line("fid", haegeum, mel(A, 144 + 32, .8, 12)[:0] or mel("D6:3 C6:1 | A5:4 | G5:3 F5:1 | G5:2 A5:2 | D6:3 F6:1 | C6:2 A5:2 | G5:2 F5:2 | D5:4", 176, .7), seed=37)
    O = [(0, .5, 0), (.5, .5, 0), (1, .5, 3), (1.5, .5, 0), (2, .5, 5), (2.5, .5, 0), (3, .5, 7), (3.5, .5, 0)]
    s.bass("low", spicc, i + a + a2, O, 38, .9); s.bass("low", spicc, i + a + a2, [(x + .25, .25, 0) for x in range(4)], 38, .5); s.bass("low", spicc, b, [(0, .5, 0), (1, .5, 7), (1.5, .5, 12), (2, .5, 0), (3, .5, 7), (3.5, .5, 12)], 34, .66)
    s.pad("choir", choir, a[8:] , 4, 53, 72, .6, vow="a", a=.12, r=.5); s.pad("choir", choir, b, 4, 53, 74, .6, vow="o", a=.5, r=.9); s.pad("choir", choir, a2, 5, 50, 77, .85, vow="a", a=.1, r=.5)
    s.pad("str", strings, b, 5, 50, 74, .55, a=.4, r=.8); s.pad("str", strings, a2, 5, 50, 77, .7, a=.12, r=.4, bright=1.2); s.arp("pf", piano, b, [0, 2, 3, 4, 5, 4, 3, 2], .5, 50, .4)
    D = [(daego, "X...x...X.x....."), (buk, "X.xxx.X.x.xxX.x.")]; s.beat("buk", D, 0, 4, .25, g=.8); s.beat("buk", D, 16, 16, .25); s.beat("buk", [(daego, "x.......o......."), (kung, "x...x.o.x...x...")], 80, 16, .25, g=.8); s.beat("buk", D, 144, 16, .25)
    s.beat("jang", [(deok, "X.xxx.X.xxxxX.xx")], 16, 16, .25); s.beat("jang", [(deok, "x.oox.o.xooox.oo")], 80, 16, .25, g=.6); s.beat("jang", [(deok, "X.xxx.X.xxxxX.xx")], 144, 16, .25); s.beat("kk", [(kkwaenggwari, "X...x.x.X...x.xx")], 144, 16, .25)
    for t in (0, 16, 48, 80, 112, 144, 176): s.put("cym", cymbal(2.8, .9), t); s.put("gong", gong(38, 5, .9), t)
    s.put("cym", cymbal(2.4, .9, True), 144 - 2.4 / s.spb); s.put("cym", cymbal(2.4, .7, True), 80 - 2.4 / s.spb)
    return s.mix(-15, 2.0)


def dawn():
    s = Song(60, 12 * 4)
    s.ch("str", -22, .5); s.ch("gay", -22, .42, .38); s.ch("flute", -21.5, .5, .56); s.ch("bell", -29, .55, .62); s.ch("bass", -27, .3)
    c = prog("D:4 G/D:4 D:4 Gmaj7:4 Bm7:4 Gmaj7:4 Em7:4 Asus4:4 D:4 G/D:4 Bm7:4 Asus4:4"); s.pad("str", strings, c, 4, 50, 69, .32, a=1.6, r=2.0, bright=.85)
    g = mel("D4:.5 A4:.5 D5:1 -:2 | -:2 B4:.5 D5:.5 E5:1 | F#5:2 -:2 | -:1 D5:.5 E5:.5 B4:2 | F#4:.5 B4:.5 D5:1 -:2 | -:2 B4:1 D5:1 | E5:2 D5:1 B4:1 | A4:4 | D4:.5 A4:.5 D5:1 F#5:2 | -:2 E5:1 D5:1 | B4:2 A4:1 B4:1 | A4:4", 0, .62); clash("dawn", g, c, 2); s.notes("gay", gayageum, g)
    s.line("flute", daegeum, mel("A4:1.5 B4:.5 D5:2 | E5:4 | -:4 | -:4 | F#5:1.5 E5:.5 D5:2 | B4:4 | -:4 | -:4", 16, .45), seed=38, air=1.7); s.notes("bell", bell, mel("-:4 | -:3 A6:1 | -:4 | -:3 D6:1 | -:4 | -:4 | -:3 F#6:1 | -:4 | -:4 | -:3 A6:1 | -:4 | -:4", 0, .4)); s.bass("bass", cello, c, [(0, 4, 0)], 38, .32, line=True)
    return s.mix(-20.5, 3.4, 4600)


def still():
    s = Song(54, 12 * 4)
    s.ch("low", -23, .4); s.ch("choir", -23, .55); s.ch("flute", -21, .55, .52); s.ch("gong", -25, .55); s.ch("str", -26, .5); s.ch("bell", -31, .6, .6)
    c = prog("Dm:8 Bb:8 Gm:8 Asus4:4 A:4 Dm:8 Bb:4 Asus4:4"); s.pad("choir", choir, c, 4, 50, 67, .42, vow="u", a=2.0, r=2.4); s.pad("str", strings, c, 3, 62, 77, .26, a=2.2, r=2.4, bright=.7)
    m = mel("-:4 | A4:2 C5:1 D5:1 | F5:3 D5:1 | D5:4 | -:2 D5:1 F5:1 | G5:3 F5:1 | D5:2 A4:2 | A4:4 | -:4 | F5:2 G5:1 F5:1 | D5:4 | -:4", 0, .52); clash("still", m, c, 2); s.line("flute", daegeum, m, seed=39, air=1.9, vib=44); s.bass("low", cello, c, [(0, 8, 0)], 26 + 12, .5, line=True)
    s.beat("gong", [(lambda v: gong(33, 7, v, 1.0, .8), "x......." + "........"), (lambda v: daego(v, 44), "o......." + "o.......")], 0, 3, 1); s.notes("bell", bell, mel("-:6 A6:2 | -:6 F6:2 | -:6 D6:2 | -:8 | -:6 A6:2 | -:8", 0, .4), kind="glass")
    return s.mix(-20, 3.8, 4000)


def _full(s, at, up, v, full):
    """the theme with the whole band; up = transposition"""
    def tr(x): return [(t, d, [q + up for q in to], (b + up) % 12) for t, d, to, b in x]
    a = tr(prog(CH_A, at)); b = tr(prog(CH_B, at + 24)); c = a + b; m = mel(THEME_A, at, v, up) + mel(THEME_B, at + 24, v, up)
    s.line("flute", daegeum, m, seed=50 + at); s.line("fid", haegeum, [(t, d, p - 12 if p - up > 76 else p, q * .8) for t, d, p, q in m], seed=51 + at, vib=30); s.pad("str", strings, c, 5, 50, 77, .66, a=.3, r=.8, bright=1.1); s.bass("bass", cello, c, [(0, 2, 0), (2, 1, 7)], 38, .62, line=True)
    s.arp("harp", harp, c, [0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1], .25, 57, .4)
    if full:
        H = "F#4:3 | E4:3 | D4:3 | D4:2 B3:1 | A4:3 | A4:3 | B4:2 A4:1 | C#5:3 | D5:3 | B4:2 D5:1 | A4:3 | D5:3 | B4:3 | G4:2 B4:1 | A4:3 | A4:3"
        s.line("brass", horn, mel(H, at, v * .85, up), seed=52 + at); s.pad("choir", choir, c, 4, 57, 77, .55, vow="a", a=.4, r=.8); s.beat("drum", [(daego, "X....." + "x....."), (kung, "x..x.xx..x.x"), (deok, "x.g..xx.g..r")], at, 8, .5)
    return c


def ascend():
    s = Song(92, 40 * 3)
    for k, d, w, p in [("flute", -19.5, .32, .46), ("fid", -21, .3, .62), ("str", -20, .4, .5), ("bass", -23, .2, .5), ("harp", -26, .36, .68), ("brass", -20.5, .32, .44), ("choir", -23, .45, .5), ("drum", -21.5, .28, .5), ("gay", -23, .3, .34), ("cym", -29, .4, .5), ("gong", -29, .45, .5)]: s.ch(k, d, w, p)
    i = prog("D:3 A/C#:3 Bm7:3 Gmaj7:3"); s.arp("gay", gayageum, i, [0, 2, 3, 4, 3, 2], .5, 50, .6, vib=0); s.pad("str", strings, i, 4, 50, 72, .4, a=.8, r=1.0); s.line("flute", daegeum, mel("F#5:3 | E5:3 | D5:2 E5:1 | B4:3", 0, .5), seed=60)
    _full(s, 12, 0, .8, True); m = mel(THEME_A, 60, .9, 2); c = [(t, d, [q + 2 for q in to], (b + 2) % 12) for t, d, to, b in prog("D:3 A/C#:3 Bm7:3 Gmaj7:3 D/F#:3 A/C#:3 Gmaj7:3 A:3", 60)]
    s.line("flute", daegeum, m, seed=61); s.line("fid", haegeum, m, seed=62); s.line("brass", horn, [(t, d, p - 12, v * .9) for t, d, p, v in m], seed=63); s.pad("str", strings, c, 5, 50, 79, .74, a=.25, r=.8, bright=1.15); s.pad("choir", choir, c, 5, 55, 79, .7, vow="a", a=.3, r=.8); s.bass("bass", cello, c, [(0, 2, 0), (2, 1, 7)], 38, .66, line=True); s.arp("harp", harp, c, [0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1], .25, 57, .45); s.beat("drum", [(daego, "X....." + "x..x.."), (kung, "x..x.xx..x.x"), (deok, "x.g..xx.g..r")], 60, 4, .5)
    o = prog("E:3 A/E:3 E:3 Asus2:3 D:3 G/D:3 D:3 Asus4:3", 84); s.pad("str", strings, o, 4, 50, 74, .42, a=.6, r=1.2); s.arp("gay", gayageum, o, [0, 2, 3, 4, 3, 2], .5, 50, .55, vib=0); s.line("flute", daegeum, mel("G#5:2 F#5:1 | E5:3 | B4:1.5 C#5:.5 E5:1 | E5:3 | F#5:2 E5:1 | D5:3 | A4:1.5 B4:.5 D5:1 | E5:3", 84, .55), seed=64)
    pad = prog("D:3 G/D:3 Bm7:3 A:3", 108); s.pad("str", strings, pad, 4, 50, 72, .4, a=.6, r=1.0); s.arp("gay", gayageum, pad, [0, 2, 3, 4, 3, 2], .5, 50, .55, vib=0)
    for t in (12, 36, 60): s.put("cym", cymbal(3, .9), t); s.put("cym", cymbal(2.2, .8, True), t - 2.2 / s.spb); s.put("gong", gong(38, 5, .8), t)
    return s.mix(-17, 2.7)


def credits():
    s = Song(84, 56 * 3)
    for k, d, w, p in [("flute", -19.5, .34, .46), ("fid", -20.5, .32, .6), ("str", -21, .42, .5), ("bass", -24, .2, .5), ("harp", -26, .38, .68), ("brass", -22, .34, .44), ("choir", -25, .48, .5), ("drum", -23.5, .28, .5), ("gay", -22, .3, .34), ("pf", -20.5, .34, .48), ("cym", -31, .4, .5), ("bell", -29, .5, .62)]: s.ch(k, d, w, p)
    a = prog(CH_A); b = prog(CH_B, 24); s.notes("pf", piano, mel(THEME_A, 0, .55) + mel(THEME_B, 24, .62)); s.arp("pf", piano, a + b, [0, 2, 3, 4, 3, 2], .5, 45, .32); s.pad("str", strings, b, 4, 50, 69, .32, a=.9, r=1.2); s.notes("bell", bell, mel("-:3 | -:2 A5:1 | -:3 | -:2 F#5:1 | -:3 | -:2 E6:1 | -:3 | A5:3", 0, .4))
    a2 = prog(CH_A, 48); s.arp("gay", gayageum, a2, [0, 2, 3, 4, 3, 2], .5, 50, .55, vib=0); s.line("fid", haegeum, mel(THEME_A, 48, .7), seed=70); s.pad("str", strings, a2, 4, 50, 72, .44, a=.6, r=1.0); s.bass("bass", cello, a2, [(0, 3, 0)], 38, .5, line=True); s.beat("drum", [(kung, "x..o..x..o.."), (deok, "....o......g")], 48, 4, .5, g=.8)
    _full(s, 72, 0, .84, True)
    for t in (72, 96): s.put("cym", cymbal(3, .8), t); s.put("cym", cymbal(2.2, .7, True), t - 2.2 / s.spb)
    o = prog("Gmaj7:3 A:3 F#m7:3 Bm7:3 Em7:3 G/A:3 D:3 D:3 Gmaj7:3 A:3 F#m7:3 Bm7:3 G:3 Asus4:3 D:3 D:3", 120); s.pad("str", strings, o, 4, 50, 72, .42, a=.6, r=1.2); s.arp("gay", gayageum, o, [0, 2, 3, 4, 3, 2], .5, 50, .5, vib=0); s.line("flute", daegeum, mel("B5:2 A5:1 | E5:3 | A5:1.5 F#5:.5 E5:1 | D5:3 | E5:1.5 F#5:.5 E5:1 | D5:2 B4:1 | D5:3 | -:3", 120, .56), seed=71); s.notes("pf", piano, mel("B5:2 A5:1 | E5:3 | A5:1.5 F#5:.5 E5:1 | D5:3 | B4:1 D5:1 E5:1 | D5:2 E5:1 | D5:3 | -:3", 144, .5)); s.bass("bass", cello, o, [(0, 3, 0)], 38, .42, line=True)
    return s.mix(-18, 2.9)


def journey():
    """the sky ship under sail: the theme in a rolling six"""
    s = Song(276, 40 * 6, 4.0)
    for k, d, w, p in [("gay", -21.5, .26, .35), ("flute", -19.5, .3, .48), ("fid", -20, .3, .6), ("str", -21.5, .4, .5), ("bass", -23.5, .18, .5), ("harp", -26.5, .36, .68), ("brass", -20.5, .32, .44), ("drum", -22, .26, .5), ("shake", -33, .2, .62), ("cym", -30, .4, .5), ("choir", -27, .5, .5)]: s.ch(k, d, w, p)
    A = "A4:2 B4:1 D5:3 | E5:3 D5:2 E5:1 | F#5:3 E5:2 D5:1 | B4:6 | A4:2 B4:1 D5:3 | E5:2 F#5:1 A5:3 | B5:3 A5:2 F#5:1 | E5:6"; AC = "D:6 A/C#:6 Bm7:6 Gmaj7:6 D/F#:6 A/C#:6 Gmaj7:6 A:6"
    B = "F#5:2 A5:1 B5:3 | D6:3 B5:2 A5:1 | A5:3 F#5:2 E5:1 | F#5:6 | E5:2 F#5:1 A5:3 | B5:2 A5:1 F#5:3 | E5:3 D5:2 E5:1 | D5:6"; BC = "Bm7:6 G:6 D/F#:6 Bm7:6 Em7:6 G:6 A7sus4:6 D:6"
    C = "D5:3 F5:2 E5:1 | E5:3 G5:2 E5:1 | F#5:6 | A5:4 F#5:2 | D5:3 F5:2 E5:1 | E5:2 F5:1 G5:3 | A5:6 | A5:4 -:2"; CC = "Bb:6 C:6 D:6 D/F#:6 Bb:6 C:6 Asus4:6 A:6"
    i = prog("D:6 G/D:6 D:6 Asus4:6"); a = prog(AC, 24); b = prog(BC, 72); c = prog(CC, 120); a2 = prog(AC, 168); o = prog("D:6 G/D:6 D:6 Asus4:6", 216); al = i + a + b + c + a2 + o
    ma, mb, mc, m2 = mel(A, 24, .7), mel(B, 72, .78), mel(C, 120, .8), mel(A, 168, .88)
    for q, h in ((ma, a), (mb, b), (mc, c)): clash("journey", q, h, 2)
    s.arp("gay", gayageum, al, [0, 2, 3, 4, 3, 2], 1, 50, .55, vib=0, accent=[1.15, .85, .85, 1.05, .85, .85]); s.arp("harp", harp, b + c + a2, [0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1], .5, 57, .4)
    s.line("flute", daegeum, ma, seed=80); s.line("fid", haegeum, mb, seed=81, vib=30); s.line("flute", daegeum, mel("D5:6 | B4:6 | A4:6 | D5:6 | B4:6 | D5:6 | A4:3 C#5:3 | D5:6", 72, .5), seed=82); s.line("brass", horn, [(t, d, p - 12, v) for t, d, p, v in mc], seed=83, voices=3); s.line("fid", haegeum, mc, seed=84)
    s.line("flute", daegeum, m2, seed=85); s.line("fid", haegeum, m2, seed=86, vib=30); s.line("brass", horn, mel("F#4:6 | E4:6 | D4:6 | D4:3 G4:3 | A4:6 | A4:3 C#5:3 | D5:6 | C#5:6", 168, .74), seed=87)
    s.line("flute", daegeum, mel("F#5:3 E5:2 D5:1 | B4:6 | F#5:3 E5:2 A5:1 | E5:6", 216, .5), seed=88)
    s.pad("str", strings, i + a, 4, 50, 70, .36, a=.6, r=1.0); s.pad("str", strings, b, 4, 52, 73, .5, a=.4, r=.9); s.pad("str", strings, c, 5, 50, 75, .6, a=.25, r=.7, bright=1.1); s.pad("str", strings, a2, 5, 50, 77, .68, a=.2, r=.7, bright=1.1); s.pad("str", strings, o, 4, 50, 70, .4, a=.5, r=1.0); s.pad("choir", choir, c + a2, 4, 57, 76, .5, vow="a", a=.3, r=.8)
    s.bass("bass", cello, a + b + c + a2 + o, [(0, 3, 0), (3, 3, 7)], 38, .6, line=True); s.bass("bass", pizz, a + b + c + a2, [(0, 2, 0), (3, 2, 7), (5, 1, 0)], 38, .6)
    s.beat("shake", [(shaker, "o.xo.x")], 24, 32, 1); s.beat("drum", [(kung, "x..o.."), (deok, "..o..x")], 24, 8, 1, g=.7); s.beat("drum", [(kung, "x..x.o"), (deok, "..xg.x")], 72, 8, 1, g=.8); s.beat("drum", [(buk, "X..x.xX.xx.x"), (daego, "X...........")], 120, 4, 1, g=.9); s.beat("drum", [(buk, "X..x.xX.xx.x"), (daego, "X.....x....."), (deok, "x.oxoxx.oxxr")], 168, 4, 1)
    for t in (72, 120, 168): s.put("cym", cymbal(2.6, .8), t); s.put("cym", cymbal(1.8, .7, True), t - 1.8 / s.spb)
    return s.mix(-17, 2.4)


ALL = [title, village, field, south, north, west, east, night, battle, boss, dawn, still, ascend, credits, journey]


def save(y, path, q=4):
    """24 bit wave through ffmpeg into ogg"""
    w = path[:-4] + ".wav"
    with wave.open(w, "wb") as f:
        f.setnchannels(y.shape[1] if y.ndim == 2 else 1); f.setsampwidth(2); f.setframerate(SR)
        d = np.random.default_rng(1).random(y.shape) - 0.5
        f.writeframes(np.clip(y * 32767 + d, -32768, 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis", "-q:a", str(q), "-map_metadata", "-1", path], check=True)
    import os
    os.remove(w)


if __name__ == "__main__":
    out = sys.argv[1]
    want = sys.argv[2:]
    for f in ALL:
        if want and f.__name__ not in want:
            continue
        t = time.time()
        y = f()
        save(y, "%s/%s.ogg" % (out, f.__name__))
        print("%-8s %5.1f s  loud %5.1f dB  peak %.2f  made in %.0f s" % (f.__name__, len(y) / SR, loud(y), np.abs(y).max(), time.time() - t), flush=True)
