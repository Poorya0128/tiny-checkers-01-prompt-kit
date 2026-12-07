#!/bin/bash
# Paired net screen: teacher = house search + net eval (64k nodes) vs perturbed nodes-32k+1 house, fixed game seeds.
# usage: ./screen.sh net.json tag from to [nodes]   (8 workers) ; then: python3 cmp.py net0 tag
cd "$(dirname "$0")"; mkdir -p res; net=$1; tag=$2; a=$3; b=$4; nodes=${5:-64000}
n=$(( (b - a + 1 + 7) / 8 )); rm -f res/$tag.w*
for i in 0 1 2 3 4 5 6 7; do s=$((a + i*n)); e=$((s + n - 1)); [ $e -gt $b ] && e=$b
  node gen.mjs eval $net $s $e res/$tag.w$i $nodes > /dev/null 2>&1 & done; wait
cat res/$tag.w* | sort -n > res/$tag.txt; rm -f res/$tag.w*
