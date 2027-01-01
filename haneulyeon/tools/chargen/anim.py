"""Retargets the CC0 Mesh2Motion clips onto the shared humanoid (T-pose, identity bone rotations, facing -Z).
usage: anim.py <mesh2motion animations dir> <out.bin>
Output: json header (length prefixed) + float32 data; rotations are local quaternions, hips positions are divided by the hip height."""
import json
import struct
import sys
import numpy as np
from glbio import Glb
from mesh import nz

MAP = {'Hips': 'pelvis', 'Spine': 'spine_01', 'Chest': 'spine_02', 'UpperChest': 'spine_03', 'Neck': 'neck_01', 'Head': 'head'}
PARENT = {'Hips': None, 'Spine': 'Hips', 'Chest': 'Spine', 'UpperChest': 'Chest', 'Neck': 'UpperChest', 'Head': 'Neck'}
for S, s in (('Left', 'l'), ('Right', 'r')):
    MAP.update({S + 'Shoulder': 'clavicle_' + s, S + 'UpperArm': 'upperarm_' + s, S + 'LowerArm': 'lowerarm_' + s, S + 'Hand': 'hand_' + s,
                S + 'UpperLeg': 'thigh_' + s, S + 'LowerLeg': 'calf_' + s, S + 'Foot': 'foot_' + s, S + 'Toes': 'ball_' + s})
    PARENT.update({S + 'Shoulder': 'UpperChest', S + 'UpperArm': S + 'Shoulder', S + 'LowerArm': S + 'UpperArm', S + 'Hand': S + 'LowerArm',
                   S + 'UpperLeg': 'Hips', S + 'LowerLeg': S + 'UpperLeg', S + 'Foot': S + 'LowerLeg', S + 'Toes': S + 'Foot'})
    for F, f in (('Index', 'index'), ('Middle', 'middle'), ('Ring', 'ring'), ('Little', 'pinky')):
        p = S + 'Hand'
        for seg, k in (('Proximal', '01'), ('Intermediate', '02'), ('Distal', '03')):
            MAP[S + F + seg] = f'{f}_{k}_{s}'
            PARENT[S + F + seg] = p
            p = S + F + seg
    p = S + 'Hand'
    for seg, k in (('Metacarpal', '01'), ('Proximal', '02'), ('Distal', '03')):
        MAP[S + 'Thumb' + seg] = f'thumb_{k}_{s}'
        PARENT[S + 'Thumb' + seg] = p
        p = S + 'Thumb' + seg
BONES = list(MAP)
CHILD = {}      # direction reference for limb alignment
for S in ('Left', 'Right'):
    CHILD.update({S + 'UpperArm': S + 'LowerArm', S + 'LowerArm': S + 'Hand', S + 'Hand': S + 'MiddleProximal', S + 'UpperLeg': S + 'LowerLeg', S + 'LowerLeg': S + 'Foot'})
    for F in ('Index', 'Middle', 'Ring', 'Little'):
        CHILD[S + F + 'Proximal'] = S + F + 'Intermediate'
        CHILD[S + F + 'Intermediate'] = S + F + 'Distal'


def qmul(a, b):
    x1, y1, z1, w1 = np.moveaxis(a, -1, 0)
    x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)


def qinv(q):
    return q * np.array([-1, -1, -1, 1.])


def qrot(q, v):
    u = q[..., :3]
    t = 2 * np.cross(u, v)
    return v + q[..., 3:] * t + np.cross(u, t)


def qfromto(a, b):
    a, b = nz(np.asarray(a, float)), nz(np.asarray(b, float))
    c = np.cross(a, b)
    return nz(np.append(c, 1 + a @ b))


class Src:
    def __init__(self, path):
        g = Glb(path)
        self.g, self.n = g, g.j['nodes']
        self.par = {c: i for i, x in enumerate(self.n) for c in x.get('children', [])}
        self.name = {x.get('name'): i for i, x in enumerate(self.n)}
        self.t0 = np.array([x.get('translation', [0, 0, 0]) for x in self.n], float)
        self.r0 = np.array([x.get('rotation', [0, 0, 0, 1]) for x in self.n], float)
        self.order = []

        def walk(i):
            self.order.append(i)
            for c in self.n[i].get('children', []):
                walk(c)
        for i in range(len(self.n)):
            if i not in self.par:
                walk(i)

    def globals(self, T, R):
        """T,R: (F,N,3/4) local -> global"""
        GT, GR = np.zeros_like(T), np.zeros_like(R)
        for i in self.order:
            p = self.par.get(i)
            if p is None:
                GT[:, i], GR[:, i] = T[:, i], R[:, i]
            else:
                GR[:, i] = qmul(GR[:, p], R[:, i])
                GT[:, i] = GT[:, p] + qrot(GR[:, p], T[:, i])
        return GT, GR

    def sample(self, fps=30):
        a = self.g.j['animations'][0]
        tr = {}
        end = 0
        for c in a['channels']:
            s = a['samplers'][c['sampler']]
            t, v = self.g.acc(s['input']).astype(float), self.g.acc(s['output']).astype(float)
            t = np.abs(t)
            tr[(c['target']['node'], c['target']['path'])] = (t, v, s.get('interpolation', 'LINEAR'))
            end = max(end, t.max())
        n = max(int(round(end * fps)) + 1, 2)
        T = np.repeat(self.t0[None], n, 0)
        R = np.repeat(self.r0[None], n, 0)
        x = np.linspace(0, end, n)
        for (node, path), (t, v, ip) in tr.items():
            if path not in ('translation', 'rotation') or len(t) == 0:
                continue
            i = np.clip(np.searchsorted(t, x, 'right') - 1, 0, len(t) - 1)
            k = np.minimum(i + 1, len(t) - 1)
            f = np.where(t[k] > t[i], (x - t[i]) / np.maximum(t[k] - t[i], 1e-9), 0)[:, None]
            f = np.clip(f, 0, 1)
            if ip == 'STEP':
                f = f * 0
            a_, b_ = v[i], v[k]
            if path == 'rotation':
                b_ = np.where((a_ * b_).sum(1, keepdims=True) < 0, -b_, b_)
                R[:, node] = nz(a_ + (b_ - a_) * f)
            else:
                T[:, node] = a_ + (b_ - a_) * f
        return T, R, end


def fist(q, S, k=1., thumb=1.):
    """closes a hand: q (F,B,4) local rotations, S side, k strength"""
    sg = 1. if S == 'Left' else -1.
    a = lambda d, ax: np.append(np.sin(np.radians(d) / 2) * np.array(ax, float), np.cos(np.radians(d) / 2))
    for i, F_ in enumerate(('Index', 'Middle', 'Ring', 'Little')):
        for seg, d in (('Proximal', 62 + i * 5), ('Intermediate', 88), ('Distal', 48)):
            q[:, BONES.index(S + F_ + seg)] = a(sg * d * k, (0, 0, 1))
    for seg, d, ax in (('Metacarpal', 34, (.55, .25 * sg, .8 * sg)), ('Proximal', 26, (0, .75 * sg, .66 * sg)), ('Distal', 46, (0, .8 * sg, .6 * sg))):
        q[:, BONES.index(S + 'Thumb' + seg)] = a(d * k * thumb, nz(np.array(ax, float)))


def fk(pos, q, heads):
    """global rotations and positions; heads = rest joint positions of the target"""
    G, P = {}, {}
    for k, b in enumerate(BONES):
        p = PARENT[b]
        if p is None:
            G[b], P[b] = q[:, k], pos * heads[b][1]
        else:
            G[b] = qmul(G[p], q[:, k])
            P[b] = P[p] + qrot(G[p], np.broadcast_to(heads[b] - heads[p], (len(q), 3)))
    return G, P


UPPER = [b for b in BONES if not any(w in b for w in ('Hips', 'Leg', 'Foot', 'Toes'))]


def compose(low, up, keep=.75):
    """legs and hips of one clip, upper body of another (its first frames, held); the chest keeps the second clip's facing"""
    p, q = low[0].copy(), low[1].copy()
    F = len(q)
    u = up[1][np.arange(F) % len(up[1])]
    ident = np.array([0, 0, 0, 1.])
    for b in UPPER:
        k = BONES.index(b)
        if b == 'Spine':
            rel = nz(qmul(qinv(nz(q[:, 0])), nz(u[:, 0])))
            rel = np.where(rel[:, 3:] < 0, -rel, rel)
            rel = nz(ident * (1 - keep) + rel * keep)
            q[:, k] = nz(qmul(rel, u[:, k]))
        else:
            q[:, k] = u[:, k]
    return p.astype(np.float32), q.astype(np.float32), low[2]


def gesture(low, up, keep=.55):
    """the whole of an upper-body clip on the calmly standing legs of another, which is stretched to the same length"""
    F = len(up[1])
    x = np.linspace(0, len(low[1]) - 1, F)
    i = np.minimum(x.astype(int), len(low[1]) - 2)
    f = x - i
    a, b = low[1][i], low[1][i + 1]
    b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b)
    q = nz(a * (1 - f)[:, None, None] + b * f[:, None, None])
    p = low[0][i] * (1 - f)[:, None] + low[0][i + 1] * f[:, None]
    r = compose((p, q, up[2]), up, keep)
    return r[0], r[1], up[2]


def retarget(src, rest, target_dirs, fps=30, inplace=True, rm=False):
    T, R, end = src.sample(fps)
    GT, GR = src.globals(T, R)
    G0T, G0R = rest
    turn = np.array([0, 1., 0, 0])          # 180 degrees about Y
    F = len(T)
    G = {}
    for b in BONES:
        i = src.name[MAP[b]]
        D = qmul(GR[:, i], qinv(G0R[0, i])[None])
        D = qmul(qmul(turn[None], D), qinv(turn)[None])
        if b in CHILD:
            j = src.name[MAP[CHILD[b]]]
            d = (G0T[0, j] - G0T[0, i]) * [-1, 1, -1]
            A = qfromto(target_dirs[b], d)
            D = qmul(D, A[None])
        G[b] = nz(D)
    out = np.zeros((F, len(BONES), 4))
    for k, b in enumerate(BONES):
        p = PARENT[b]
        q = G[b] if p is None else qmul(qinv(G[p]), G[b])
        for f in range(1, F):
            if (q[f] * q[f - 1]).sum() < 0:
                q[f] = -q[f]
        out[:, k] = nz(q)
    h = src.name['pelvis']
    pos = GT[:, h] * [-1, 1, -1]
    h0 = G0T[0, h][1]
    pos = pos / h0
    if inplace:
        # keep sway, drop the average drift
        x = np.linspace(0, 1, F)[:, None]
        drift = (pos[-1] - pos[0]) * [1, 0, 1]
        if rm:
            pos = pos * [0, 1, 0] + (pos[0] * [1, 0, 1])
        elif np.linalg.norm(drift) > .25:
            pos = pos - x * drift
    pos[:, [0, 2]] -= (G0T[0, h] * [-1, 1, -1] / h0)[[0, 2]]
    return pos.astype(np.float32), out.astype(np.float32), end


# clip name in the game: (source file, loop, start, end, speed)  start/end are fractions of the clip
CLIPS = {
    'idle': ('idle-subtle', 1), 'idle_b': ('idle-a', 1), 'idle_sword': ('idle-sword', 1), 'idle_pole': ('polearm-idle', 1), 'idle_fight': ('fighting-idle', 1), 'idle_arms': ('idle-foldarms', 1),
    'walk': ('walk', 1), 'walk_f': ('walk-female', 1), 'run': ('run-anime', 1), 'run_f': ('run-female', 1), 'jog': ('jog', 1), 'sprint': ('sprint', 1), 'run_pole': ('polearm-run', 1),
    'back': ('walk-backwards', 1), 'left': ('strafe-left', 1), 'right': ('strafe-right', 1),
    'jump': ('jump-start', 0), 'air': ('jump-air', 1), 'land': ('jump-land', 0), 'fall': ('freefall', 1), 'glide': ('glide', 1), 'hang': ('rope-hang', 1), 'ledge': ('ledge-hang', 1),
    'climb': ('climb-wall', 1), 'mantle': ('ledge-climb-up', 0), 'swim': ('swim-fwd', 1), 'swim_idle': ('swim-idle', 1), 'dash': ('dodge-back', 0), 'roll': ('roll', 0), 'slide': ('slide', 1),
    'sword1': ('sword-regular-a', 0), 'sword2': ('sword-regular-b', 0), 'sword3': ('sword-regular-c', 0), 'sword4': ('sword-attack', 0), 'sword5': ('sword-attack-air-vertical', 0), 'swordx': ('sword-regular-combo', 0), 'sworddash': ('sword-dash-rm', 0),
    'staff1': ('staff-combo', 0), 'staff2': ('staff-spin', 0), 'spear1': ('spear-thrust', 0), 'two1': ('two-handed-horizontal-swing', 0), 'two2': ('two-handed-overhead-slam', 0), 'golf': ('golf-drive', 0), 'pound': ('attack-ground-pound', 0),
    'slash1': ('one-hand-slash-combo', 0), 'dual': ('dual-wield-combo', 0), 'cross': ('dual-wield-cross-slash', 0), 'leap': ('jump-attack', 0),
    'bow_pull': ('bow-pull', 0), 'bow_hold': ('bow-pull-hold', 1), 'bow_rel': ('bow-release', 0), 'bow': ('bow', 0),
    'cast': ('spell-simple-shoot', 0), 'cast_idle': ('spell-simple-idle', 1), 'cast_in': ('spell-simple-enter', 0), 'blast': ('two-hand-blast', 0), 'burst': ('power-burst', 0), 'powerup': ('power-up', 0), 'levitate': ('levitate-idle', 1),
    'hit': ('hit-chest', 0), 'hit_head': ('hit-head', 0), 'knock': ('hit-knockback', 0), 'die_a': ('death-a', 0), 'die_b': ('death-b', 0), 'die_c': ('death-c', 0), 'getup': ('laytoidle', 0), 'block': ('sword-block', 0),
    'talk': ('idle-talking', 1), 'listen': ('idle-listening', 1), 'greet': ('greeting', 0), 'yes': ('yes', 0), 'no': ('reject', 0), 'cheer': ('cheer-two-arms', 0), 'clap': ('clapping', 1), 'pray': ('pray', 1), 'confused': ('confused', 0), 'angry': ('angry', 0),
    'sit': ('sitting-idle', 1), 'sit_talk': ('sitting-talking', 1), 'sit_ground': ('sit-ground-idle', 1), 'hammer': ('hammering', 1), 'farm': ('farm-harvest', 1), 'water': ('farm-watering', 1), 'write': ('sitting-writing', 1), 'fish': ('fishing-reel', 1),
    'chest': ('chest-open', 0), 'interact': ('interact', 0), 'pickup': ('pick-up', 0), 'victory': ('victory', 0), 'salute': ('salute', 0), 'eat': ('consume', 0), 'meditate': ('meditate', 1), 'shake': ('idle-shakeoff', 0),
    'mon_walk': ('walk-large', 1), 'mon_run': ('zombie-run', 1), 'shade_walk': ('zombie-walk', 1), 'shade_idle': ('zombie-idle', 1), 'scratch': ('zombie-scratch', 0), 'yell': ('zombie-yell', 0), 'chop': ('chop-wood', 0), 'chopt': ('chop-tree', 0), 'throw': ('overhandthrow', 0),
    'dance_a': ('dance-simple', 1), 'dance_b': ('dance-arm-pump', 1), 'dance_c': ('dance-charleston', 1), 'jacks': ('jumping-jacks', 1), 'sneak': ('walk-stealth', 1), 'happy': ('walk-happy', 1), 'old': ('tired-hunched', 1), 'drum': ('drumming', 1),
    'kick': ('kick-front', 0), 'spinkick': ('kick-spin', 0), 'rise': ('zombie-rise', 0), 'dizzy': ('dizzy', 1), 'taunt': ('insult', 0),
    # for the later lands
    'hurl': ('spear-throw', 0), 'swim_fast': ('swim-2', 1), 'dive': ('flying-forward-super', 1), 'flip': ('backflip', 0), 'land3': ('land-three-point', 0), 'round': ('kick-roundhouse', 0), 'stab': ('dagger-stab', 0),
    'kneel': ('kneel', 0), 'cry': ('sit-ground-crying', 1), 'sing': ('singing', 1), 'mend': ('fixing-kneeling', 1), 'mine': ('mining', 1), 'push': ('push', 1), 'dig': ('shovel-dig', 1), 'rod_cast': ('fishing-cast', 0), 'rod_catch': ('fishing-catch', 0),
    'rifle_idle': ('rifle-idle', 1), 'rifle_fire': ('rifle-fire', 0), 'rifle_load': ('rifle-reload', 0), 'rifle_run': ('rifle-run', 1), 'lantern': ('idle-lantern', 1), 'sleep': ('sleeping', 1), 'limp': ('walk-injured', 1), 'rope': ('rope-pull', 1), 'nod': ('head-nod', 0), 'wave': ('help-one-arm', 1),
}


RM = {'sworddash', 'roll', 'dash', 'slide'}
GRIP = {k: 'R' for k in ('idle_sword', 'sword1', 'sword2', 'sword3', 'sword4', 'sword5', 'swordx', 'sworddash', 'slash1', 'leap', 'cross', 'block', 'hammer', 'chop', 'hurl', 'stab', 'lantern', 'mend')}
GRIP.update({k: 'LR' for k in ('idle_pole', 'run_pole', 'staff1', 'staff2', 'spear1', 'two1', 'two2', 'golf', 'pound', 'chopt', 'glide', 'hang', 'fish', 'idle_fight', 'mine', 'dig', 'rod_cast', 'rod_catch', 'rope', 'rifle_idle', 'rifle_fire', 'rifle_load', 'rifle_run')})
GRIP.update({k: 'L' for k in ('bow_pull', 'bow_hold', 'bow_rel', 'bow')})
MIX = {'aim_walk': ('walk_f', 'bow_hold', 1), 'aim_back': ('back', 'bow_hold', 1), 'aim_left': ('left', 'bow_hold', 1), 'aim_right': ('right', 'bow_hold', 1), 'carry': ('walk', 'idle_pole', 1)}

GESTURE = {'talk': ('idle', 'talk'), 'talk_b': ('idle', 'sit_talk')}


def main(d, out, report=''):
    import base
    b = base.load('Male')
    td = {k: b.head[b.idx[c]] - b.head[b.idx[k]] for k, c in CHILD.items()}
    r = Src(f'{d}/rest-pose.glb')
    T, R, _ = r.sample()
    rest = r.globals(T, R)
    rest = (rest[0][:1], rest[1][:1])
    head = dict(bones=BONES, fps=30, clips=[])
    blob = []
    off = 0
    made = {}
    for name, (f, loop) in CLIPS.items():
        s = Src(f'{d}/{f}.glb')
        p, q, end = retarget(s, rest, td, rm=name in RM)
        if name == 'mantle':
            p[:, 1] -= np.linspace(0, 1, len(p)) * (p[-1, 1] - p[0, 1])
        for S in GRIP.get(name, ''):
            fist(q, dict(L='Left', R='Right')[S])
        made[name] = (p, q, end)
    for name, (lo, up, g) in MIX.items():
        made[name] = compose(made[lo], made[up])
    for name, (lo, up) in GESTURE.items():
        s = made[up] if up in made else (lambda s: retarget(s, rest, td))(Src(f'{d}/{up}.glb'))
        made[name] = gesture(made[lo], s)
    heads = {b_: b.head[b.idx[b_]] for b_ in BONES}
    for name, (p, q, end) in made.items():
        loop = CLIPS[name][1] if name in CLIPS else 1
        if report and not loop:
            _, P = fk(p, q, heads)
            v = np.linalg.norm(np.diff(P['RightHand'], axis=0), axis=1) * 30
            vl = np.linalg.norm(np.diff(P['LeftHand'], axis=0), axis=1) * 30
            pk = [i for i in range(1, len(v) - 1) if v[i] > v[i - 1] and v[i] >= v[i + 1] and v[i] > max(3.2, v.max() * .5)]
            print(f'{name:10s} {end:.2f}s R', ' '.join(f'{i / 30:.2f}s:{v[i]:.0f}' for i in pk), ' L max', f'{vl.argmax() / 30:.2f}s:{vl.max():.0f}')
        head['clips'].append(dict(name=name, loop=loop, frames=len(p), length=float(end), offset=off))
        a = np.concatenate([p, q.reshape(len(q), -1)], 1).astype(np.float32)
        blob.append(a.tobytes())
        off += a.size
    js = json.dumps(head).encode()
    js += b' ' * (-len(js) % 4)
    with open(out, 'wb') as fo:
        fo.write(struct.pack('<I', len(js)) + js + b''.join(blob))
    print(len(CLIPS), 'clips', sum(c['frames'] for c in head['clips']), 'frames', round(off * 4 / 1e6, 1), 'MB')


if __name__ == '__main__':
    main(*sys.argv[1:])
