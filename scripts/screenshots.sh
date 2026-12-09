#!/usr/bin/env bash
# Ambil screenshot laporan dengan Chrome headless (gerak dimatikan agar kartu tertangkap di posisi akhir).
# Jalankan aplikasi dulu:
#   python -m flask --app app run --port 5050
set -euo pipefail
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
BASE="${BASE:-http://localhost:5050}"
OUT="$(cd "$(dirname "$0")/.." && pwd)/docs/screenshots"
mkdir -p "$OUT"
Q="pemain=4&usia=10&menit=45&suasana=bebas"

shot() { # nama lebar tinggi skala path
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --no-first-run \
    --virtual-time-budget=8000 --force-prefers-reduced-motion --force-device-scale-factor="$4" \
    --window-size="$2,$3" --screenshot="$OUT/$1.png" "$5" 2>/dev/null
  echo "$OUT/$1.png"
}

# Chrome headless punya lebar jendela minimum ~500 px, jadi tampilan ponsel (390 px)
# dirender di dalam iframe selebar 390 px lalu dipotong.
phone() { # nama tinggi path
  local frame; frame="$(mktemp -t asobo).html"
  # iframe diletakkan di tengah karena sips memotong dari tengah gambar.
  printf '<body style="margin:0"><iframe src="%s" width="390" height="%s" style="border:0;display:block;margin:0 auto"></iframe>' "$BASE$3" "$2" > "$frame"
  shot "$1" 520 "$2" 2 "file://$frame" >/dev/null
  sips --cropToHeightWidth "$(( $2 * 2 ))" 780 "$OUT/$1.png" >/dev/null
  rm -f "$frame"
  echo "$OUT/$1.png"
}

shot 01-hasil-lebih-suka   1280 1640 1 "$BASE/?$Q&cara=lebih"
shot 02-hasil-bebas        1280 1640 1 "$BASE/?$Q&cara=bebas"
shot 03-sedang-dipakai     1280 1720 1 "$BASE/?$Q&cara=lebih&dipakai=284083,30549,254640,230802,244521"
shot 04-detail-kritik      1280 2000 1 "$BASE/game/30549?$Q&cara=lebih&kritik=singkat"
shot 05-hasil-kosong       1280 1000 1 "$BASE/?pemain=6&usia=10&menit=30&cara=wajib&suasana=keluarga"
phone 06-ponsel            1400 "/?$Q&cara=lebih"
shot 07-kenapa-catan       1280 1300 1 "$BASE/game/13?$Q&cara=lebih"
