# 🤖 AIR Claude Skills

**Open-source [Claude Code](https://claude.com/claude-code) skills, built and battle-tested in
production by [airanks](https://airanks.net).**

[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e.svg)](./LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Skill-5A67D8.svg)](https://claude.com/claude-code)
[![Skills](https://img.shields.io/badge/skills-1-blue.svg)](#-skills-in-this-repo)
[![airanks](https://img.shields.io/badge/airanks-AI%20optimization-1fbb5f.svg)](https://airanks.net)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](#-contributing)

---

## 🧭 What is AIR?

**AIR (Artificial Intelligence Ranking)**, by **airanks**, makes **AI optimization** visible: it
measures how a brand or page actually shows up *inside* AI answers — ChatGPT and the rest of the
AI-assistant landscape — with confidence intervals instead of a single vanity number. Look up any
site's AI Rank at **[airanks.net](https://airanks.net)**, or carry that signal in your browser with
the **[airanks toolbar](https://airanks.net/toolbar)**.

This repo is where the tooling *behind* airanks — the Claude Code skills that write our copy,
narrate our demos, and automate the boring parts of shipping — gets open-sourced. 🎁

---

## 📚 Table of Contents

- [What is AIR?](#-what-is-air)
- [Skills in this repo](#-skills-in-this-repo)
- [Pipeline architecture](#-pipeline-architecture)
- [Install](#-install)
- [Quickstart](#-quickstart)
- [Scripts reference](#-scripts-reference)
- [Prerequisites](#-prerequisites)
- [Shared authentication](#-shared-authentication)
- [The rest of the AIR ecosystem](#-the-rest-of-the-air-ecosystem)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🧩 Skills in this repo

| Skill | What it does | Status |
|---|---|---|
| [`jeremy-voiceover-video`](./jeremy-voiceover-video) | Script → voice-cloned narration → face-LoRA B-roll → hybrid scenes → animated subtitles → ffmpeg render → **N** jury-ranked variant cuts | ✅ shipped |

> More AIR-built skills land here over time — this repo is meant to grow, not stay a
> single-skill drop. 🌱

<details>
<summary><b>🎬 <code>jeremy-voiceover-video</code> — full description</b></summary>

Produces broadcast-quality **narrated tutorial / promo / demo / explainer videos** end to end,
voiced in Jeremy Schoemaker's cloned voice, intercut with real UI screenshots and cinematic B-roll
generated from his Replicate face LoRA:

- 🎙️ Scene-segmented script → voiceover in a cloned voice (`jeremy`, `amber`, `brandi`, `trump`)
- ⏱️ A per-scene timing manifest that drives both subtitle timing *and* how long each visual holds
- 🧑‍🎨 Cinematic B-roll stills of Jeremy from his Flux face LoRA (`shoemoney/jshoe-flux-v3`, trigger
  word `jshoe`) for the "talking" moments
- 🖥️ Hybrid scenes mixing brand motion graphics with real product screenshots, rendered from HTML
  via headless-Chromium screen recording
- 💬 Colorful, **animated** (never boring-white) burned-in subtitles, plus a toggleable `.ass` /
  `.srt` sidecar
- 🎞️ ffmpeg assembly into a clean `1920×1080` H.264 + AAC `+faststart` MP4
- 🏆 Optional **N variant cuts**, contact-sheeted and scored by a multi-model jury that ranks and
  names the winner
- 🎭 Orchestrated end to end with **Fable** (planning/jury) driving **Sonnet** (scene-HTML build)
  and **Haiku** (research)

Built to produce the airanks toolbar's own launch and tutorial videos, but the pipeline
(script → voice → visuals → subtitles → render → jury) is general-purpose for any narrated
product video.

</details>

---

## 🏗️ Pipeline architecture

How `jeremy-voiceover-video` turns a script into ranked, ready-to-ship MP4s:

```mermaid
flowchart LR
    A["📝 script.txt<br/>one scene per line"] --> B["🎙️ build_vo.sh<br/>LAN TTS · 192.168.1.5:8200"]
    B --> C["⏱️ manifest.json<br/>scene, text, start, end, dur"]

    C --> D["🧑‍🎨 gen_lora.py<br/>Replicate Flux LoRA<br/>jshoe-flux-v3"]
    C --> E["🖥️ render_scene.js<br/>Playwright · full Chromium<br/>1920×1080 scene HTML"]

    D --> F["🎞️ hybrid scenes<br/>Jeremy B-roll ⇄ product screenshot"]
    E --> F

    F --> G["💬 inject_caption.py<br/>burned-in animated captions"]
    G --> H["🎬 render_variant.sh<br/>render · concat · mux voice.mp3"]

    H --> I{"N variant cuts?"}
    I -->|yes| J["🏆 contact sheet + jury<br/>Fable-chaired, vision models"]
    J --> K["📦 1-name.mp4 · 2-name.mp4 · 3-name.mp4<br/>ranked H.264/AAC"]
    I -->|no| K

    C -.->|voice.srt sidecar| K
    C -.->|make_subs.py → .ass sidecar| K
```

Segmenting by scene is the whole trick: a known line of text plus its *measured* audio duration
gives perfect subtitle sync **and** cuts that land on the beat, without hand-timing anything. ⏳

---

## 📥 Install

Claude Code skills are just a folder with a `SKILL.md` — no build, no registration step.

```bash
git clone https://github.com/airanks-net/claude-skills.git
# or your fork/mirror

# copy (or symlink) the skill you want into a project's or your personal skills directory
cp -r claude-skills/jeremy-voiceover-video ~/.claude/skills/
```

Claude Code auto-discovers skills by their `SKILL.md` frontmatter (`name` + `description`).
Open a session anywhere the skill is installed and just ask for what it does — e.g. *"make a
tutorial voiceover video"* — and Claude picks it up automatically. No slash command to memorize. ✨

## 🚀 Quickstart

1. **Confirm the LAN TTS server is up** (see [Prerequisites](#-prerequisites)):
   ```bash
   curl -s -o /dev/null -w '%{http_code}' http://192.168.1.5:8200/v1/models   # → 200
   ```
2. **Write a scene-per-line script** to `script.txt` (first person, ~150 wpm — a 12-word line ≈ 5s).
3. **In a Claude Code session with the skill installed, just ask:**
   > "Make a narrated tutorial video from this script, voiced as Jeremy, with 3 variant cuts."

   Claude drives the phases in order — script → VO → LoRA stills → (Fable) variant briefs →
   (Sonnet) scenes → subtitles → render → (Fable) jury → ranked output — invoking the scripts
   below along the way.

---

## 🛠️ Scripts reference

Every script lives in [`jeremy-voiceover-video/scripts/`](./jeremy-voiceover-video/scripts) and is
called directly by the skill's own instructions — not a CLI you're expected to memorize, but here's
what each one does:

| Script | Usage | Does |
|---|---|---|
| `build_vo.sh` | `build_vo.sh <voice> <script.txt> <out_dir>` | Synthesizes each script line on the LAN TTS box, pulls the wavs back, measures real durations, emits `scene-NN.wav`, `voice.mp3`, `voice.srt`, `manifest.json` |
| `gen_lora.py` | `gen_lora.py <out_dir> <prompts.txt>` | Fires all B-roll prompts as parallel Replicate predictions (`jshoe-flux-v3`), polls, downloads `jeremy-NN.png` |
| `render_scene.js` | `render_scene.js <url> <outDir> <durationMs>` | Records a full-Chromium 1920×1080 video of a scene page via Playwright's `recordVideo` |
| `inject_caption.py` | `inject_caption.py <scene.html> <text> <style> <out.html>` | Injects a colorful, animated caption overlay (`green` \| `pop` \| `lower`) into a scene before render — no ffmpeg/libass needed |
| `make_subs.py` | `make_subs.py <manifest.json> <out.ass> [style]` | Builds a colorful, animated `.ass` subtitle file from the VO manifest as a toggleable sidecar (`green` \| `pop` \| `lower`) |
| `render_variant.sh` | `render_variant.sh <variant_name> <subtitle_style> <out_mp4>` | Injects captions per scene, renders each, concats, and muxes `voice.mp3` into one variant MP4 |

<details>
<summary>💡 Caption styles at a glance</summary>

| Style | Look |
|---|---|
| `green` | White text, brand-green glow, dark bar (default) |
| `pop` | Lime text, black stroke, punchy |
| `lower` | Lower-third bar |

</details>

---

## ✅ Prerequisites

<details open>
<summary><b>What you need before running <code>jeremy-voiceover-video</code></b></summary>

| Requirement | Details |
|---|---|
| 🎙️ **LAN voice-clone TTS** | `192.168.1.5:8200`, mlx-audio (Qwen3-TTS), OpenAI-style `/v1/audio/speech`. Toolkit: `~/Services/VoiceStudioLaravel` |
| 🎨 **Replicate API token** | `REPLICATE_API_TOKEN` (or `~/.claude/aigate/mcp-keys.env`) for the `shoemoney/jshoe-flux-v3` face-LoRA model |
| 🖥️ **Full Chromium** | Not `headless_shell` — `render_scene.js` needs `recordVideo`, which requires the full browser build |
| 🎭 **Playwright (Node)** | Global module expected at `/opt/homebrew/lib/node_modules` (`NODE_PATH`) |
| 🎞️ **ffmpeg / ffprobe** | Local, for measuring durations and the final render/mux |
| 🐍 **Python 3** | For `gen_lora.py`, `inject_caption.py`, `make_subs.py` |

This is a **LAN-and-local production pipeline**, not a hosted service — it assumes the same home
infrastructure it was built on. Point the host/token/paths at your own equivalents to reuse it
elsewhere.

</details>

---

## 🔐 Shared authentication

Across the wider **AIR / airanks** client ecosystem (CLIs, SDKs, the MCP server, the toolbar), every
official client resolves auth the **same way**, so one login works everywhere:

1. `AIR_API_KEY` env var — explicit intent, always wins
2. `~/.config/air/auth.json` — written by any client's `login`, read by all of them
3. else **anonymous** (no token)

> ℹ️ **This repo doesn't call the airanks API directly** — `jeremy-voiceover-video` talks to a LAN
> TTS box and Replicate, not `api/v1`. This convention is documented here for consistency with the
> rest of the AIR ecosystem below, in case a future skill in this repo needs it.

---

## 🌐 The rest of the AIR ecosystem

`claude-skills` is one repo in a family of open-source AIR clients, all under
[`airanks-net`](https://github.com/airanks-net):

| Repo | What it is |
|---|---|
| [`chrome-extension`](https://github.com/airanks-net/chrome-extension) | The AIR Chrome toolbar — any site's AI Rank, its LLM/AI files, and who AI cites it alongside |
| [`node-cli`](https://github.com/airanks-net/node-cli) | `air` — the reference airanks CLI (Node) |
| [`rust-cli`](https://github.com/airanks-net/rust-cli) | `air` CLI in Rust |
| [`go-cli`](https://github.com/airanks-net/go-cli) | `air` CLI in Go |
| [`composer-package`](https://github.com/airanks-net/composer-package) | `airanks-net/api-client` — PHP client |
| [`homebrew-tap`](https://github.com/airanks-net/homebrew-tap) | Homebrew tap for the `air` CLI |
| [`mcp-server`](https://github.com/airanks-net/mcp-server) | AIR MCP server — `air_rank` / `air_files` / `air_search` tools for any MCP agent |
| [`js-sdk`](https://github.com/airanks-net/js-sdk) | AIR JS/TS SDK, Node & browser |
| [`python-sdk`](https://github.com/airanks-net/python-sdk) | AIR Python SDK (`pip install airanks`) |
| [`agent-toolkit`](https://github.com/airanks-net/agent-toolkit) | Give any agent AIR — MCP/CLI/REST usage for Claude, Codex, Cursor, Hermes |
| [`acp-agent`](https://github.com/airanks-net/acp-agent) | AIR as a BeeAI Agent Communication Protocol agent |
| [`acp-zed`](https://github.com/airanks-net/acp-zed) | AIR as a Zed Agent Client Protocol agent |

---

## 🤝 Contributing

Issues and PRs welcome — new AIR-built skills, fixes, and improvements to the existing ones. Keep
each skill self-contained in its own directory with a `SKILL.md` at the root.

## 📄 License

[MIT](./LICENSE) © Jeremy Schoemaker ([airanks.net](https://airanks.net))

---

<div align="center">

Built with 🩵 (and a lot of ffmpeg flags) by **[airanks](https://airanks.net)** —
AI optimization, made visible.

</div>
