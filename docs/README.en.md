![TemplateVid](readme/hero.svg)

# TemplateVid

Turn a single prompt into an MP4 video using a code-executing AI agent that supports Skills. TemplateVid ([Bihn29/TemplateVid](https://github.com/Bihn29/TemplateVid)) includes 239 style guidance profiles for AI scene authoring: 106 topic templates and 133 additional styles (including three variants).

For the full Vietnamese documentation, see [README.md](../README.md).

## Quickstart

1. **Install project-local Skills**
   Clone the repository or extract the source archive, then open the project root:
   - **Windows** (Python 3.10+): double-click `Cai-TemplateVid.cmd`.
   - **macOS / Linux**: run `python3 skills/templatevid/install.py` from the project root.

   This installs local copies into `.agents/skills` and `.claude/skills` inside the project without modifying your user account.

2. **Prompt your AI agent**
   Reopen the project folder in Codex, Claude Code, or Antigravity, start a new session, and send a prompt (these are instructions for the AI agent, not shell commands):

   ```text
   $templatevid Make a 30-second video explaining how an hourglass works.
   ```

   ```text
   $templatevid --template san-khau-giay --review Tell the fable The Crow and the Pitcher in 20 seconds.
   ```

   - In **Claude Code**, use `/templatevid`.
   - In **Antigravity**, ask the agent to use the `templatevid` Skill along with your topic.
   - If `--template` is omitted, the agent picks a suitable style.
   - Add `--review` to pause after generating the script and preview frames before full rendering.

## Visual Template Browser

Run `app/Mo-TemplateVid.pyw` on Windows or `python3 app/library.py` on any platform to launch the local catalog on `127.0.0.1`. From the browser UI you can:

- Pick a template, enter a topic, choose your agent platform, and copy the ready-to-send prompt.
- Copy a standalone template's instructions for agents without the Skill installed, or download a bundled Skill ZIP.
- Import your own reference videos locally (kept on your machine and excluded from Git; without imported videos, cards show color palette previews).

The GitHub repository ships only source code and documentation.

## Requirements for MP4 Rendering

- **AI Agent**: An agent capable of creating files and running commands. Plain text-only chat cannot render videos on its own. No paid external AI API is required. The 239 profiles instruct the agent how to author scenes in Canvas or Three.js (a laptop 3D example is included; the agent writes custom visuals and motion for other topics).
- **System Tools**: Python 3.10+, Node.js 18+ with `npm`, and `ffmpeg` + `ffprobe` available on `PATH` (HyperFrames is not required).

On first run, `setup` prepares Three.js, Playwright Core, and Chromium (if Chrome or Edge is not already installed) inside `.templatevid/` for reuse:

```sh
python -B skills/templatevid/scripts/run.py setup
python -B skills/templatevid/scripts/run.py check
python -B skills/templatevid/scripts/run.py find "san khau giay"
python -B skills/templatevid/scripts/run.py review skills/templatevid/scripts/examples/titan.json
python -B skills/templatevid/scripts/run.py render skills/templatevid/scripts/examples/titan.json
```

The `titan.json` example renders visuals and subtitles without voiceover into `outputs/titan`. Pass `--out` with a new folder on re-runs to avoid overwriting approved outputs. For voiceovers, provide an existing WAV/MP3 recording (such as externally generated VieNeu audio) or use local voice options; see [RENDER.md](../skills/templatevid/scripts/RENDER.md) and [app/ui/Doi-giong-doc.html](../app/ui/Doi-giong-doc.html).

## Verification & Project Docs

Validate catalogs, lookup, and packaging without downloading rendering dependencies:

```sh
python -B skills/check.py
```

Re-run the installer after editing files in `skills/templatevid/` to refresh local `.agents/` and `.claude/` copies.

- Architecture & data boundaries (Vietnamese): [ARCHITECTURE.md](ARCHITECTURE.md)
- AI coding agent rules (Vietnamese): [AGENTS.md](../AGENTS.md)
- Contribution guide (Vietnamese): [CONTRIBUTING.md](CONTRIBUTING.md)
- Third-party attributions & notices: [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md)
