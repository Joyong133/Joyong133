"""Import settings for the pictures of a folder: compressed on the graphics chip, with mipmaps.  python imports.py <folder in game/assets>   (world, chars, fx, lands/l1 ..)"""
import json
import os
import re
import sys

ONE = '''compress/mode=2
compress/high_quality=true
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
'''
REST = '''compress/normal_map=0
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/channel_remap/red=0
process/channel_remap/green=1
process/channel_remap/blue=2
process/channel_remap/alpha=3
process/fix_alpha_border=ALPHA
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=0
'''
d = sys.argv[1]
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'assets')
# colours may only be pulled over a transparent rim where alpha really is transparency; elsewhere it carries data
SEE = ('clouds.png',)
ARR = {'world_tex.png': (1, 32), 'leaf_cards.png': (1, 16), 'fx_shapes.png': (1, 12), 'fx_circles.png': (1, 6), 'fx_spirits.png': (1, 5)}
if os.path.exists(f'{G}/{d}/far.json'):
    ARR['far_trees.png'] = (16, json.load(open(f'{G}/{d}/far.json'))['rows'])
for f in sorted(os.listdir(f'{G}/{d}')):
    if not f.endswith('.png'):
        continue
    p = f'{G}/{d}/{f}.import'
    par = ONE + ('compress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=%d\nslices/vertical=%d\n' % ARR[f] if f in ARR else REST.replace('ALPHA', 'true' if f.endswith('_face.png') or f in SEE else 'false'))
    old = open(p).read() if os.path.exists(p) else ''
    if old.endswith('[params]\n\n' + par):
        continue
    uid = re.search(r'uid="[^"]+"\n', old)
    imp = ('2d_array_texture', 'CompressedTexture2DArray') if f in ARR else ('texture', 'CompressedTexture2D')
    open(p, 'w').write(f'[remap]\n\nimporter="{imp[0]}"\ntype="{imp[1]}"\n{uid.group(0) if uid else ""}\n[deps]\n\nsource_file="res://assets/{d}/{f}"\n\n[params]\n\n{par}')
    print('import settings', f)
