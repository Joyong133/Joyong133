"""usage: hall.py <font dir> <out.png> [samples] [rest]   8 x 4.6 m bay of a bus-terminal waiting hall behind glass, orthographic Cycles render used as platform wall"""
import bpy, sys, math, random
F, O = sys.argv[1:3]; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 64; random.seed(4); REST = len(sys.argv) > 4
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ft = bpy.data.fonts.load(F + '/NanumGothic-ExtraBold.ttf')
def M(n, c, r=.5, m=0., e=0., t=0.):
    k = bpy.data.materials.new(n); k.use_nodes = True; b = k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if e: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e
    if t: b.inputs['Transmission Weight'].default_value = t; b.inputs['IOR'].default_value = 1.02
    return k
STL = M('steel', (.55, .56, .57), .28, 1.); DRK = M('dark', (.03, .032, .035), .35, .6); WHT = M('white', (.80, .79, .76), .6); FLR = M('floor', (.42, .40, .37), .12); WAL = M('wall', (.66, .62, .55), .7); BLU = M('blue', (.02, .09, .30), .4); LMP = M('lamp', (1., .95, .86), .5, 0, 11.); WOOD = M('wood', (.30, .16, .07), .45); GLS = M('glass', (.93, .97, .96), .0, 0, 0, 1.); BLK = M('black', (.01, .01, .012), .2); TX = M('txt', (.95, .95, .95), .5); NAV = M('nav', (.02, .07, .22), .5); RED = M('red', (.50, .03, .03), .4); GRN = M('plant', (.03, .11, .025), .7)
def box(c, s, m, b=.004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if b: q = o.modifiers.new('b', 'BEVEL'); q.width = b; q.segments = 2
    return o
def text(s, c, z, m, al='CENTER'):
    d = bpy.data.curves.new('t', 'FONT'); d.body = s; d.font = ft; d.size = z; d.align_x = al; d.align_y = 'CENTER'; d.extrude = .001; o = bpy.data.objects.new('t', d); sc.collection.objects.link(o); o.location = c; o.rotation_euler = (math.pi / 2, 0, 0); d.materials.append(m)
# x 0..8, y depth (0 = glass, + inside), z up
box((4, 3.5, -.05), (12, 7.4, .1), FLR, 0); box((4, 3.5, 3.55), (12, 7.4, .1), WHT, 0); box((4, 7.1, 1.75), (12, .1, 3.6), WAL, 0); box((-1.9, 3.5, 1.7), (.1, 7.2, 3.6), WAL, 0); box((9.9, 3.5, 1.7), (.1, 7.2, 3.6), WAL, 0)
for y in (1.2, 3.0, 4.8, 6.4):
    for x in range(-1, 10, 2): box((x + .3, y, 3.49), (1.25, .16, .03), LMP, 0)
for i in range(9): box((-1 + i * 1.25, 3.5, .0015), (.008, 7, .003), WAL, 0)
# waiting seats, two rows back to back
for r, y in enumerate((2.5, 4.4)):
    for i in range(11):
        x = -.6 + i * .60 + (1.9 if i > 5 else 0); a = box((x, y, .43), (.50, .46, .035), BLU if r == 0 else DRK, .015); a = box((x, y + .25, .74), (.50, .035, .50), BLU if r == 0 else DRK, .015); a.rotation_euler = (-.16, 0, 0)
        box((x + .30, y, .56), (.03, .42, .03), STL)
    box((1.2, y + .05, .30), (3.8, .07, .07), STL); box((6.0, y + .05, .30), (3.4, .07, .07), STL)
    for x in (-.3, 2.6, 4.8, 7.4): box((x, y + .05, .15), (.07, .5, .3), STL)
# vending machines, kiosks, posters, departure board on the back wall
for x, m, t in ((.4, RED, '음료'), (1.45, BLU, '커피')):
    box((x, 6.6, .95), (.92, .8, 1.86), m, .02); box((x - .08, 6.19, 1.25), (.62, .02, .95), M('vm' + t, (.8, .9, 1.), .3, 0, 1.6), 0)
    for a in range(5):
        for b in range(3): box((x - .32 + a * .12, 6.16, .92 + b * .30), (.066, .03, .17), M(f'can{t}{a}{b}', (random.random() * .7, random.random() * .5, random.random() * .6), .3, .3), .01)
    text(t, (x, 6.17, 1.79), .13, TX)
for x in (6.7, 7.5): box((x, 6.5, .75), (.55, .4, 1.5), WHT, .03); box((x, 6.28, 1.30), (.44, .02, .34), M('ks%d' % x, (.25, .55, .95), .3, 0, 2.2), 0); text('식권 발매' if REST else '승차권 발매', (x, 6.27, 1.60), .085, NAV)
box((4.1, 6.95, 2.55), (3.6, .1, 1.05), BLK, .01)
for i, (a, b, c) in enumerate((('우동', '7,000', '원'), ('돈가스', '10,500', '원'), ('비빔밥', '9,500', '원'), ('국밥', '9,000', '원')) if REST else (('부산', '09:00', '승차중'), ('대구', '09:10', '대기'), ('강릉', '09:20', '대기'), ('광주', '09:30', '대기'))):
    z = 2.93 - i * .245; text(a, (2.45, 6.88, z), .17, M('la%d' % i, (1, .75, .2), .5, 0, 2.4), 'LEFT'); text(b, (3.7, 6.88, z), .17, M('lb%d' % i, (.9, .95, 1), .5, 0, 2.2), 'LEFT'); text(c, (4.9, 6.88, z), .17, M('lc%d' % i, (.3, 1, .45), .5, 0, 2.) if i == 0 else M('lc%d' % i, (.9, .5, .15), .5, 0, 1.6), 'LEFT')
for x in (2.9, 5.6): box((x, 6.98, 1.2), (.8, .04, 1.15), M('po%d' % (x * 10), (.10, .32, .36) if x < 4 else (.75, .45, .12), .4), .003); text('남해 바다\n여행' if x < 4 else '가을 단풍\n기차보다 버스', (x, 6.95, 1.35), .13, TX)
for x in (-1.2, 8.9):
    box((x, 5.6, .25), (.42, .42, .5), WHT, .03)
    for i in range(46): a = random.random() * 6.28; h = random.random(); o = box((x + math.cos(a) * .3 * h, 5.6 + math.sin(a) * .3 * h, .65 + random.random() * .8), (.05, .01, .30), GRN, 0); o.rotation_euler = (random.uniform(-.7, .7), random.uniform(-.7, .7), a)
box((8.0, 3.4, 1.75), (.6, .6, 3.6), WHT, .02); box((0.0, 3.4, 1.75), (.6, .6, 3.6), WHT, .02)
# glazing: mullions, transom, sliding door pair, plinth, header
for x in (0, 1.6, 3.2, 4.8, 6.4, 8): box((x, 0, 1.75), (.07, .14, 3.5), DRK, .006)
box((4, 0, .10), (8.2, .16, .20), DRK, .006); box((4, 0, 2.42), (8.2, .13, .07), DRK, .006); box((4, 0, 3.52), (8.2, .18, .10), DRK, .006); box((4, -.03, 4.10), (8.4, .22, 1.08), M('fascia', (.62, .64, .66), .35, .7), 0)
for x in range(9): box((x, -.145, 4.10), (.012, .01, 1.06), DRK, 0)
box((4, -.03, .10), (1.62, .20, .22), FLR, 0); box((4, -.05, 1.25), (.05, .06, 2.3), STL); box((3.28, -.05, 1.25), (.05, .06, 2.3), STL); box((4.72, -.05, 1.25), (.05, .06, 2.3), STL); [box((x, -.12, 1.1), (.025, .03, .55), STL, .01) for x in (3.90, 4.10)]
box((4, .02, 1.75), (8, .012, 3.4), GLS, 0); box((4, -.10, 2.62), (1.5, .05, .28), NAV, .01); text('식당 · 편의점' if REST else '타는 곳  Boarding', (4, -.13, 2.62), .15, TX)
for x in (.8, 2.4, 5.6, 7.2): box((x, -.005, 1.22), (1.5, .002, .05), TX, 0)
text('금연구역', (.8, -.012, 1.55), .12, RED); text('24시간 영업\nOPEN 24H' if REST else '버스가 완전히 멈춘 후\n승차해 주십시오', (7.2, -.012, 1.60), .085, TX)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .70, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.location = (4, -6, 2.3); c.rotation_euler = (math.pi / 2, 0, 0); c.data.type = 'PERSP'; c.data.angle = 2 * math.atan(4 / 5.93); r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; r.resolution_x, r.resolution_y = 2048, 1178; r.threads_mode = 'FIXED'; r.threads = 4; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .1; r.filepath = O; r.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
