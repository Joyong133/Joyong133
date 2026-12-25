"""Premium 2+1 express coach: seat and cabin shell"""
from cabin_lib import *
M = mat
DARK = lambda: M('leather_dark', LEATHER, (.060, .046, .040), .48); TAN = lambda: M('leather_tan', LEATHER, (.36, .265, .185), .52); CLOTH = lambda: M('cover', FABRIC, (.74, .74, .72), .9)
BLK = lambda: M('pl_black', PLASTIC, (.022, .022, .024), .45); GRY = lambda: M('pl_grey', PLASTIC, (.15, .15, .155), .5); LGT = lambda: M('pl_light', PLASTIC, (.50, .475, .43), .45); IVO = lambda: M('pl_ivory', PLASTIC, (.62, .59, .53), .42)
CHR = lambda: M('chrome', METAL, (.62, .62, .63), .22, 1.); STL = lambda: M('steel', METAL, (.36, .36, .37), .4, 1.); RED = lambda: M('red', PLASTIC, (.55, .02, .015), .35); YEL = lambda: M('yellow', PLASTIC, (.75, .50, .02), .4)
WINE = lambda: M('curtain', VELOUR, (.150, .030, .036), .95); GOLD = lambda: M('gold', FABRIC, (.42, .28, .09), .6); FELTC = lambda: M('ceiling', FELT, (.56, .535, .48), .95); WALLF = lambda: M('wallfab', FELT, (.24, .215, .185), .95); FLOOR = lambda: M('floor', WOOD, (.235, .150, .092), .38); AISLE = lambda: M('aisle', RUBBER, (.075, .072, .070), .6); LED = lambda: M('led', PLASTIC, (1., .93, .82), .5, 0, 1.); BLUE = lambda: M('ledblue', PLASTIC, (.12, .32, 1.), .5, 0, 1.)
def rot(ax, deg): return Matrix.Rotation(math.radians(deg), 4, ax)
def seat(left_arm=True, right_arm=True):
    """origin: floor below the hip point, facing +Y"""
    g = 'seat'; W = .50
    # plinth, rails and shroud
    box((0, .20, .135), (.36, .30, .20), BLK(), .02, 2, group=g, taper=(1.1, 1.15)); box((0, .20, .02), (.44, .46, .035), GRY(), .008, 2, group=g)
    # cushion: slight rise towards the front
    T = Matrix.Translation((0, .235, .335)) @ rot('X', 5); warp = lambda p, u, v: Vector((p.x, p.y, p.z - .035 * max(0, v) ** 4 - .012 * (1 - u * u) * (1 - v * v)))
    pillow(W, .53, .115, T, DARK(), (-.60, .60), (-.55, -.12, .31, .70), wing=.022, wingp=.66, mi=TAN(), insert=(.60, -.98, .70), warp=warp, tb=.06, group=g)
    box((0, .215, .285), (.45, .42, .05), BLK(), .015, 2, R=rot('X', 5).to_3x3(), group=g)
    # leg rest folded under the front edge
    T = Matrix.Translation((0, .475, .235)) @ rot('X', -77); pillow(.44, .23, .045, T, DARK(), (-.60, .60), (0.,), seam=.006, bulge=.006, mi=TAN(), insert=(.60, -.9, .9), n=(9, 7), group=g)
    # backrest
    rec = 11; B = Matrix.Translation((0, -.005, .40)) @ rot('X', rec); BT = B @ Matrix.Translation((0, -.035, .325)) @ rot('X', 90) @ Matrix.Scale(-1, 4, (0, 0, 1)) @ Matrix.Scale(1, 4)
    BT = B @ Matrix(((1, 0, 0, 0), (0, 0, 1, -.035), (0, 1, 0, .325), (0, 0, 0, 1)))
    lum = lambda p, u, v: Vector((p.x * (1 - .05 * max(0, v)), p.y, p.z + .020 * math.exp(-((v + .52) / .32) ** 2) * (1 - u * u) - .010 * math.exp(-((v - .15) / .4) ** 2)))
    pillow(W, .67, .085, BT, DARK(), (-.60, .60), (-.62, -.30, .02, .34, .66), wing=.040, wingp=.64, mi=TAN(), insert=(.60, -.96, .97), warp=lum, tb=.05, group=g, n=(13, 19))
    # winged headrest with white cover
    HT = B @ Matrix(((1, 0, 0, 0), (0, 0, 1, -.030), (0, 1, 0, .765), (0, 0, 0, 1))); hw = lambda p, u, v: Vector((p.x * .99, p.y + .012 * (1 - u * u) * max(0, v), p.z + .030 * max(0, abs(u) - .58) ** 1.3 / .42 ** 1.3 * 1.5))
    pillow(.47, .27, .085, HT, DARK(), (-.62, .62), (), bulge=.010, warp=hw, tb=.052, group=g, n=(13, 9))
    pillow(.47, .27, .085, HT, CLOTH(), (-.62, .62), (), bulge=.010, seam=.007, warp=lambda p, u, v: hw(Vector((p.x, p.y, max(p.z, 0))), u, v) * 1 + Vector((0, .003, (.0035 + .0012 * math.sin(u * 31) * max(0, .2 - v)) if p.z > 0 else p.z * 1.10 - .003)), tb=.0555, back=True, vr=(-.42, 1), ur=(-.60, .60), group=g, n=(13, 9))
    # rear shell
    def ring(z, w, d, r=.035, n=5):
        q = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(n + 1): a = math.radians(a0 + 90 * k / n); q.append(B @ Vector((sx * (w / 2 - r) + r * math.cos(a), sy * (d / 2 - r) - .085 + r * math.sin(a), z)))
        return q
    loft([ring(z, w, d) for z, w, d in ((-.02, .30, .05), (-.012, .40, .075), (.03, .455, .085), (.30, .465, .085), (.60, .455, .080), (.655, .42, .070), (.67, .30, .04))], GRY(), True, True, group=g, angle=50)
    # back panel trim, magazine net, handle, footrest
    P = lambda x, y, z: B @ Vector((x, y - .128, z)); R3 = rot('X', rec).to_3x3()
    box(P(0, -.004, .47), (.36, .010, .26), BLK(), .012, 2, R=R3, group=g)
    net = M('net', FABRIC, (.030, .030, .032), .95); grid([[P(x, -.012 - .032 * math.cos(x / .19 * math.pi / 2) ** .5 * (1 - abs(2 * k / 6 - .9) ** 3 * .9), .085 + .20 * k / 6) for x in np.linspace(-.185, .185, 13)] for k in range(7)], net, None, g)
    tube([P(x, -.012 - .034 * math.cos(x / .19 * math.pi / 2) ** .5, .287) for x in np.linspace(-.187, .187, 13)], .006, BLK(), 6, g)
    tube(smoothpath([P(-.13, .02, .625), P(-.13, -.028, .64), P(.13, -.028, .64), P(.13, .02, .625)], .03, 4), .010, BLK(), 8, g)
    tube(smoothpath([(-.17, -.08, .16), (-.17, -.24, .115), (.17, -.24, .115), (.17, -.08, .16)], .04, 4), .010, STL(), 8, g); box((0, -.243, .118), (.30, .035, .016), BLK(), .005, 2, group=g)
    # arm rests
    for s, on in ((-1, left_arm), (1, right_arm)):
        if not on: continue
        x = s * .285; box((x, .115, .625), (.062, .39, .042), DARK(), .018, 3, group=g); box((x, .10, .590), (.050, .36, .034), BLK(), .010, 2, group=g); box((x, -.035, .47), (.040, .12, .25), GRY(), .014, 2, R=rot('X', 14).to_3x3(), group=g)
        box((x + s * -.0265, .20, .600), (.006, .05, .018), CHR(), .002, 1, group=g)
    # seat belt
    bw = .046
    for s in (-1, 1):
        pts = [Vector((s * .232, -.02, .36)), Vector((s * .222, .03, .435)), Vector((s * .17, .09, .452)), Vector((s * .10, .13, .452))]; grid([[p + Vector((0, -bw / 2, 0)) + Vector((0, 0, .004)), p + Vector((0, bw / 2, 0)) + Vector((0, 0, .004))] for p in pts], M('belt', FABRIC, (.045, .045, .048), .8), None, g)
    box((-.075, .135, .462), (.058, .046, .020), BLK(), .006, 2, group=g); box((-.075, .135, .4735), (.030, .022, .003), RED(), .001, 1, group=g); box((.082, .13, .460), (.040, .040, .004), CHR(), .001, 1, group=g)
# ---------------------------------------------------------------------------------------------- cabin
HW = 1.19; YB = -5.22; SILL = .66; TOP = 1.52; PIL = [4.15, 2.62, 1.09, -.44, -1.97, -3.50, -5.03]
ROWS = [3.15 - .985 * k for k in range(8)]
SEATS = [(x, y, la, ra) for y in ROWS for x, la, ra in ((-.870, 1, 1), (-.300, 0, 1), (.845, 1, 1))] + [(x, -4.62, la, 1) for x, la in ((-.870, 1), (-.300, 0), (.275, 0), (.850, 0))]
def cabin():
    # floor: raised seat platforms with timber vinyl, sunk aisle
    yf = 4.02
    extr([(-1.17, 0), (-.012, 0)], YB, yf, FLOOR()); extr([(.52, 0), (1.17, 0)], YB, yf, FLOOR())
    for a, b in ((-.012, 1), (.52, -1)): extr([(a, .001), (a + .018 * b, .001), (a + .022 * b, -.003), (a + .022 * b, -.09)], YB, yf, STL(), flip=b < 0)
    extr([(.008, -.09), (.50, -.09)], -4.10, yf + .1, AISLE()); extr([(-.012, 0), (.52, 0)], YB, -4.10, FLOOR()); obj('riser', [(.008, -4.10, -.09), (.50, -4.10, -.09), (.50, -4.10, 0), (.008, -4.10, 0)], [(3, 2, 1, 0)], STL())
    # side walls: duct, fabric panel, sill ledge
    for s in (False, True):
        k = -1 if s else 1; yw = 4.15 if not s else 4.60
        extr([(1.085, 0), (1.085, .135), (1.10, .155), (1.165, .17)], YB, yw, GRY(), s); extr([(1.165, .17), (1.172, .60)], YB, yw, WALLF(), s)
        extr([(1.172, .600), (1.150, .612), (1.136, .630), (1.136, .648), (1.146, .660), (1.215, .668), (1.235, .668)], YB, 4.15, IVO(), s, angle=60)
        for y in np.arange(-5.0, 4.0, .11):
            if not s or True: box((k * 1.0835, y, .075), (.004, .085, .010), BLK(), 0, group='shell')
        # header above the glass and curtain rail
        extr([(1.235, 1.515), (1.200, 1.520), (1.172, 1.535), (1.165, 1.60)], YB, 4.15, IVO(), s, flip=True, angle=60); extr([(1.158, 1.545), (1.158, 1.558), (1.146, 1.558), (1.146, 1.545)], YB, 4.12, STL(), s, closed=True, cap=True)
        # pillars
        for y in PIL:
            z0, z1 = .665, 1.52; prof = [(1.235, -.050), (1.196, -.046), (1.182, -.032), (1.180, 0), (1.182, .032), (1.196, .046), (1.235, .050)]; loft([[Vector((k * x, y + d, z)) for x, d in prof] for z in (z0, z1)], IVO(), flip=not s, angle=70)
        # black ceramic frit border around each pane, just outside the trim
        for a, b in zip(PIL, PIL[1:]):
            for (y0, y1, zz0, zz1) in ((b + .045, a - .045, .665, .700), (b + .045, a - .045, 1.485, 1.53), (b + .045, b + .075, .70, 1.485), (a - .075, a - .045, .70, 1.485)): obj('frit', [(k * 1.236, y0, zz0), (k * 1.236, y1, zz0), (k * 1.236, y1, zz1), (k * 1.236, y0, zz1)], [(0, 1, 2, 3) if s else (3, 2, 1, 0)], BLK(), False)
        # curtains: gathered at the pillars, tied
        for i, y in enumerate(PIL):
            for d in ((-1, 1) if 0 < i < len(PIL) - 1 else ((-1,) if i == 0 else (1,))):
                ww = .17; nz, nx = 11, 37; rng = np.random.default_rng(i * 7 + d + 40 * s + 9); ph = rng.random() * 6; P = []
                for a in range(nz):
                    z = .705 + (1.545 - .705) * a / (nz - 1); tie = math.exp(-((z - 1.02) / .13) ** 2); w = ww * (1 - .50 * tie); amp = .013 * (1 - .35 * tie); r = []
                    for b in range(nx): q = b / (nx - 1); r.append(Vector((k * (1.152 + amp * math.sin(q * 2 * math.pi * 6 + ph + .3 * math.sin(z * 5)) + .010 * math.sin(q * 9 + z * 4)), y + d * (.028 + q * w), z)))
                    P.append(r)
                grid(P, WINE(), [[(b / (nx - 1) * .55 / TILE[VELOUR], a / (nz - 1) * .84 / TILE[VELOUR]) for b in range(nx)] for a in range(nz)], flip=(d > 0) ^ s)
                yc = y + d * (.028 + ww * .25); tube([(k * (1.152 + .024 * math.cos(t)), yc + ww * .27 * math.sin(t), 1.02 + .012 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], .009, GOLD(), 6, closed=True)
        # overhead rack: moulded tray with rounded lip, service underside
        rk = [(1.165, 1.60), (1.150, 1.612), (.800, 1.585), (.730, 1.590), (.694, 1.612), (.686, 1.645), (.690, 1.690), (.704, 1.716), (.722, 1.716), (.734, 1.700), (.738, 1.655), (.760, 1.635), (1.160, 1.655), (1.175, 1.700), (1.172, 1.900)]; y1 = 3.95
        extr(rk, YB, y1, LGT(), s, flip=True, angle=50); obj('rackend', [(k * x, y1, z) for x, z in rk[:13]], [tuple(range(13)) if s else tuple(range(13))[::-1]], LGT())
        extr([(.6835, 1.640), (.6815, 1.655), (.6835, 1.670)], YB, y1, CHR(), s, flip=True)
        # ceiling side cove with LED strip
        extr([(1.172, 1.900), (1.00, 1.935), (.76, 1.945)], YB, 4.15, FELTC(), s, flip=True); extr([(.76, 1.945), (.745, 1.955), (.72, 1.955), (.705, 1.945)], YB, 4.15, LGT(), s, flip=True); extr([(.742, 1.952), (.723, 1.952)], YB + .1, 4.05, LED(), s, flip=True)
        # service units per row
        for j, y in enumerate(ROWS + [-4.62]):
            yy = y + .16; zz = 1.592; c = .93 if not s else .90; tl = rot('Y', k * -4.4).to_3x3(); box((k * c, yy, zz + .003), (.30, .30, .022), IVO(), .010, 2, R=tl)
            for dx in ((-.075, .075) if s else (0,)):
                X_ = k * c + dx; cyl((X_, yy + .085, zz - .010), .030, .012, GRY(), seg=20); cyl((X_, yy + .085, zz - .018), .021, .008, BLK(), seg=16); [box((X_, yy + .085 + q, zz - .0225), (.036, .003, .004), GRY(), 0) for q in (-.012, -.004, .004, .012)]
                cyl((X_, yy + .005, zz - .010), .024, .010, CHR(), seg=20); cyl((X_, yy + .005, zz - .0155), .018, .002, M('readlamp', PLASTIC, (1., .95, .85), .3, 0, .0), seg=16, bevel=0); cyl((X_, yy - .055, zz - .010), .009, .008, M('btn', PLASTIC, (.75, .74, .70), .4), seg=12, bevel=.001)
            box((k * c, yy - .105, zz - .008), (.11, .045, .004), BLK(), .003, 1)
        # grab rail under the rack lip front
        tube(smoothpath([(k * .66, y1 - .05, 1.60), (k * .655, y1 - .05, 1.56), (k * .655, y1 - .60, 1.56), (k * .66, y1 - .60, 1.60)], .03, 4), .011, STL(), 8)
    # centre ceiling
    extr([(-.705, 1.945), (-.60, 1.962), (-.33, 1.975), (-.31, 1.985), (-.29, 1.985), (-.27, 1.975), (.27, 1.975), (.29, 1.985), (.31, 1.985), (.33, 1.975), (.60, 1.962), (.705, 1.945)], YB, 4.15, FELTC(), flip=True, angle=40)
    for x in (-.30, .30): extr([(x - .009, 1.9845), (x + .009, 1.9845)], YB + .1, 4.05, LED(), flip=True)
    for y in (2.30, -2.55): # roof hatches (emergency exits)
        box((0, y, 1.968), (.50, .56, .022), LGT(), .016, 3); box((0, y, 1.955), (.42, .48, .012), IVO(), .012, 2); box((0, y - .13, 1.944), (.17, .045, .018), RED(), .008, 2)
    for y in (1.0, -1.0, -3.9):
        for x in (-.49, .49): cyl((x, y, 1.966), .062, .008, BLK(), seg=24)
    # rear wall with window
    obj('rear', [(-1.17, YB, 0), (1.17, YB, 0), (1.17, YB, .98), (-1.17, YB, .98), (-1.17, YB, 1.55), (1.17, YB, 1.55), (1.17, YB, 1.99), (-1.17, YB, 1.99), (-1.02, YB, .98), (1.02, YB, .98), (1.02, YB, 1.55), (-1.02, YB, 1.55)], [(0, 1, 2, 9, 8, 3), (4, 11, 10, 5, 6, 7), (3, 8, 11, 4), (9, 2, 5, 10)], WALLF(), False)
    for (a, b) in (((-1.02, .98), (1.02, .98)), ((1.02, .98), (1.02, 1.55)), ((1.02, 1.55), (-1.02, 1.55)), ((-1.02, 1.55), (-1.02, .98))): tube([(a[0], YB + .005, a[1]), (b[0], YB + .005, b[1])], .014, BLK(), 8)
    box((0, YB + .10, .86), (2.2, .20, .05), IVO(), .015, 2)
    front()
def front():
    zc = -.42; yd = 4.13
    # step wall between saloon and cockpit, cockpit floor, stairwell
    obj('fwall', [(-1.17, 4.02, 0), (.008, 4.02, 0), (.008, 4.02, zc), (-1.17, 4.02, zc)], [(0, 1, 2, 3)], WALLF()); obj('fw2', [(.52, 4.02, 0), (1.17, 4.02, 0), (1.17, 4.02, -1.0), (.52, 4.02, -1.0)], [(0, 1, 2, 3)], WALLF())
    extr([(-1.17, zc), (.14, zc)], 4.02, 5.70, AISLE()); obj('cw', [(.14, 4.12, -.09), (.14, 5.62, zc), (.14, 5.62, -1.02), (.14, 4.12, -1.02)], [(0, 1, 2, 3)], WALLF())
    st = [(4.12, -.09), (4.12, -.30), (4.40, -.30), (4.40, -.53), (4.68, -.53), (4.68, -.76), (4.96, -.76), (4.96, -1.0), (5.62, -1.0)]; loft([[Vector((x, y, z)) for y, z in st] for x in (.14, 1.17)], AISLE(), angle=20, flip=True)
    for y, z in ((4.12, -.09), (4.40, -.30), (4.68, -.53), (4.96, -.76)): box((.655, y - .004, z - .008), (1.02, .035, .012), YEL(), .003, 1)
    # guard panels with rails
    box((-.58, 3.985, .37), (1.13, .035, .74), LGT(), .012, 2); box((.845, 3.985, .37), (.63, .035, .74), LGT(), .012, 2)
    for x0, x1 in ((-1.12, -.05), (.56, 1.12)): tube(smoothpath([(x0, 3.985, .70), (x0, 3.985, .92), (x1, 3.985, .92), (x1, 3.985, .70)], .06, 5), .016, CHR(), 10)
    tube(smoothpath([(.50, 3.98, -.05), (.50, 3.98, .95), (.50, 4.45, .70), (.50, 4.45, -.30)], .10, 6), .017, CHR(), 10)
    # driver side window wall / door side wall ahead of first pillar
    for s in (False, True):
        k = -1 if s else 1; m = LGT()
        if s: extr([(1.10, zc), (1.16, zc + .05), (1.18, .10), (1.21, .13), (1.235, .13)], 4.10, 5.52, GRY(), True, angle=50)
        extr([(1.235, 1.515), (1.19, 1.53), (1.16, 1.60), (1.15, 1.72), (1.05, 1.90), (.80, 1.945)], 4.12, 5.45, LGT(), s, flip=True, angle=50)
        if s: box((-1.205, 4.60, .82), (.05, .07, 1.42), BLK(), .012, 2)
    # A pillars and door frame
    for k in (-1, 1): loft([[Vector((k * (1.235 - .02 * t), 5.44 - .10 * t + d, z)) for d in (-.055, .055)] + [Vector((k * (1.15 - .02 * t), 5.44 - .10 * t + d, z)) for d in (.055, -.055)] for t, z in ((0, -.15), (.5, .8), (1, 1.72))], BLK(), True, flip=k > 0, angle=40)
    dr = BLK()
    for y in (4.22, 4.78, 5.36): box((1.205, y, .27), (.045, .055, 2.5), dr, .012, 2)
    for z in (-.97, -.10, 1.47): box((1.205, 4.79, z), (.045, 1.16, .07), dr, .010, 2)
    tube([(1.15, 4.70, -.45), (1.15, 4.70, .65)], .014, YEL(), 10); tube([(1.15, 4.86, -.45), (1.15, 4.86, .65)], .014, YEL(), 10)
    # roof front, visor box, TV and LED sign
    ws = lambda x: 5.60 - .26 * (x / 1.2) ** 2
    extr([(-.80, 1.945), (-.40, 1.975), (.40, 1.975), (.80, 1.945)], 4.12, 5.05, FELTC(), flip=True); xs = np.linspace(-1.16, 1.16, 17); zt = lambda x: 1.965 - .10 * abs(x / 1.16) ** 3
    loft([[Vector((x, 5.05, zt(x))) for x in xs], [Vector((x, 5.28, zt(x) - .015)) for x in xs], [Vector((x, ws(x) - .10, 1.80 - .03 * abs(x))) for x in xs], [Vector((x, ws(x) - .035, 1.71)) for x in xs]], LGT(), flip=False, angle=60)
    loft([[Vector((x, ws(x) - .055, 1.70)) for x in xs], [Vector((x, ws(x) - .060, 1.45)) for x in xs], [Vector((x, ws(x) - .050, 1.44)) for x in xs]], M('shade', FABRIC, (.03, .03, .032), .9), angle=30)
    box((0, 4.30, 1.955), (.90, .16, .05), GRY(), .015, 2); box((0, 4.285, 1.745), (.94, .055, .40), BLK(), .012, 3); box((0, 4.2555, 1.752), (.89, .002, .352), M('screenbed', PLASTIC, (.004, .004, .005), .15), 0)
    for x in (-.30, .30): tube([(x, 4.31, 1.90), (x, 4.31, 1.97)], .015, STL(), 8)
    box((.70, 4.215, 1.80), (.42, .05, .125), BLK(), .012, 2); box((-.70, 4.215, 1.80), (.42, .05, .125), BLK(), .012, 2)
    # dashboard
    xs2 = np.linspace(-1.17, .16, 15); top = lambda x: .02 + .05 * math.exp(-((x + .62) / .34) ** 2)
    loft([[Vector((x, ws(x) - .03, -.16)) for x in xs2], [Vector((x, ws(x) - .10, top(x) - .04)) for x in xs2], [Vector((x, 5.18 + .03 * math.cos((x + .62) * 5), top(x) + .01)) for x in xs2], [Vector((x, 5.05 + .05 * math.cos((x + .62) * 5), top(x) - .02)) for x in xs2], [Vector((x, 5.02 + .05 * math.cos((x + .62) * 5), top(x) - .16)) for x in xs2], [Vector((x, 5.12, -.32)) for x in xs2], [Vector((x, 5.20, zc)) for x in xs2]], GRY(), angle=45)
    xs3 = np.linspace(.14, 1.17, 9); loft([[Vector((x, ws(x) - .03, -.16)) for x in xs3], [Vector((x, 5.33, -.12)) for x in xs3], [Vector((x, 5.28, -.17)) for x in xs3], [Vector((x, 5.30, -1.0)) for x in xs3]], GRY(), angle=45)
    R = rot('X', -28).to_3x3(); box((-.62, 5.085, .035), (.46, .02, .165), BLK(), .01, 2, R=R); box((-.62, 5.072, .035), (.40, .004, .13), M('cluster', PLASTIC, (.01, .012, .016), .2, 0, 0), .002, 1, R=R)
    box((-.10, 5.02, .10), (.26, .025, .17), BLK(), .01, 2, R=rot('Z', 18).to_3x3()); box((-.106, 5.006, .10), (.235, .003, .145), M('navi', PLASTIC, (.02, .05, .08), .2, 0, 0), 0, R=rot('Z', 18).to_3x3()); tube([(-.10, 5.05, .0), (-.10, 5.10, -.03)], .02, BLK(), 8)
    for i in range(10): box((-.30 + .055 * (i % 5), 5.002 + .008 * (i // 5), -.075 - .05 * (i // 5)), (.040, .012, .036), BLK() if i % 4 else RED(), .004, 1)
    # steering wheel, column, wipers, gear lever, driver's seat
    C = Matrix.Translation((-.62, 4.90, .05)) @ rot('X', -32) @ Matrix.Identity(4); ring = [C @ Vector((.225 * math.cos(a), .225 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 37)[:-1]]; tube(ring, .015, BLK(), 10, closed=True)
    for a in (90, 210, 330): a = math.radians(a + 180); tube([C @ Vector((.05 * math.cos(a), .05 * math.sin(a), -.03)), C @ Vector((.215 * math.cos(a), .215 * math.sin(a), 0))], .012, GRY(), 8)
    cyl((0, 0, 0), .062, .035, BLK(), Matrix.Translation(Vector(C.to_translation())) @ C.to_3x3().to_4x4() @ Matrix.Translation((0, 0, -.025)), 24, .01); tube([C @ Vector((0, 0, -.03)), C @ Vector((0, 0, -.45))], .032, BLK(), 10)
    tube([(-.22, 4.86, zc), (-.22, 4.90, -.08)], .012, CHR(), 8); cyl((-.22, 4.905, -.06), .024, .05, BLK(), seg=16, bevel=.01)
    for x0, x1 in ((-1.0, -.12), (.98, .10)): tube([(x0, ws(x0) + .02, -.20), ((x0 + x1) / 2, ws((x0 + x1) / 2) + .025, -.13)], .008, BLK(), 6); tube([(x0 * .99, ws(x0) + .02, -.17), (x1, ws(x1) + .025, -.155)], .007, BLK(), 6)
    n0 = len(OBJ); seat(True, True)
    for o in OBJ[n0:]: o.data.transform(Matrix.Translation((-.62, 4.36, zc + .06)) @ Matrix.Diagonal((.96, .96, .98, 1))); o['group'] = 'shell'
    # interior mirror and door-side mirror arms (outside)
    box((.10, 5.18, 1.66), (.52, .025, .15), BLK(), .02, 3); box((.10, 5.166, 1.66), (.49, .003, .125), M('mirror', METAL, (.55, .57, .58), .05, 1.), 0); tube([(.10, 5.19, 1.72), (.10, 5.24, 1.84)], .01, BLK(), 8)
    for k in (-1, 1):
        tube(smoothpath([(k * 1.18, 5.45, 1.72), (k * 1.33, 5.86, 1.70), (k * 1.30, 5.98, 1.50), (k * 1.30, 5.98, 1.25)], .12, 6), .028, BLK(), 10); box((k * 1.30, 5.97, 1.02), (.25, .10, .46), BLK(), .035, 3); box((k * 1.30, 5.918, 1.04), (.205, .004, .30), M('mirror', METAL, (.55, .57, .58), .05, 1.), 0); box((k * 1.30, 5.918, .845), (.205, .004, .085), M('mirror', METAL, (.55, .57, .58), .05, 1.), 0)
    # emergency hammers with brackets
    for y, k in ((1.09, 1), (-1.97, -1), (-3.50, 1), (2.62, -1)):
        box((k * 1.172, y, 1.30), (.016, .062, .20), RED(), .006, 2); box((k * 1.152, y, 1.27), (.018, .022, .15), RED(), .007, 2); box((k * 1.150, y, 1.352), (.026, .085, .026), STL(), .006, 2)
    # bulkheads closing the rack ends, light-tight outer hull (hull is only a blocker for baking)
    for k in (-1, 1): box((k * .96, 4.13, 1.86), (.52, .03, .30), LGT(), .004, 1)
def hull():
    m = BLK(); g = 'hull'
    box((0, .2, 2.03), (2.56, 11.4, .04), m, 0, group=g); box((0, -5.40, 1.0), (2.56, .04, .0001), m, 0, group=g); box((0, .2, -1.15), (2.56, 11.4, .04), m, 0, group=g)
    for k in (-1, 1): box((k * 1.27, -.5, 1.78), (.02, 10.2, .50), m, 0, group=g); box((k * 1.27, -.5, -.24), (.02, 10.2, 1.80), m, 0, group=g); box((k * 1.27, 5.0, 1.80), (.02, 1.2, .5), m, 0, group=g)
    box((-1.27, 5.0, -.5), (.02, 1.2, 1.2), m, 0, group=g); box((0, 5.70, -.68), (2.5, .02, 1.0), m, 0, group=g); box((0, -5.28, .45), (2.5, .02, 1.05), m, 0, group=g); box((0, -5.28, 1.79), (2.5, .02, .48), m, 0, group=g)
    return
