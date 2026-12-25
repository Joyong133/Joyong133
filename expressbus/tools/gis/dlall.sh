cd src; xargs -P 12 -L 1 sh -c 'curl -sfL --retry 4 -o "$1" "$0" || { rm -f "$1"; echo "miss $1"; }' < ../urls.txt; echo ALLDONE
