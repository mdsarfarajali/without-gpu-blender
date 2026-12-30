# Without GPU Blender — Cloud T4 GPU Video & 3D Rendering via Google Colab MCP

Run heavy **Blender 3D rendering**, **AI video segmentation**, **GPU OCR highlight detection**, and **FFmpeg beat-synced editing** with **zero local GPU load** by bridging your local AI agent (**Antigravity**, **Claude Code**, **Gemini CLI**, or **Windsurf**) directly to a **Google Colab Tesla T4 GPU** using [`googlecolab/colab-mcp`](https://github.com/googlecolab/colab-mcp.git).

---

## Table of Contents

- [How It Works](#how-it-works)
- [MCP Server Link & Prerequisites](#mcp-server-link--prerequisites)
- [1. Install `colab-mcp`](#1-install-colab-mcp)
- [2. Configure Your AI Client](#2-configure-your-ai-client)
  - [Google Antigravity](#google-antigravity)
  - [Claude Code](#claude-code)
  - [Generic `mcp.json` (`uvx`)](#generic-mcpjson-uvx)
- [3. Connect to Your Google Colab T4 GPU](#3-connect-to-your-google-colab-t4-gpu)
- [4. Connect Google Drive (For Large Raw Files)](#4-connect-google-drive-for-large-raw-files)
- [Included Workflows](#included-workflows)
  - [Workflow A: Hybrid 3D Explainer Shorts (Blender)](#workflow-a-hybrid-3d-explainer-shorts-blender)
  - [Workflow B: Auto-Trimmed Gameplay Highlight Montage](#workflow-b-auto-trimmed-gameplay-highlight-montage)
- [Instructions for AI Agents](#instructions-for-ai-agents)
- [Repository Structure](#repository-structure)
- [Troubleshooting](#troubleshooting)

---

## How It Works

```text
Your Laptop (Zero Heavy Load)               Google Colab Cloud (Tesla T4 - 15 GB VRAM)
─────────────────────────────               ──────────────────────────────────────────
AI Agent (Antigravity / Claude Code)
   │  text commands via stdio
   ▼
colab-mcp (local WebSocket relay) ◄──────► Browser Colab Tab (signed into Google)
                                              │
                                              ▼
                                           Tesla T4 GPU + Colab CPU/RAM
                                           • Blender Cycles / GPU rendering
                                           • rembg / bria-rmbg-2.0 cutouts
                                           • EasyOCR headshot/kill detection
                                           • librosa beat analysis
                                           • OpenCV + FFmpeg H.264/AAC export
                                              │
                                              ▼
                                           Google Drive (/content/drive/MyDrive/...)
```

- **No API keys, no OAuth JSON, and no Google Cloud credentials required.** Authentication happens directly through your signed-in Google Colab browser tab.
- **No heavy load on your laptop.** `colab-mcp` is only a lightweight local WebSocket relay sending Python code cells and receiving text logs. All rendering, AI inference, and encoding run on Google Colab's servers.

---

## MCP Server Link & Prerequisites

- **Official MCP Repository:** https://github.com/googlecolab/colab-mcp.git
- **Client requirement:** A local MCP client that supports `notifications/tools/list_changed` (Antigravity, Claude Code, Gemini CLI, Windsurf).
- **Required local tools:**
  - **Git**
  - **Python 3.13+** (required by `colab-mcp`)
  - **`uv` / `uvx`** ([install uv](https://docs.astral.sh/uv/getting-started/installation/) or `pip install uv`)
  - **FFmpeg** (optional locally, used for quick local media inspection)

---

## 1. Install `colab-mcp`

Install `colab-mcp` permanently via `uv` (recommended for fast, reliable startup without re-fetching from GitHub on every launch):

```bash
uv tool install --from git+https://github.com/googlecolab/colab-mcp colab-mcp
```

Verify the executable:

```bash
# Windows (PowerShell)
Get-Command colab-mcp
colab-mcp --help

# macOS / Linux
which colab-mcp
colab-mcp --help
```

On Windows, `uv` typically installs it to:

```text
C:\Users\<YourUser>\.local\bin\colab-mcp.exe
```

---

## 2. Configure Your AI Client

### Google Antigravity

Edit your global MCP configuration file at:

- **Windows:** `C:\Users\<YourUser>\.gemini\config\mcp_config.json`
- **macOS / Linux:** `~/.gemini/config/mcp_config.json`

Add:

```json
{
  "mcpServers": {
    "colab-mcp": {
      "command": "C:\\Users\\<YourUser>\\.local\\bin\\colab-mcp.exe",
      "args": []
    }
  }
}
```

Then restart Antigravity (or go to **Additional Options (`...`) → MCP Servers → Refresh / Reload**).

### Claude Code

Run:

```bash
claude mcp add colab-mcp -- "C:\Users\<YourUser>\.local\bin\colab-mcp.exe"
```

### Generic `mcp.json` (`uvx`)

Matches the official `googlecolab/colab-mcp` README:

```json
{
  "mcpServers": {
    "colab-mcp": {
      "command": "uvx",
      "args": ["git+https://github.com/googlecolab/colab-mcp"],
      "timeout": 30000
    }
  }
}
```

---

## 3. Connect to Your Google Colab T4 GPU

1. **Ask your AI agent to connect to Colab.** The agent calls the `open_colab_browser_connection` MCP tool.
2. **A new Colab tab opens automatically** with a local proxy token in the URL fragment:
   ```text
   https://colab.research.google.com/notebooks/empty.ipynb#mcpProxyToken=...&mcpProxyPort=...
   ```
   > **Important:** Do **not** try to use a different pre-opened Colab tab. Only the tab opened by `open_colab_browser_connection` links to the MCP proxy.
3. **Sign in to Google** in that tab, approve the connection prompt if shown (it waits 60 seconds), and **keep the tab open**.
4. **Select the GPU runtime** in that Colab tab:
   **Runtime → Change runtime type → T4 GPU → Save / Connect**.
5. **Unlocked MCP tools** (appear dynamically after browser connection):
   - `add_code_cell`
   - `add_text_cell`
   - `update_cell`
   - `delete_cell`
   - `move_cell`
   - `get_cells`
   - `run_code_cell`
6. **Verify the GPU** by running:
   ```python
   !nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
   ```
   Expected output: `Tesla T4, 15360 MiB`.

---

## 4. Connect Google Drive (For Large Raw Files)

For large untrimmed videos, 3D assets, or final renders, mount Google Drive inside Colab instead of uploading files to temporary `/content/` storage:

```python
from google.colab import drive
drive.mount('/content/drive')
```

- Approve the one-time **Connect to Google Drive** popup in the Colab tab.
- Store project inputs in a folder such as `MyDrive/Gameplay/` or `MyDrive/ff_edit/`.
- Outputs written to `/content/drive/MyDrive/...` persist even if the Colab runtime restarts.

---

## Included Workflows

### Workflow A: Hybrid 3D Explainer Shorts (Blender)

Located in [`hybrid-3d-explainer-shorts/`](./hybrid-3d-explainer-shorts/) and `.agents/skills/hybrid-3d-explainer-shorts/`:

- **`SKILL.md`** — Full procedure for vertical (9:16) 3D engineering & storytelling Shorts combining a photorealistic hook, synchronized Blender cutaway animation, fast narration, and an animated 3D Subscribe outro.
- **`scripts/check_env.sh`** — Environment checker.
- **`scripts/synthesize_voice.py`** — Narration synthesis & beat timing generation.
- **`scripts/render_subscribe_outro.py`** — Animated 3D Subscribe button outro renderer.
- **`scripts/mux_short.sh`** — FFmpeg video/audio muxing script.
- **`references/`** — `blender_templates.md` and `storytelling_formula.md`.
- **`examples/sample_beats.json`** — Sample beat timing manifest.

> Note: Large local output directories (`renders/` and `temp/`) are excluded via `.gitignore`.

### Workflow B: Auto-Trimmed Gameplay Highlight Montage

An end-to-end cloud GPU pipeline executed on Google Colab T4 via `colab-mcp`:

1. **Dependencies installed in Colab:**
   ```bash
   apt-get -qq update && apt-get -qq install -y fonts-montserrat fonts-liberation2
   pip install -q easyocr librosa opencv-python-headless pillow numpy scipy "rembg[gpu]" onnxruntime-gpu
   ```
2. **GPU Headshot / Knockdown Auto-Detection:**
   - Uses `ffmpeg` to extract fast low-res thumbnails (`fps=1.5,scale=960:-2`) instead of decoding 120/240 fps frames in Python.
   - Runs **EasyOCR (GPU)** on the lower-center kill/knock banner region (`y: 64%–86%`) looking for `knocked`, `eliminated`, `headshot`, `wipeout`, `double`, `triple`, `quadra`, etc.
   - Scores red headshot damage pixel bursts around the crosshair (`x: 36%–64%, y: 22%–62%`).
   - Clusters hits within `2.5s` into distinct events and filters by the player's own name so **attacker kills are kept and victim deaths are excluded**.
   - Auto-trims clean zero-text clips (`~3.6s` per event) to `trimmed_clips/` in Google Drive.
3. **High-Res Portrait Cutout:**
   - Runs `rembg` (`bria-rmbg-2.0.onnx`) on the T4 GPU with EXIF auto-orientation (`ImageOps.exif_transpose`) to place the player cutout on a studio radial-vignette backdrop with layered text **behind** the subject.
4. **Beat-Synced Recreation & Render:**
   - Extracts audio and BPM/beat timestamps from `reference.mp4` via `librosa`.
   - Applies beat-synced zoom punches, micro shake, chromatic aberration on beat peaks, textured `Montserrat` typography, white flash frames, halftone circular sniper-scope zoom, and a custom outro wave animation.
   - Pipes raw BGR24 frames directly into `ffmpeg` (`libx264`, `yuv420p`, `-crf 17`), muxes reference audio (`aac`, `192k`), and saves the final MP4 directly to Google Drive.

> **Best-practice tip:** Always provide **raw, untrimmed gameplay with no baked-in captions** and an **original camera portrait photo**. Trying to remove pre-baked white text via inpainting always introduces artifacts.

---

## Instructions for AI Agents

When an AI agent opens this workspace and is asked to run GPU rendering or video editing:

1. **Check MCP availability:** Confirm `colab-mcp` tools are loaded. Start with `open_colab_browser_connection` (takes no arguments). Wait for it to return `true`.
2. **Verify unlocked tools & GPU:** Once connected, verify notebook tools (`add_code_cell`, `update_cell`, `run_code_cell`, `get_cells`) are available, then run `!nvidia-smi --query-gpu=name,memory.total --format=csv,noheader`.
3. **Note `update_cell` parameter name:** `update_cell` uses `content` (not `code`). `add_code_cell` uses `code`.
4. **Handle long-running cells gracefully:** `run_code_cell` has a 3-minute MCP call timeout, even though the Colab cell **keeps executing in the background**. If a timeout occurs:
   - Do **not** blindly re-run the cell.
   - Call `get_cells` with `includeOutputs: true` to inspect live stdout/stderr and verify whether the cell finished or is still progressing.
5. **Respect privacy for user media:** Never upload a user's personal videos or portrait photos to public third-party file hosts. Have the user upload them directly into Google Drive or Colab's `/content/` Files sidebar.
6. **Avoid local heavy processing:** Keep heavy AI inference, video rendering, and transcoding inside Colab. Only use local commands for lightweight checks or git operations.
7. **Always check exact folder names in Drive:** Trailing spaces or capitalization differences happen often (e.g., `MyDrive/Gameplay ` vs `MyDrive/gameplay`). List `os.listdir('/content/drive/MyDrive')` first and match case-insensitively with `.strip()`.
8. **Avoid GitHub rate limits in Colab:** Prefer `apt-get install fonts-montserrat` instead of downloading individual TTFs from `raw.githubusercontent.com` (which can hit HTTP 503).
9. **Verify final outputs:** Run `ffprobe` on the output MP4 to confirm video codec (`h264`), audio codec (`aac`), resolution, frame rate, duration, and file size before finishing.
10. **Switching free-tier Google accounts:** When a user hits Colab's free T4 GPU usage limit, advise them to **switch to a separate Chrome profile** (so the new account opens as `authuser=0`), **not** to switch Google accounts inside the same browser profile (`?authuser=1`), which drops the `#mcpProxyToken=...&mcpProxyPort=...` URL hash and breaks the MCP handshake.

---

## Repository Structure

```text
without-gpu-blender/
├── README.md                          # Complete setup, MCP & agent instructions
├── .gitignore                         # Excludes renders/, temp/, caches, large media
├── .agents/
│   └── skills/
│       └── hybrid-3d-explainer-shorts/ # Antigravity workspace skill copy
└── hybrid-3d-explainer-shorts/        # Portable skill, scripts, docs & examples
    ├── SKILL.md
    ├── README.md
    ├── LICENSE
    ├── docs/
    ├── examples/
    ├── references/
    └── scripts/
```

---

## Troubleshooting

| Issue | Cause | Fix |
| :--- | :--- | :--- |
| `ValueError: mount failed` | Google Drive popup wasn't approved within the 2-minute timeout | Re-run the mount cell and click **Connect to Google Drive → Allow** in the Colab tab promptly |
| `Cannot connect to GPU backend` / free-tier GPU limit | Temporary Google Colab free T4 usage limit reached | **Switch Chrome profile** (not just the Google account inside the same tab!) so the new account opens as `authuser=0` automatically — or wait ~12–24 hours for the quota to reset |
| Colab disconnects right after switching account (`?authuser=1`) | Switching Google accounts in the same Chrome profile reloads the page and drops `#mcpProxyToken=...&mcpProxyPort=...` | Create/switch to a **separate Chrome profile** signed into the second Google account (keep it as default when running `open_colab_browser_connection`). As a quick manual fallback, insert `?authuser=1` right **before** `#mcpProxyToken=` while keeping the real token and port intact |
| `colab-mcp` tools don't appear after connecting | Dynamic tool list not refreshed | Reload MCP Servers in your client while keeping the connected Colab tab open |
| `run_code_cell` times out after `3m0s` | Long OCR/render job exceeded MCP timeout | Call `get_cells(includeOutputs=true)` — the cell usually finishes cleanly on Colab |
| Folder not found in `MyDrive` | Trailing space or different capitalization | Inspect `os.listdir("/content/drive/MyDrive")` and match with `.strip().lower()` |
| `HTTP Error 503` downloading fonts | GitHub raw rate limit | Install via `apt-get install -y fonts-montserrat` inside Colab |
| `pip` dependency conflict warnings for `numba`/`cuml` | Colab preinstalled RAPIDS packages | Safe to ignore for `easyocr`, `rembg`, `opencv`, `librosa`, and `ffmpeg` |
| Poor quality erasing baked-in captions | Text already burned into video pixels | Use raw untrimmed gameplay clips + original portrait photo instead |

---

## License

See [`hybrid-3d-explainer-shorts/LICENSE`](./hybrid-3d-explainer-shorts/LICENSE) for the license covering the bundled `hybrid-3d-explainer-shorts` skill.
