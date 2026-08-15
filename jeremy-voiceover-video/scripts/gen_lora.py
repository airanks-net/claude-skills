#!/usr/bin/env python3
"""gen_lora.py — batch-generate Jeremy (or any) Replicate Flux-LoRA stills for video B-roll.

Fires all prompts as parallel predictions, polls robustly, downloads PNGs.

Usage:
  gen_lora.py <out_dir> <prompts.txt>     # one prompt per line
Env:
  REPLICATE_API_TOKEN   (else read from ~/.claude/aigate/mcp-keys.env)
  LORA_VERSION          default = shoemoney/jshoe-flux-v3 version (trigger word: jshoe)
"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VERSION = os.environ.get("LORA_VERSION",
    "1147eaaa4ab92cc8e253c574453b3e9c8080805b4cb529efe8ff6a73a6af5fac")  # shoemoney/jshoe-flux-v3

def token():
    t = os.environ.get("REPLICATE_API_TOKEN")
    if t: return t
    f = Path.home() / ".claude/aigate/mcp-keys.env"
    for line in f.read_text().splitlines():
        if line.upper().startswith("REPLICATE_API_TOKEN"):
            return line.split("=", 1)[1].strip().strip('"\'')
    raise SystemExit("no REPLICATE_API_TOKEN")

TOK = token()
H = {"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"}

def api(method, url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=H, method=method)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode(), strict=False)  # strict=False: Replicate logs carry control chars

def run(idx, prompt, out_dir):
    p = api("POST", "https://api.replicate.com/v1/predictions", {
        "version": VERSION,
        "input": {"prompt": prompt, "aspect_ratio": "16:9", "num_outputs": 1,
                  "output_format": "png", "guidance_scale": 3, "num_inference_steps": 28},
    })
    pid = p["id"]
    for _ in range(75):
        time.sleep(4)
        d = api("GET", f"https://api.replicate.com/v1/predictions/{pid}")
        st = d.get("status")
        if st == "succeeded":
            o = d.get("output"); url = o[0] if isinstance(o, list) else o
            dst = os.path.join(out_dir, f"jeremy-{idx:02d}.png")
            urllib.request.urlretrieve(url, dst)
            return f"  jeremy-{idx:02d}.png ✓"
        if st in ("failed", "canceled"):
            return f"  jeremy-{idx:02d} {st}: {d.get('error')}"
    return f"  jeremy-{idx:02d} timed out"

def main():
    out_dir, prompts_file = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    prompts = [l.strip() for l in open(prompts_file) if l.strip() and not l.startswith("#")]
    print(f"generating {len(prompts)} LoRA stills (parallel)...")
    with ThreadPoolExecutor(max_workers=len(prompts)) as ex:
        for r in ex.map(lambda a: run(a[0] + 1, a[1], out_dir), enumerate(prompts)):
            print(r)

if __name__ == "__main__":
    main()
