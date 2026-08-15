#!/usr/bin/env bash
# build_vo.sh <voice> <script.txt> <out_dir>
#
# Synthesize each line of script.txt in a cloned voice on the LAN TTS box
# (192.168.1.5:8200), pull the wavs back, measure real durations, and emit:
#   <out_dir>/scene-NN.wav   per-scene audio
#   <out_dir>/voice.mp3      full concatenated voiceover
#   <out_dir>/voice.srt      subtitles timed to the measured durations
#   <out_dir>/manifest.json  [{scene,text,start,end,dur}] — the timing map for video assembly
#
# Text is base64-passed to the remote to survive quotes/apostrophes. Runs ffprobe/ffmpeg locally.
set -euo pipefail

VOICE="${1:?voice: jeremy|amber|brandi|trump}"
SCRIPT="${2:?script.txt (one scene per line; blank and #-comment lines ignored)}"
OUT="${3:?out_dir}"
HOST="${VO_HOST:-192.168.1.5}"
USER_AT="shoemoney@$HOST"
TOOLKIT="${VO_TOOLKIT:-\$HOME/Services/VoiceStudioLaravel}"   # remote path ($HOME expands remotely)
REMOTE_TMP="/tmp/vo_build_$$"

command -v ffprobe >/dev/null || { echo "need ffmpeg/ffprobe locally"; exit 1; }
[ -f "$SCRIPT" ] || { echo "no script: $SCRIPT"; exit 1; }
mkdir -p "$OUT"

# 1. server reachable?
code=$(ssh "$USER_AT" "curl -s -o /dev/null -w '%{http_code}' localhost:8200/v1/models" 2>/dev/null || echo 000)
[ "$code" = "200" ] || { echo "TTS server $HOST:8200 not responding (got $code). Start it in $TOOLKIT first."; exit 1; }
ssh "$USER_AT" "mkdir -p $REMOTE_TMP"

# 2. read scenes (bash 3.2-safe; skip blank / #-comment lines)
SCENES=()
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in ''|'#'*|' '*'#'*) [ -z "${line// }" ] && continue ;; esac
  [ -z "${line// }" ] && continue
  case "${line#"${line%%[![:space:]]*}"}" in '#'*) continue ;; esac
  SCENES+=("$line")
done < "$SCRIPT"
n=${#SCENES[@]}
[ "$n" -gt 0 ] || { echo "no scenes in $SCRIPT"; exit 1; }
echo "synthesizing $n scenes in '$VOICE' on $HOST ..."

# 3. synth each scene remotely, pull back
i=0
for text in "${SCENES[@]}"; do
  i=$((i+1)); idx=$(printf "%02d" "$i")
  b64=$(printf '%s' "$text" | base64 | tr -d '\n')
  ssh "$USER_AT" "cd $TOOLKIT && T=\$(printf '%s' '$b64' | base64 -D) && ./say $VOICE \"\$T\" --no-play --out $REMOTE_TMP/scene-$idx.wav >/dev/null 2>&1"
  scp -q "$USER_AT:$REMOTE_TMP/scene-$idx.wav" "$OUT/scene-$idx.wav"
  echo "  scene $idx ✓  ${text:0:60}"
done
ssh "$USER_AT" "rm -rf $REMOTE_TMP"

# 4. durations -> srt + manifest + concat list
srt="$OUT/voice.srt"; : > "$srt"
man="$OUT/manifest.json"; echo "[" > "$man"
: > "$OUT/concat.txt"
fmt(){ awk -v s="$1" 'BEGIN{h=int(s/3600);r=s-h*3600;m=int(r/60);sec=r-m*60;printf "%02d:%02d:%06.3f\n",h,m,sec}' | sed 's/\./,/'; }
t=0
i=0
for text in "${SCENES[@]}"; do
  i=$((i+1)); idx=$(printf "%02d" "$i")
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/scene-$idx.wav")
  start="$t"; end=$(awk -v a="$t" -v d="$dur" 'BEGIN{printf "%.3f",a+d}')
  echo "file 'scene-$idx.wav'" >> "$OUT/concat.txt"
  printf '%d\n%s --> %s\n%s\n\n' "$i" "$(fmt "$start")" "$(fmt "$end")" "$text" >> "$srt"
  esc=$(printf '%s' "$text" | sed 's/\\/\\\\/g; s/"/\\"/g')
  sep=$([ "$i" -lt "$n" ] && echo "," || echo "")
  printf '  {"scene":%d,"text":"%s","start":%s,"end":%s,"dur":%s}%s\n' "$i" "$esc" "$start" "$end" "$dur" "$sep" >> "$man"
  t="$end"
done
echo "]" >> "$man"

# 5. concat wavs -> voice.mp3
( cd "$OUT" && ffmpeg -nostdin -loglevel error -y -f concat -safe 0 -i concat.txt -codec:a libmp3lame -b:a 192k voice.mp3 )
rm -f "$OUT/concat.txt"
echo "✓ $OUT/voice.mp3 · voice.srt · manifest.json   (total ${t}s, $n scenes)"
