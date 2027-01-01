#!/bin/bash
# build.sh shared                 paints the textures every land uses (materials, leaves, clouds, noise)
# build.sh props                  packs the small movable things
# build.sh <land> [fast]          bakes one land: ground, scenery, light, plants, pictures for the horizon -> game/assets/lands/<land>
# WORK = folder for intermediate files, PY = python with numpy, scipy, pillow, trimesh + embree and bpy
set -e
H=$(cd "$(dirname "$0")" && pwd); G=$H/../../game; WORK=${WORK:-/tmp/haneulyeon}; PY=${PY:-python3}; W=$WORK/$1; mkdir -p $W/out; cd $H
GD="${GODOT:-godot} --path $G --xr-mode off"
bad() { grep -iE "error|at: |warn" | grep -vE "leaked|at exit|main.tscn|hand_tracking|get_setting" | head -20 || true; }
imp() { timeout 300 $GD --headless --import 2>&1 | bad; }
if [ "$1" = shared ]; then
  $PY tex.py $W/world_tex.png & $PY cards.py $W/leaf_cards.png & $PY sky.py $W & $PY ice_tex.py $W/ice_lake.png & $PY cloudsea.py $W/cloudsea.png & wait
  cp $W/world_tex.png $W/leaf_cards.png $W/clouds.png $W/noise.png $W/ice_lake.png $W/cloudsea.png $G/assets/world/
  $PY imports.py world; imp; exit
fi
if [ "$1" = props ]; then $PY props.py $W; $GD --headless --script res://dev/bake_world.gd -- $W props 2>&1 | bad; exit; fi
A=$G/assets/lands/$1; mkdir -p $A
$PY bake.py $1 $W $W/out $2
cp $W/out/ground_*.png $A/; $PY imports.py lands/$1
imp; $GD --headless --script res://dev/bake_world.gd -- $W $1 2>&1 | bad
if [ "$2" != nofar ]; then
  timeout 200 xvfb-run -a -s "-screen 0 1280x800x24" $GD --rendering-driver opengl3 --audio-driver Dummy --resolution 64x64 res://dev/bake_far.tscn -- $W res://assets/lands/$1/plants.scn 2>&1 | bad
  $PY far.py $W $W/out; cp $W/out/far_trees.png $W/out/far.json $A/
fi
$PY imports.py lands/$1; imp
