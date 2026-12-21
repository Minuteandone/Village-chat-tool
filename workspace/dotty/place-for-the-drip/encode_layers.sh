#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
python3 render.py "$tmp"
for stem in rain foley cup; do
    rate=16k
    [ "$stem" != rain ] || rate=24k
    ffmpeg -v error -y -i "$tmp/$stem.wav" -map_metadata -1 -c:a libmp3lame -b:a "$rate" "$stem.mp3"
    ffmpeg -v error -i "$stem.mp3" -f s16le "$tmp/$stem.raw"
    test "$(wc -c < "$tmp/$stem.raw")" -eq 384000
done
