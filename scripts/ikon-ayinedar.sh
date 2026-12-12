#!/usr/bin/env bash
# Âyinedâr simgeleri (S13.15.3; S28.5'ten beri ortak tasarımdan, kullanıcının kararları 2026-12-12). Kaynaklar
# `tasarim/simge/`'deki SVG'ler (`python -m risale_mcp.tasarim simgeler` üretir):
#   icon.svg, icon-kucuk.svg   sekme simgesi: zeminsiz, tarayıcının temasına göre açık ya da koyu (sekme.svg)
#   favicon.ico                SVG simgeyi tanımayan tarayıcılar: kum zeminli kare; 16 piksel sadeleştirilmiş
#                              çizimden (sekme-kum-16px.svg), 32–256 asıl çizimden (sekme-kum.svg), PNG'li ICO
#   icon.png (256), icon-192.png, icon-512.png   PWA "any" (uygulama-kum-yuvarlak.svg)
#   icon-maskable-512.png      PWA "maskable", çizim güvenli alanda (uygulama-kum-maskable.svg)
#   apple-touch-icon.png (180) Apple, kare; köşeleri telefon yuvarlar (uygulama-kum.svg)
#   packaging/sosyal/profil-1080.png   sosyal ağ profili (Instagram, S28.6): daireye kırpılır (profil-kum.svg)
# Çatıya (site-ayinedar/; read. ve lab. de simgeyi oradan alır) ve sohbetin kopyalarına yazar. Eklentilerin simgeleri
# ayrıdır (scripts/ikon.sh; connect. ve risalemcp.com, dizin başvurularına bağlı). Sonra: scripts/yayin.sh site, sohbet
#
#   scripts/ikon-ayinedar.sh
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
src="$root/tasarim/simge"
cd "$root/site-ayinedar"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
svg() { uvx -q --from cairosvg cairosvg "$1" -o "$2" --output-width "$3" --output-height "$3"; }
svg "$src/sekme-kum-16px.svg" "$tmp/16.png" 16
for s in 32 48 64 128 256; do svg "$src/sekme-kum.svg" "$tmp/$s.png" $s; done
python3 - "$tmp" <<'PY'
import struct, sys
from pathlib import Path
tmp = Path(sys.argv[1])
images = [(s, (tmp / f"{s}.png").read_bytes()) for s in (16, 32, 48, 64, 128, 256)]
head = struct.pack("<HHH", 0, 1, len(images))
offset, entries = 6 + 16 * len(images), b""
for s, data in images:                       # 256 piksel ICO'da 0 diye yazılır
    entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(data), offset)
    offset += len(data)
(tmp / "favicon.ico").write_bytes(head + entries + b"".join(d for _, d in images))
PY
cp "$tmp/favicon.ico" favicon.ico
cp "$src/sekme.svg" icon.svg
cp "$src/sekme.svg" icon-kucuk.svg
svg "$src/uygulama-kum-yuvarlak.svg" icon.png 256
svg "$src/uygulama-kum-yuvarlak.svg" icon-192.png 192
svg "$src/uygulama-kum-yuvarlak.svg" icon-512.png 512
svg "$src/uygulama-kum-maskable.svg" icon-maskable-512.png 512
svg "$src/uygulama-kum.svg" apple-touch-icon.png 180
mkdir -p ../packaging/sosyal
svg "$src/profil-kum.svg" ../packaging/sosyal/profil-1080.png 1080
# S13.15.4: sohbetin kendi kopyaları (servis kendi dosyalarından verir)
cp favicon.ico icon-kucuk.svg apple-touch-icon.png icon-192.png icon-512.png icon-maskable-512.png ../src/risale_mcp/sohbet_assets/
file ../packaging/sosyal/profil-1080.png favicon.ico icon.png icon-192.png icon-512.png icon-maskable-512.png apple-touch-icon.png
