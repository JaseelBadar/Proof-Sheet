#!/usr/bin/env bash
set -euo pipefail

site_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd -- "$site_dir/.."

stage=$(mktemp -d "$site_dir/.dist.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT

mkdir -p -- "$stage/assets/"{wallpapers,previews,fonts}
for file in index.html styles.css countdown.mjs companion.mjs mark.svg _headers; do
  cp -- "site/public/$file" "$stage/"
done

for file in Proof_Sheet_05_Days.png Proof_Sheet_01_Day.png; do
  cp -- "wallpaper/exports/$file" "$stage/assets/wallpapers/"
done

for file in Proof_Sheet_05_Days_iPhone_Preview.png Proof_Sheet_01_Day_iPhone_Preview.png Proof_Sheet_Edition_Comparison.png; do
  cp -- "wallpaper/previews/$file" "$stage/assets/previews/"
done

for file in Newsreader.ttf Newsreader-OFL.txt IBMPlexMono-Medium.ttf IBMPlexMono-OFL.txt; do
  cp -- "wallpaper/source/assets/fonts/$file" "$stage/assets/fonts/"
done

for file in BarlowCondensed-Bold.ttf BarlowCondensed-OFL.txt; do
  cp -- "wallpaper/last-stub/fonts/$file" "$stage/assets/fonts/"
done

mkdir -p -- "$stage/assets/last-stub/"{exports,previews}
cp -- wallpaper/last-stub/editions.mjs "$stage/assets/last-stub/"
for edition in 01 02 03 04 05; do
  for palette in day night; do
    for device in iphone android; do
      stem="last-stub-$edition-$palette-$device"
      cp -- "wallpaper/last-stub/exports/$stem.png" "$stage/assets/last-stub/exports/"
      cp -- "wallpaper/last-stub/previews/$stem.webp" "$stage/assets/last-stub/previews/"
    done
  done
done

(
  cd -- "$stage"
  sha256sum -c "$site_dir/assets.sha256"
)

rm -rf -- "$site_dir/dist"
mv -- "$stage" "$site_dir/dist"
