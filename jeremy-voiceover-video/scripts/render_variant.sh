#!/usr/bin/env bash
# render_variant.sh <variant_name> <subtitle_style> <out_mp4>
# Injects a colorful caption into each scene, renders it (timed to manifest dur), concats, muxes VO.
set -euo pipefail
BASE="$(cd "$(dirname "$0")" && pwd)"
NAME="${1:?variant}"; STYLE="${2:-green}"; OUTMP4="${3:?out.mp4}"
VDIR="$BASE/v-$NAME"
INJ="$HOME/.claude/skills/jeremy-voiceover-video/scripts/inject_caption.py"
PORT=$(( 8810 + RANDOM % 80 ))
export NODE_PATH=/opt/homebrew/lib/node_modules
mkdir -p "$VDIR/_vid"

python3 -m http.server "$PORT" --directory "$VDIR" >/dev/null 2>&1 &
SRV=$!; trap 'kill $SRV 2>/dev/null' EXIT
sleep 1

# manifest -> "n dur text" lines
python3 - "$BASE/vo/manifest.json" <<'PY' > "$VDIR/_vid/meta.tsv"
import json,sys
for s in json.load(open(sys.argv[1])):
    print(f"{s['scene']}\t{s['dur']:.3f}\t{s['text']}")
PY

: > "$VDIR/_vid/clips.txt"
while IFS=$'\t' read -r n dur text; do
  idx=$(printf "%02d" "$n"); html="$VDIR/scene-$idx.html"
  [ -f "$html" ] || { echo "missing $html"; exit 1; }
  python3 "$INJ" "$html" "$text" "$STYLE" "$VDIR/scene-$idx.cap.html"
  rm -rf "$VDIR/_vid/raw-$idx"; mkdir -p "$VDIR/_vid/raw-$idx"
  webm=$(node "$BASE/render_scene.js" "http://localhost:$PORT/scene-$idx.cap.html" "$VDIR/_vid/raw-$idx" "$(awk -v d="$dur" 'BEGIN{printf "%d",d*1000}')")
  [ -f "$webm" ] || { echo "no webm $idx"; exit 1; }
  ffmpeg -nostdin -loglevel error -y -i "$webm" -t "$dur" \
    -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p" \
    -an -c:v libx264 -preset medium -crf 18 "$VDIR/_vid/scene-$idx.mp4"
  echo "file 'scene-$idx.mp4'" >> "$VDIR/_vid/clips.txt"
  echo "  [$NAME] scene $idx ✓"
done < "$VDIR/_vid/meta.tsv"

( cd "$VDIR/_vid" && ffmpeg -nostdin -loglevel error -y -f concat -safe 0 -i clips.txt -c copy silent.mp4 )
ffmpeg -nostdin -loglevel error -y -i "$VDIR/_vid/silent.mp4" -i "$BASE/vo/voice.mp3" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUTMP4"
echo "✓ $OUTMP4  ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUTMP4")s, subs=$STYLE)"
