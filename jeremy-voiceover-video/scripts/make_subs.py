#!/usr/bin/env python3
"""make_subs.py <manifest.json> <out.ass> [style]
Build colorful, animated ASS subtitles from the VO manifest — big bold captions with a brand-green
outline, drop shadow (legible over any footage), and a per-line pop+fade so they feel alive.
Styles: 'green' (default, green outline) | 'pop' (green text, white outline) | 'lower' (lower-third bar).
Burn with:  ffmpeg -i in.mp4 -vf "ass=out.ass" -c:a copy out_subbed.mp4
"""
import json, sys

manifest, out = sys.argv[1], sys.argv[2]
style = sys.argv[3] if len(sys.argv) > 3 else "green"

# ASS colours are &HAABBGGRR.  brand green #5fbb1f -> BGR 1fbb5f ; lime #22c55e -> 5ec522
GREEN = "&H001FBB5F"; LIME = "&H005EC522"; WHITE = "&H00FFFFFF"; BLACK = "&H00000000"; SHADOW = "&H80000000"

# Style presets: (PrimaryColour, OutlineColour, Outline px, Shadow px, MarginV, extra_tag)
PRESETS = {
    "green": (WHITE, GREEN, 5, 3, 90, r"{\fad(120,120)\t(0,160,\fscx110\fscy110)\t(160,300,\fscx100\fscy100)}"),
    "pop":   (LIME,  BLACK, 6, 4, 90, r"{\fad(100,140)\t(0,140,\fscx112\fscy112)\t(140,280,\fscx100\fscy100)}"),
    "lower": (WHITE, GREEN, 3, 2, 60, r"{\fad(150,150)}"),
}
pc, oc, outline, shadow, marginv, tag = PRESETS.get(style, PRESETS["green"])

def ts(s):
    cs = int(round(s * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); sec, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{sec:02d}.{cs:02d}"

header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Air,Arial,66,{pc},&H000000FF,{oc},{SHADOW},-1,0,0,0,100,100,0.4,0,1,{outline},{shadow},2,140,140,{marginv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, Effect, Text
"""

lines = []
for s in json.load(open(manifest)):
    text = s["text"].replace("\n", " ").strip()
    # keep lines readable: soft-break very long captions near the middle
    if len(text) > 68:
        words = text.split(); mid = len(words) // 2
        text = " ".join(words[:mid]) + r"\N" + " ".join(words[mid:])
    lines.append(f"Dialogue: 0,{ts(s['start'])},{ts(s['end'])},Air,,0,0,0,,{tag}{text}")

open(out, "w").write(header + "\n".join(lines) + "\n")
print(f"wrote {out} ({len(lines)} cues, style={style})")
