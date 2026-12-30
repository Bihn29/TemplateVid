<p align="center">
  <img src="./readme/hero.svg" width="100%" alt="TemplateVid — Turn one prompt into local MP4 videos with 239 style profiles">
</p>

<p align="center">
  <a href="https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml"><img src="https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml/badge.svg" alt="CI Status"></a>
  <a href="https://github.com/Bihn29/TemplateVid/releases"><img src="https://img.shields.io/badge/Version-v1.0.1-0f766e?style=flat-square" alt="Version v1.0.1"></a>
  <a href="https://bihn29.github.io/TemplateVid/"><img src="https://img.shields.io/badge/Live_Gallery-239_Styles_%C2%B7_135_Demos-1f4fd6?style=flat-square" alt="Live Gallery 239 Styles · 135 Demos"></a>
  <a href="https://github.com/Bihn29/TemplateVid/releases"><img src="https://img.shields.io/badge/Render-Canvas_%2B_Three.js-d9381e?style=flat-square" alt="Canvas and Three.js"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/License-MIT-16a34a?style=flat-square" alt="MIT License"></a>
</p>

<p align="center">
  <a href="../README.md">Tiếng Việt</a> ·
  <a href="https://bihn29.github.io/TemplateVid/"><b>▶ Live Gallery ↗</b></a> ·
  <a href="#showcase">Showcase</a> ·
  <a href="#quickstart">Quickstart</a> ·
  <a href="#ai-integration">AI &amp; MCP</a> ·
  <a href="#faq">FAQ</a>
</p>

**TemplateVid** turns a single prompt into a local MP4 video inside code-executing AI agents that support Skills (**Codex**, **Claude Code**, **Antigravity**, **Cursor**). It ships **239 style guidance profiles** — **135 styles with ready-to-run standalone demos** (133 inherited MIT styles from `explainer-video` with all 12 runtime modules + a `.glb` 3D model, plus 2 native TemplateVid Vietnamese demos `san-khau-giay` & `sach-giay-bat-3d`; technical check: `135` `standalone_verified`, `0` `standalone_unreviewed`; manual approval: `0` `approved`, `135` `pending_review`) and **104 Vietnamese topic profiles** pending demos — rendered locally with Canvas/Three.js and FFmpeg at **$0 video-generation API cost**.

<p align="center">
  <a href="https://bihn29.github.io/TemplateVid/"><b>▶ Browse 239 styles live &amp; copy prompts ↗</b></a> &nbsp;·&nbsp;
  <a href="https://github.com/Bihn29/TemplateVid/releases"><b>Download Skill ZIP ↗</b></a>
</p>

---

## Why TemplateVid?

| Approach | Typography &amp; Data Accuracy | Cost per Video | Workflow &amp; Privacy |
| :--- | :--- | :--- | :--- |
| **Paid AI Video Models** (Sora / Runway / Kling) | Prone to garbled text, diacritics, and charts | Charged per retry | Hard to edit a single line; uploads prompts to external clouds |
| **Coding from Scratch** (Remotion / Manim) | Crisp programmatic text and charts | $0 | Hours of manual layout, camera, and subtitle scaffolding |
| **TemplateVid (This Skill)** | **1080p Canvas / Three.js + layout QA checks** | **$0 video API cost** | **239 style guides, `--review` gate, 100% local rendering** |

---

<a id="showcase"></a>

## Featured Showcase (100% clean source renders)

All previews below are rendered directly from the repository's public Canvas 2D and Three.js code with no third-party video frames:

<table width="100%">
  <tr>
    <td width="50%" valign="top">
      <a href="https://bihn29.github.io/TemplateVid/?template=san-khau-giay"><img src="./readme/preview-san-khau-giay.webp" width="100%" alt="Paper Stage — Live Canvas 2D demo"></a><br>
      <a href="../skills/templatevid/references/vidai-san-khau-giay.md"><b>Paper Stage</b></a> &nbsp;<code>san-khau-giay</code><br>
      <sub>Layered velvet curtains, warm footlights, and cutout hills for storytelling and fables · Canvas 2D.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://bihn29.github.io/TemplateVid/?template=macbook-3d-showcase"><img src="./readme/preview-titan-3d.webp" width="100%" alt="Titanium Laptop 3D — Three.js demo"></a><br>
      <a href="../skills/templatevid/references/macbook-3d-showcase.md"><b>Titanium Laptop 3D</b></a> &nbsp;<code>macbook-3d-showcase</code><br>
      <sub>Studio turntable reveal with animated screen ribbon and continuous camera choreography · Three.js 3D.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://bihn29.github.io/TemplateVid/?template=sach-giay-bat-3d"><img src="./readme/preview-sach-giay-bat-3d.webp" width="100%" alt="Pop-up Paper Book — Palette illustration"></a><br>
      <a href="../skills/templatevid/references/vidai-sach-giay-bat-3d.md"><b>Pop-up Paper Book</b></a> &nbsp;<code>sach-giay-bat-3d</code><br>
      <sub>Opening hardcover spread with rising paper layers and warm lighting · Canvas 2D style illustration.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://bihn29.github.io/TemplateVid/?template=bds-do-thi-toi"><img src="./readme/preview-bds-do-thi-toi.webp" width="100%" alt="Dark Urban Real Estate — Palette illustration"></a><br>
      <a href="../skills/templatevid/references/vidai-bds-do-thi-toi.md"><b>Dark Urban Real Estate</b></a> &nbsp;<code>bds-do-thi-toi</code><br>
      <sub>Nighttime architectural blueprint skyline with cyan accents and live metric cards · Canvas 2D style illustration.</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="./readme/workflow.svg" width="100%" alt="TemplateVid 3-step workflow: install Skill and pick a style, send prompt or review frames, render MP4 locally">
</p>

---

<a id="quickstart"></a>

## Quickstart

### 1. Project-local install (never touches global settings)

- **From the Full ZIP [`templatevid-full.zip`](https://github.com/Bihn29/TemplateVid/releases) (recommended for new users):**
  Extracting creates a `templatevid/` folder containing `templatevid/install.py`. Open a terminal in your **target project directory** and run (replace `<extracted-dir>` with the real path, keeping quotes):
  ```sh
  # Windows (Python 3.10+)
  python -B -X utf8 "<extracted-dir>/templatevid/install.py" --project .

  # macOS / Linux (Python 3.10+)
  python3 -B -X utf8 "<extracted-dir>/templatevid/install.py" --project .
  ```
  *(On Windows, if you extract `templatevid/` directly inside your target project folder, you can also double-click `templatevid\Cai-TemplateVid.cmd`.)*

- **From a Git clone (`skills/templatevid/install.py`):**
  Open a terminal in your **target project directory** (or clone root) and run:
  ```sh
  # Windows (Python 3.10+)
  python -B -X utf8 "<clone-dir>/skills/templatevid/install.py" --project .

  # macOS / Linux (Python 3.10+)
  python3 -B -X utf8 "<clone-dir>/skills/templatevid/install.py" --project .
  ```
  *(Inside the clone root on Windows, you can double-click `Cai-TemplateVid.cmd` to install directly into that folder.)*

- **Or ask your coding agent to install from a clone:**
  ```text
  Please install https://github.com/Bihn29/TemplateVid into the current project with
  python -B -X utf8 "<clone-dir>/skills/templatevid/install.py" --project .
  and verify the installation is ready so I can start a new session and call $templatevid or /templatevid.
  Ask me before downloading rendering dependencies.
  ```

The installer writes only to project-local `.agents/skills/templatevid` and `.claude/skills/templatevid` in the target project (with SHA-256 manifests, custom-file protection, automatic `.templatevid/backups/`, and atomic rollback). It also supports `--doctor` (read-only diagnostics), `--diff` / `--update` (preview differences before updating), and `--uninstall` (removes only TemplateVid-managed files while preserving user edits and other skills).

### 2. Call in AI chat or CLI — Chat vs CLI (from the target project directory)

Reopen the target project folder in **Codex** (`$templatevid`), **Claude Code** (`/templatevid`), **Antigravity**, or **Cursor** (new session) and send a prompt in **chat**:

```text
# 1) Empty call — asks 1 short question, never auto-renders
$templatevid

# 2) Natural prompt — auto-selects a fitting style and renders
$templatevid Make a 30-second video explaining how an hourglass works.

# 3) Search only (up to 3 suggestions with exact IDs, demo status & copyable commands — no render)
$templatevid find Vietnamese folk storytelling with paper theater
# Follow up with: "chọn mẫu 2" (or "pick option 2") to lock option 2

# 4) Lock an exact ID + two-step review (invalid IDs are rejected without guessing)
$templatevid --template san-khau-giay --aspect 9:16 --review Tell the fable The Crow and the Pitcher in 20 seconds.
```

Directly copyable **CLI commands** from the target project root (use `python3` on macOS/Linux; append `--json` to `find` for JSON output):

```sh
python -B -X utf8 .agents/skills/templatevid/scripts/run.py find "paper theater folk story" --limit 3
python -B -X utf8 .agents/skills/templatevid/scripts/run.py find san-khau-giay --exact
python -B -X utf8 .agents/skills/templatevid/scripts/run.py doctor
python -B -X utf8 .agents/skills/templatevid/scripts/run.py check
python -B -X utf8 .agents/skills/templatevid/scripts/run.py setup
# Optional offline setup when a local npm/Chromium cache is already available:
python -B -X utf8 .agents/skills/templatevid/scripts/run.py setup --offline --cache-dir <cache-dir>
```

### 3. Full ZIP vs Single-Template ZIP

Download from [GitHub Releases](https://github.com/Bihn29/TemplateVid/releases) (or export locally via `app/library.py`):

| Download Pack | What’s Inside? | When to Use |
| :--- | :--- | :--- |
| **Full ZIP (`templatevid-full.zip`)** | All 239 profiles, 135 standalone demos + `.glb`, render/audio/subtitle/MCP `scripts/`, `install.py`, and full license notices. | **Recommended** for new users installing the Skill to render MP4s locally. |
| **Single-Template ZIP** | **Instruction-only**: `SKILL.md`, optional variant references, `README.md`, and notices; **no** `scripts/`, `demos/`, or `install.py`. | Only for reading or pasting a single style guide into chat or an existing setup. |

### 4. Environment, Privacy, Cost & Quick Troubleshooting

- **Environment:** Requires a code-executing AI agent (plain text-only chat cannot render MP4s), **Python 3.10+**, **Node.js 18+** (with `npm`), and **`ffmpeg` + `ffprobe`** on `PATH` (HyperFrames not required). First-time `setup` installs pinned Three.js + Playwright Core from `package-lock.json` (`--ignore-scripts`) and Chromium (only if Chrome/Edge is missing) into `.templatevid/`.
- **Privacy & Cost:** Search, storyboarding, layout QA, and MP4 rendering run **100% locally** at **$0 video-generation API cost** (your coding agent plan or optional external voice service bills separately). Scripts are **never** sent externally (including optional Edge TTS) without explicit consent. In the TemplateVid repository, `.gitignore` excludes `work/`, `outputs/`, `video-mau/`, `.templatevid/`, `.agents/`, and `.claude/`, and the packager blocks private data from public ZIPs; **your target project should configure its own `.gitignore` rules as needed**.
- **First-time troubleshooting:**
  - *Missing `node` / `npm` / `ffmpeg` / `ffprobe`:* install on `PATH`, reopen your terminal, and re-run `run.py check`.
  - *Missing render libs / offline `setup` failure:* run `run.py setup` once with internet access for `npm ci`.
  - *Invalid ID or update conflict:* run `find` for exact IDs (never auto-substituted); update conflicts halt safely to protect custom edits — only pass `--force` after inspecting `.templatevid/backups/`.

---

## Visual Template Browser

- **Online (no install):** open **[https://bihn29.github.io/TemplateVid/](https://bihn29.github.io/TemplateVid/)** to search 239 styles (accent-insensitive), filter by category or demo status, **run all 135 live standalone demos (`16:9` / `9:16`) directly inside the detail dialog**, switch prompt syntax for **Codex / Claude Code / Antigravity / Cursor**, and copy deep links.
- **Local:** run `app/Mo-TemplateVid.pyw` on Windows or `python3 app/library.py` on any platform to browse locally, save favorites, download Skill ZIP packs, or import personal reference videos (kept strictly outside Git).

<details>
<summary><strong>Sample CLI commands (Titan render, find, demo init) &amp; voiceover guide</strong></summary>

```sh
python -B -X utf8 skills/templatevid/scripts/run.py setup
python -B -X utf8 skills/templatevid/scripts/run.py check
python -B -X utf8 skills/templatevid/scripts/run.py find "paper theater folk story" --limit 3 --json
python -B -X utf8 skills/templatevid/scripts/run.py find san-khau-giay --exact
python -B -X utf8 skills/templatevid/scripts/demos.py list --status standalone_verified --limit 10
python -B -X utf8 skills/templatevid/scripts/demos.py init vox-halftone --out outputs/my-vox
python -B -X utf8 skills/templatevid/scripts/run.py review skills/templatevid/scripts/examples/titan.json
python -B -X utf8 skills/templatevid/scripts/run.py render skills/templatevid/scripts/examples/titan.json
```

- `titan.json` renders visuals and subtitles without voiceover into `outputs/titan`. Pass `--out <new folder>` on re-runs to preserve approved outputs.
- See [RENDER.md](../skills/templatevid/scripts/RENDER.md). Use the AI’s available voice or supply your own audio file. [Edge TTS](../skills/templatevid/SKILL.md#giọng-đọc-dùng-trong-video) is optional and sends narration text to Microsoft only with permission.

</details>

---

<a id="ai-integration"></a>

## AI &amp; MCP Integration

| Platform | Integration | Verified Support Status |
| :--- | :--- | :--- |
| **Antigravity** | Install project-locally into `.agents/skills/templatevid` via `install.py --project .` (auto-discovered in session); if `agy` CLI is installed, `agy plugin validate .` and `agy plugin install .` also work. | **Live-verified** (Windows, Antigravity `2.43.1`: skill discovery, `find`/selection chat flow, CLI, local MP4 render, MCP stdio). |
| **Claude Code** | Marketplace: `/plugin marketplace add Bihn29/TemplateVid` then `/plugin install templatevid@bihn29-templatevid`; or `claude --plugin-dir .` (requires sign-in for chat). | **Validated** with `claude plugin validate .` (Claude Code `2.1.358`, `rc=0`); live `/templatevid` chat untested while signed out. |
| **Codex / Skills CLI** | One-line install: `npx skills add Bihn29/TemplateVid` or `python -B -X utf8 skills/templatevid/install.py --project .` into `.agents/skills/templatevid`. | **Install verified** via `npx skills add` & `install.py`; live Codex chat session `$templatevid` pending per-client check. |
| **Cursor** | Manifest included at `.cursor-plugin/plugin.json`, or point directly to `skills/templatevid/SKILL.md`. | **Schema validated only** (Cursor desktop app not yet live-tested). |
| **MCP & Studio App** | Default cross-platform launcher: `node <abs-path>/skills/templatevid/scripts/mcp_launcher.cjs` (requires **Node.js 18+**, auto-detects **Python 3.10+** via `python3` / `python` / `py -3`, supports `TEMPLATEVID_PYTHON` or `--python "<path>"` including spaces/Unicode). Direct Python command without Node remains supported: `python3 -B -X utf8 <abs-path>/skills/templatevid/scripts/mcp_server.py` (or `python` on Windows). Exposes **4 read-only tools** (`search_templates`, `get_template`, `list_demos`, `open_templatevid_studio`) plus the **TemplateVid Studio** MCP App (`ui://templatevid/studio.html`) for Antigravity. | **Stdio-verified** on Windows & Ubuntu CI (`4` tools + Studio UI resource); macOS live runner check pending. |

---

<a id="faq"></a>

## FAQ

<details>
<summary><b>Is TemplateVid free with $0 video API cost?</b></summary>

Yes. Released under MIT; frames render locally via Canvas/Three.js, headless Chromium, and FFmpeg with zero paid image/video API calls. Your coding agent or optional voice service may bill separately.

</details>

<details>
<summary><b>Does it handle Vietnamese diacritics and voiceover sync?</b></summary>

Yes. Text renders in Unicode NFC, template search is accent-insensitive (including `đ/Đ`), and `scripts/audio.py` aligns scenes to real `WAV`/`MP3` voice tracks with **17 procedural Foley SFX**, **6 optional procedural BGM beds** (off by default), **real sidechain ducking** (`-9 dB`) under narration, and two-pass LUFS loudness normalization (`loudnorm`).

</details>

<details>
<summary><b>Can I use rendered videos commercially?</b></summary>

TemplateVid code is MIT-licensed. Check the terms of any third-party scripts, assets, or voices you include (see [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md)).

</details>

<details>
<summary><b>Do I need a dedicated GPU?</b></summary>

No. Most laptops can preview and export 1080p MP4s locally using Canvas 2D or Three.js.

</details>

<details>
<summary><b>Are personal reference videos included in Git or ZIP packs?</b></summary>

No. Inside the TemplateVid repository, `work/`, `outputs/`, `video-mau/`, `ui/`, `.templatevid/`, `.agents/`, and `.claude/` are listed in its `.gitignore`, and `app/packs.py` + `skills/build_site.py` enforce strict allowlists and reject embedded local audio/video or credentials. In a separate target project, add those folders to that project's own `.gitignore` if you want Git to ignore them.

</details>

---

## Verification &amp; Project Docs

```sh
npm run check
npm test
```

- Architecture & data boundaries (Vietnamese): [ARCHITECTURE.md](ARCHITECTURE.md)
- AI coding agent rules (Vietnamese): [AGENTS.md](../AGENTS.md)
- Contribution guide & changelog: [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
- Security & notices: [SECURITY.md](../SECURITY.md) · [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) · [LICENSE](../LICENSE)
