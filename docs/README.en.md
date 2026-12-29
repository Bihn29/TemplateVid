<p align="center">
  <img src="./readme/hero.svg" width="100%" alt="TemplateVid — Turn one prompt into local MP4 videos with 239 style profiles">
</p>

<p align="center">
  <a href="https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml"><img src="https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml/badge.svg" alt="CI Status"></a>
  <a href="https://bihn29.github.io/TemplateVid/"><img src="https://img.shields.io/badge/Live_Gallery-239_Styles-1f4fd6?style=flat-square" alt="Live Gallery 239 Styles"></a>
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

**TemplateVid** turns a single prompt into a local MP4 video inside code-executing AI agents that support Skills (**Codex**, **Claude Code**, **Antigravity**, **Cursor**). It ships **239 style guidance profiles** — **135 styles with ready-to-run standalone demos** (133 MIT styles from `explainer-video` with all 12 runtime modules + a `.glb` 3D model, plus 2 native TemplateVid Vietnamese demos `san-khau-giay` & `sach-giay-bat-3d`, kept `pending_review`) and **104 Vietnamese topic profiles** pending demos — rendered locally with Canvas/Three.js and FFmpeg at **$0 video-generation API cost**.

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

### 1. Install via your coding agent

```text
Please install https://github.com/Bihn29/TemplateVid into the current project with
python -B skills/templatevid/install.py --project .
and verify the installation is ready so I can start a new session and call $templatevid or /templatevid.
Ask me before downloading rendering dependencies.
```

### 2. Manual project-local install

1. Clone the repository or extract `templatevid-full.zip` from [GitHub Releases](https://github.com/Bihn29/TemplateVid/releases), then open the project root:
   - **Windows** (Python 3.10+): double-click **`Cai-TemplateVid.cmd`**.
   - **macOS / Linux**: run `python3 skills/templatevid/install.py`.

   The installer writes strictly to project-local `.agents/skills` and `.claude/skills` (with SHA-256 manifests, custom-file preservation, and atomic rollback) without modifying user-global AI settings.

2. Reopen the project folder in **Codex**, **Claude Code**, **Antigravity**, or **Cursor**, start a new session, and send a prompt:

```text
$templatevid Make a 30-second video explaining how an hourglass works.
```

```text
$templatevid --template san-khau-giay --review Tell the fable The Crow and the Pitcher in 20 seconds.
```

> [!TIP]
> - **Claude Code:** replace `$templatevid` with `/templatevid`.
> - **Antigravity:** ask the agent to *"Use the templatevid Skill"* along with your topic.
> - **Auto-select & review:** omit `--template` to let the agent pick a style; add `--review` to pause after script and preview frames before full rendering.

---

## Visual Template Browser

- **Online (no install):** open **[https://bihn29.github.io/TemplateVid/](https://bihn29.github.io/TemplateVid/)** to search 239 styles (accent-insensitive), filter by category or demo status, **run all 135 live standalone demos (`16:9` / `9:16`) directly inside the detail dialog**, switch prompt syntax for **Codex / Claude Code / Antigravity / Cursor**, and copy deep links.
- **Local:** run `app/Mo-TemplateVid.pyw` on Windows or `python3 app/library.py` on any platform to browse locally, save favorites, download Skill ZIP packs, or import personal reference videos (kept strictly outside Git).

---

## Requirements for MP4 Rendering

- **AI Agent:** capable of creating files and running commands. Plain text-only chat cannot render videos on its own.
- **System Tools:** **Python 3.10+**, **Node.js 18+** (with `npm`), and **`ffmpeg` + `ffprobe`** on `PATH` (HyperFrames is not required).
- **First-time setup:** `setup` installs pinned Three.js and Playwright Core from `package-lock.json` (`--ignore-scripts`) plus Chromium (only if Chrome/Edge is missing) inside `.templatevid/`.

<details>
<summary><strong>Sample render commands (Titan) &amp; voiceover guide</strong></summary>

```sh
python -B skills/templatevid/scripts/run.py setup
python -B skills/templatevid/scripts/run.py check
python -B skills/templatevid/scripts/run.py find "san khau giay"
python -B skills/templatevid/scripts/demos.py list --status standalone_verified --limit 10
python -B skills/templatevid/scripts/demos.py init vox-halftone --out outputs/my-vox
python -B skills/templatevid/scripts/run.py review skills/templatevid/scripts/examples/titan.json
python -B skills/templatevid/scripts/run.py render skills/templatevid/scripts/examples/titan.json
```

- `titan.json` renders visuals and subtitles without voiceover into `outputs/titan`. Pass `--out <new folder>` on re-runs to preserve approved outputs.
- See [RENDER.md](../skills/templatevid/scripts/RENDER.md). Use the AI’s available voice or supply your own audio file. [Edge TTS](../skills/templatevid/SKILL.md#giọng-đọc-dùng-trong-video) is optional and sends narration text to Microsoft only with permission.

</details>

---

<a id="ai-integration"></a>

## AI &amp; MCP Integration

| Platform | Integration |
| :--- | :--- |
| **Antigravity** | Run `agy plugin validate .` from a clean clone; install with `agy plugin install .`. |
| **Claude Code** | Marketplace: `/plugin marketplace add Bihn29/TemplateVid` then `/plugin install templatevid@bihn29-templatevid`; or run `claude --plugin-dir .` in a clean clone (use one method). |
| **Codex / Skills CLI** | One-line install: `npx skills add Bihn29/TemplateVid` or run `python -B skills/templatevid/install.py --project .` from a clone. |
| **Cursor** | Manifest included at `.cursor-plugin/plugin.json`, or point directly to `skills/templatevid/SKILL.md`. |
| **MCP & Studio App** | Stdio server: `python -B -X utf8 <abs-path>/skills/templatevid/scripts/mcp_server.py`. Exposes **4 read-only tools** (`search_templates`, `get_template`, `list_demos`, `open_templatevid_studio`) plus the **TemplateVid Studio** MCP App (`ui://templatevid/studio.html`) for Antigravity. |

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

No. `work/`, `outputs/`, `video-mau/`, `ui/`, `.templatevid/`, `.agents/`, and `.claude/` are gitignored, and `app/packs.py` + `skills/build_site.py` enforce strict allowlists and reject embedded local audio/video or credentials.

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
