#!/bin/bash
# builds every character, creature and weapon into $1 (4 jobs at a time)
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
export PYTHONPATH=.
mkdir -p "$1"
printf '%s\n' "characters/hani.py $1" "characters/danhwi.py $1" "characters/seolha.py $1" "characters/eunbyeol.py $1" "characters/mujin.py $1" "characters/yeoul.py $1" "weapons.py $1" "weapons.py $1 jaksal" \
 "critters.py $1 dokkaebi" "critters.py $1 general,mask" "critters.py $1 boar,eoduk" "critters.py $1 imugi" "characters/npc.py $1 halmae,hunjang" "characters/npc.py $1 beodeul,sori" "characters/npc.py $1 beomsoe,bobusang" "characters/npc.py $1 maru" \
 "characters/isle.py $1 deogi,seokdol" "characters/isle.py $1 samchun,halmang" "characters/isle.py $1 yeonhwa" "characters/isle.py $1 yeongdeung" \
 "beasts.py $1 crab,straw" "beasts.py $1 buldol,mongdol" "beasts.py $1 harubang" \
 | xargs -P 4 -I{} sh -c "$PY {} 2>&1 | tail -4"
