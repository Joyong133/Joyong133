#!/usr/bin/env python3
"""Download the CC0 source assets (Poly Haven, ambientCG) used by the scene builders.
usage: fetch_assets.py CACHE_DIR"""
import json, os, sys, io, zipfile, urllib.request, concurrent.futures as cf
OUT = sys.argv[1]
UA = {'User-Agent': 'quest-home-scene-builder/1.0'}
MODELS_1K = """sofa_03 sofa_02 modern_coffee_table_01 modern_coffee_table_02 modern_wooden_cabinet potted_plant_01 potted_plant_02
potted_plant_04 pachira_aquatica_01 modern_arm_chair_01 dining_chair_02 mid_century_lounge_chair classic_laptop desk_lamp_arm_01
book_encyclopedia_set_01 decorative_book_set_01 throw_pillows_01 hanging_picture_frame_01 hanging_picture_frame_02 fancy_picture_frame_01
alarm_clock_01 modern_ceiling_lamp_01 ceramic_vase_01 ceramic_vase_02 ceramic_vase_03 wooden_bowl_01 food_apple_01 food_lime_01 tea_set_01
vintage_electric_kettle pot_enamel_01 brass_pan_01 wicker_basket_01 wooden_cutting_board side_table_01 side_table_tall_01 gamepad
round_wooden_table_01 croissant planter_box_01 planter_box_02 planter_box_03 hanging_industrial_lamp industrial_wall_lamp
stone_fire_pit rock_moss_set_01 rock_moss_set_02 tree_stump_01 tree_stump_02 dead_tree_trunk dead_tree_trunk_02 fern_02 shrub_01 shrub_02
shrub_03 shrub_04 grass_medium_01 grass_medium_02 periwinkle_plant dandelion_01 boulder_01 wooden_lantern_01 Lantern_01 painted_wooden_bench
outdoor_table_chair_set_01 modular_street_seating street_lamp_01 exterior_aircon_unit concrete_cat_statue calathea_orbifolia_01
anthurium_botany_01 plastic_broom Ottoman_01 standing_picture_frame_01 wooden_stool_01 dry_branches_medium_01
fir_tree_01 pine_tree_01 island_tree_01 island_tree_02 jacaranda_tree tree_small_02 fir_sapling_medium celandine_01 moss_01""".split()
TEX_1K = """white_plaster_02 oak_veneer_01 oak_veneer_03 wood_floor_deck forest_leaves_02 forrest_ground_01 forest_floor leafy_grass
snow_02 pine_bark bark_brown_02 sakura_bark rough_linen hessian_230 cotton_jersey terry_cloth waffle_pique_cotton curly_teddy_natural marble_01
long_white_tiles granite_tile concrete_floor_01 brushed_concrete concrete_wall_008 metal_plate natural_walnut_veneer mud_forest
wood_planks_grey moon_01 asphalt_02 rock_face_03 laminate_floor_02 plank_flooring_04 wool_boucle""".split()
def get(url, path):
    if os.path.exists(path) and os.path.getsize(path): return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for i in range(4):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
            open(path + '.part', 'wb').write(d); os.replace(path + '.part', path); return
        except Exception as e:
            err = e
    print('FAIL', url, err)
def api(a):
    return json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/' + a, headers=UA), timeout=60))
def model(a):
    try: g = api(a)['gltf']['1k']['gltf']
    except Exception as e: print('NO', a, e); return
    d = f'{OUT}/models/{a}'
    get(g['url'], f'{d}/{a}.gltf')
    for k, v in g['include'].items():
        assert '..' not in k and not k.startswith('/')
        get(v['url'], f'{d}/{k}')
def tex(a):
    try: f = api(a)
    except Exception as e: print('NO', a, e); return
    for k in ('Diffuse', 'nor_gl', 'arm'):
        if k in f: get(f[k]['1k']['jpg']['url'], f'{OUT}/textures/{a}/{k}.jpg')
        else: print('missing', a, k, list(f))
with cf.ThreadPoolExecutor(12) as ex:
    list(ex.map(model, MODELS_1K)); list(ex.map(tex, TEX_1K))
