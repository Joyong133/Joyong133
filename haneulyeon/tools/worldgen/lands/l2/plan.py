"""Map plan of the second land, Yeongdeung: an island that holds a sea of its own, with a mountain of fire. x east, z south, y up, metres."""
from mapbase import *

SEA = 14.0                                       # level of the inner sea
BAY = [((48, 74), (100, 72)), ((126, 116), (64, 46))]      # its two basins: centre, radii
MOUTH = np.array([(118, 112), (158, 136), (204, 166), (262, 206)], float)      # where it runs out over the edge
FIRE = (8, -150)                                 # the mountain of fire
CRATER, FLOOR = 74.0, 27.5                       # height and radius of the ground inside the crater
SUNUP = (206, -52)                               # the crown of rock in the east
# x, z, level, half width
LAVA = np.array([(33, -113, 84.0, 2.2), (46, -96, 66.0, 2.8), (57, -78, 50.0, 3.2), (63, -60, 37.5, 3.6), (62, -44, 28.0, 3.9), (66, -28, 21.5, 4.1), (70, -14, 17.0, 4.4), (68, -2, 14.6, 5.2), (66, 6, 14.1, 6.4)])
TUBE = np.array([(-58, -118), (-84, -108), (-104, -88), (-114, -62), (-138, -50), (-156, -58)], float)      # a tunnel of old lava whose roof has fallen in
ROADS = {
    'harbour': [(-172, 190), (-158, 176), (-140, 158), (-136, 132), (-122, 108), (-108, 84), (-100, 62)],
    'shore': [(-96, 22), (-82, 2), (-58, -14), (-30, -22), (4, -22), (34, -25), (54, -27), (62, -29), (72, -29), (84, -28), (104, -22), (128, -10), (150, 6), (166, 18)],
    'woods': [(-108, 14), (-126, -6), (-144, -28), (-166, -52), (-182, -78), (-194, -100)],
    'mountain': [(-30, -22), (-38, -46), (-58, -66), (-62, -92), (-44, -108)],
    'sunup': [(128, -10), (146, -28), (164, -44), (182, -52), (200, -52)],
    'oreum': [(-136, 132), (-112, 150), (-84, 168), (-60, 180), (-42, 192)],
    'field': [(-122, 108), (-152, 104), (-176, 92), (-196, 74)],
}
CONES = [(-206, 30, 60, 22), (-34, 204, 54, 20), (116, -196, 52, 20), (-128, -196, 52, 19), (224, 60, 42, 13)]      # little old volcanoes: x, z, radius, height
# flat pads: x, z, radius, height (None = local mean), soft edge
PADS = [(-100, 44, 40, 17.4, 22), (-136, 146, 13, None, 12), (-196, -104, 15, 36.0, 14), (178, 28, 13, 33.0, 9), (-40, -110, 10, 79.0, 7), (206, -52, 20, 41.0, 8), (-136, -18, 22, 21.0, 12), (-170, 188, 8, None, 9),
        (-96, 118, 8, None, 8), (118, -66, 11, None, 9), (-84, -44, 9, None, 8), (-206, 30, 9, None, 7), (-34, 204, 8, None, 6), (150, -150, 11, None, 10), (-176, 92, 9, None, 8), (116, -196, 9, None, 6), (60, -200, 9, None, 8), (-60, -196, 9, None, 8)]
SOTDAE = dict(sea=(52, 66), wood=(-196, -104), field=(-136, 146), pillar=(178, 28), fire=(-40, -110))
