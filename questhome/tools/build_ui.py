#!/usr/bin/env python3
"""Rasterise every L("...") label in ui.cpp into one glyph atlas. usage: build_ui.py OUT_DIR"""
import re, struct, sys, os
from PIL import Image, ImageDraw, ImageFont
src = open(os.path.join(os.path.dirname(__file__), '../app/src/main/cpp/ui.cpp'), encoding='utf-8').read()
labels = sorted(set(re.findall(r'L\("([^"]+)"\)', src)) | set('0123456789:+-'), key=lambda s: (len(s), s))
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 48, index=1)
W, H, pad = 2048, 1024, 6
im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); x = y = 0; out = []
for s in labels:
    w = int(font.getlength(s)) + 2 * pad; h = 64
    if x + w > W: x = 0; y += h + 4
    assert y + h <= H, 'atlas full'
    d.text((x + pad, y + h / 2), s, 255, font=font, anchor='lm')
    b = s.encode(); assert len(b) < 160, s
    out.append(struct.pack('<160s4f', b, x, y, w, h)); x += w + 4
open(sys.argv[1] + '/ui.bin', 'wb').write(struct.pack('<3I', W, H, len(out)) + b''.join(out) + im.tobytes())
print(len(out), 'labels', y + 64, 'rows')
