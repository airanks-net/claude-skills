#!/usr/bin/env python3
"""inject_caption.py <scene.html> <text> <style> <out.html>
Inject a colorful, animated caption overlay into a 1920x1080 scene HTML (before </body>), so captions
burn in at render time WITHOUT needing ffmpeg/libass. One VO line per scene = perfect timing.
Styles: green (white text, green glow, dark bar) | pop (lime text, black stroke, punchy) | lower (lower-third bar).
"""
import sys, html as H

scene, text, style, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
t = H.escape(text)

STYLES = {
    "green": """
    #airsub{position:absolute;left:0;right:0;bottom:70px;text-align:center;z-index:9999;padding:0 140px;
      font-family:'Instrument Sans',system-ui,Arial,sans-serif;font-weight:800;font-size:52px;line-height:1.22;
      color:#fff;letter-spacing:.3px;
      text-shadow:0 0 3px #5fbb1f,0 2px 5px #5fbb1f,0 0 22px rgba(95,187,31,.65),0 3px 10px rgba(0,0,0,.9);
      opacity:0;animation:airsubIn .42s cubic-bezier(.2,.9,.25,1) .05s forwards;}
    #airsub b,#airsub .g{color:#8fe34a}
    #airsub::after{content:"";position:absolute;left:50%;bottom:-14px;width:120px;height:4px;transform:translateX(-50%);
      background:#5fbb1f;border-radius:3px;box-shadow:0 0 14px rgba(95,187,31,.9);
      opacity:0;animation:airsubBar .5s ease .18s forwards}
    @keyframes airsubIn{0%{opacity:0;transform:translateY(26px) scale(.94)}100%{opacity:1;transform:translateY(0) scale(1)}}
    @keyframes airsubBar{0%{opacity:0;width:0}100%{opacity:1;width:160px}}""",
    "pop": """
    #airsub{position:absolute;left:0;right:0;bottom:72px;text-align:center;z-index:9999;padding:0 120px;
      font-family:'Instrument Sans',system-ui,Arial,sans-serif;font-weight:900;font-size:58px;line-height:1.18;
      color:#22c55e;letter-spacing:.5px;text-transform:none;
      -webkit-text-stroke:2px #041a06;
      text-shadow:0 4px 0 #041a06,0 0 24px rgba(34,197,94,.6),0 4px 12px rgba(0,0,0,.9);
      opacity:0;animation:airsubPop .38s cubic-bezier(.18,1.3,.4,1) .04s forwards}
    @keyframes airsubPop{0%{opacity:0;transform:translateY(30px) scale(.86)}70%{transform:scale(1.05)}100%{opacity:1;transform:translateY(0) scale(1)}}""",
    "lower": """
    #airsubwrap{position:absolute;left:0;right:0;bottom:60px;display:flex;justify-content:center;z-index:9999;
      opacity:0;animation:airsubIn .4s ease .05s forwards}
    #airsub{max-width:1500px;padding:20px 42px;border-radius:12px;background:linear-gradient(90deg,rgba(6,20,8,.92),rgba(10,26,12,.86));
      border-left:6px solid #5fbb1f;box-shadow:0 10px 40px rgba(0,0,0,.6),0 0 0 1px rgba(95,187,31,.25);
      font-family:'Instrument Sans',system-ui,Arial,sans-serif;font-weight:700;font-size:46px;line-height:1.25;
      color:#eafbe0;text-align:left;text-shadow:0 2px 6px rgba(0,0,0,.8)}
    #airsub b,#airsub .g{color:#8fe34a}
    @keyframes airsubIn{0%{opacity:0;transform:translateY(24px)}100%{opacity:1;transform:translateY(0)}}""",
}
css = STYLES.get(style, STYLES["green"])
node = f'<div id="airsub">{t}</div>' if style != "lower" else f'<div id="airsubwrap"><div id="airsub">{t}</div></div>'
overlay = f"<style>{css}</style>{node}"

src = open(scene, encoding="utf-8").read()
low = src.lower()
i = low.rfind("</body>")
src = (src[:i] + overlay + src[i:]) if i != -1 else (src + overlay)
open(out, "w", encoding="utf-8").write(src)
