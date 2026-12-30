# Without GPU Blender — Cloud T4 GPU Rendering & AI Workflows via Colab MCP

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.13+](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Blender 4.2 LTS](https://img.shields.io/badge/Blender-4.2%20LTS-F5792A?logo=blender&logoColor=white)](https://www.blender.org/)
[![Google Colab T4](https://img.shields.io/badge/Colab-Tesla%20T4%20(15%20GB)-F9AB00?logo=googlecolab&logoColor=white)](https://colab.research.google.com/)
[![MCP](https://img.shields.io/badge/MCP-colab--mcp-000000)](https://github.com/googlecolab/colab-mcp.git)

**No expensive GPU. No massive SSD. Just drop your files in Google Drive, tell your AI agent the idea, and grab a cup of coffee.**

Run heavy **Blender 3D rendering**, **AI video editing**, **GPU OCR highlight detection**, **portrait cutouts**, and **audio/ML pipelines** with **zero local GPU load** by bridging your local AI agent (**Antigravity**, **Claude Code**, **Gemini CLI**, or **Windsurf**) directly to a **Google Colab Tesla T4 GPU (15 GB VRAM)** using [`googlecolab/colab-mcp`](https://github.com/googlecolab/colab-mcp.git).

---

## Table of Contents

- [Architecture](#architecture)
- [What You Can Build With This](#what-you-can-build-with-this)
- [MCP Server Link & Prerequisites](#mcp-server-link--prerequisites)
- [1. Install `colab-mcp`](#1-install-colab-mcp)
- [2. Configure Your AI Client](#2-configure-your-ai-client)
- [3. Connect to Your Google Colab T4 GPU](#3-connect-to-your-google-colab-t4-gpu)
- [4. Connect Google Drive (Persistent Storage)](#4-connect-google-drive-persistent-storage)
- [Real-World Showcase & Workflows](#real-world-showcase--workflows)
- [Instructions for AI Agents](#instructions-for-ai-agents)
- [Repository Structure](#repository-structure)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## Architecture

```mermaid
flowchart LR
    U["You (User)"] -->|"Idea / raw files"| A["AI Agent (Antigravity / Claude Code)"]
    A -->|"Local stdio JSON-RPC"| M["colab-mcp (Tiny Local WebSocket Relay)"]
    M <-->|"localhost ws:// + token"| C["Chrome Profile (Default authuser=0)"]
    C <-->|"Colab Browser Session"| V["Google Colab Cloud VM (CPU + RAM)"]
    V -->|"GPU Tasks"| G["Tesla T4 GPU (15 GB VRAM)"]
    G --> B["Tools: Blender 4.2.5 (Cycles OptiX), EasyOCR, rembg, librosa, edge-tts, FFmpeg"]
    B <-->|"Persistent Mount (/content/drive)"| D["Google Drive (Inputs, .blend, frames, MP4)"]
    D -->|"Download / Stream"| U
```

### End-to-End Flow

```text
1. Prompt      → Give your AI agent the idea (drop raw files in Drive if needed)
2. Handshake   → Agent calls open_colab_browser_connection → Chrome links via colab-mcp
3. Mount       → Colab mounts Google Drive (/content/drive)
4. Setup       → Colab installs Blender / Python / GPU libraries in the cloud
5. Build       → Agent writes scripts for scenes, voiceovers, OCR, or editing
6. Preview     → Render test frames, verify stats/exposure, fix bugs automatically
7. Full Render → T4 GPU renders frames directly to Drive (resumable, zero local load)
8. Assemble    → Add captions, audio, beats, color grade → FFmpeg exports final MP4
9. Verify      → Run ffprobe to confirm codecs, resolution, FPS, duration, and size
10. Cleanup    → Disconnect Colab runtime to save free GPU quota; files stay in Drive
```

- **No API keys, no OAuth JSON, and no cloud billing setup required.**
- **Zero heavy load on your laptop.** `colab-mcp` is just a tiny local WebSocket relay sending text commands and receiving logs.

---

## What You Can Build With This

- **3D & VFX:** Blender Cycles `OPTIX` animations, space/physics visuals, product turntables, logo intros, cel-shaded comic Shorts, smoke/fire/cloth simulations.
- **Automated Video Editing:** Raw gaming highlight auto-clippers (`EasyOCR` + audio spikes), faceless Shorts factories (`edge-tts` + captions + music), frame interpolation (`RIFE`), upscaling (`Real-ESRGAN`), background removal (`bria-rmbg-2.0` / `SAM`).
- **Audio & Speech AI:** Fast GPU transcription (`Whisper large-v3`), `.srt`/`.ass` subtitles, music/vocal/SFX stem separation (`Demucs`).
- **Image & Generative AI:** Open-source image generation (SDXL, quantized Flux, ControlNet), batch photo enhancement, LoRA fine-tuning.
- **ML & Data Science:** Quantized `7B` LLM fine-tuning (LoRA/QLoRA), YOLOv8/YOLO11 object detection, large CSV/PDF/dataset processing on Drive.
- **Batch Media Automation:** Cloud 4K transcoding, compression, and dataset extraction while your laptop stays silent.

---

## MCP Server Link & Prerequisites

- **Official MCP Repository:** https://github.com/googlecolab/colab-mcp.git
- **Compatible MCP clients:** Any local client supporting `notifications/tools/list_changed` (**Antigravity**, **Claude Code**, **Gemini CLI**, **Windsurf**).
- **Local prerequisites:**
  - **Git**
  - **Python 3.13+**
  - **`uv` / `uvx`** ([install uv](https://docs.astral.sh/uv/getting-started/installation/) or `pip install uv`)
  - **FFmpeg** (optional locally for quick media inspection)

---

## 1. Install `colab-mcp`

Install permanently via `uv` for fast, reliable startup:

```bash
uv tool install --from git+https://github.com/googlecolab/colab-mcp colab-mcp
```

Verify installation:

```bash
# Windows (PowerShell)
Get-Command colab-mcp
colab-mcp --help

# macOS / Linux
which colab-mcp
colab-mcp --help
```

---

## 2. Configure Your AI Client

### Google Antigravity

Update `~/.gemini/config/mcp_config.json` (on Windows: `C:\Users\<YourUser>\.gemini\config\mcp_config.json`). A template is provided at [`examples/mcp_config.antigravity.json`](./examples/mcp_config.antigravity.json):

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

Restart Antigravity (or **Additional Options (`...`) → MCP Servers → Refresh**).

### Claude Code

```bash
claude mcp add colab-mcp -- "C:\Users\<YourUser>\.local\bin\colab-mcp.exe"
```

### Generic `mcp.json` (`uvx`)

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

1. Ask your AI agent to **connect to Colab** — it calls `open_colab_browser_connection`.
2. A new Colab tab opens automatically with `#mcpProxyToken=...&mcpProxyPort=...` in the URL.
   > **Important:** Use **only** the tab opened by this tool (not a pre-existing tab).
3. Sign in, approve any prompt, and **keep the tab open**.
4. Switch runtime to **Runtime → Change runtime type → T4 GPU → Save / Connect**.
5. Unlocked MCP tools appear dynamically:
   `add_code_cell`, `add_text_cell`, `update_cell`, `delete_cell`, `move_cell`, `get_cells`, `run_code_cell`.
6. Run [`examples/colab_check.py`](./examples/colab_check.py) to confirm `Tesla T4, 15360 MiB` and mount Google Drive.

---

## 4. Connect Google Drive (Persistent Storage)

```python
from google.colab import drive
drive.mount('/content/drive')
```

Store raw inputs, `.blend` files, scripts, rendered frame sequences, and final MP4s in `/content/drive/MyDrive/<project>/` so renders survive session restarts and use zero local disk space.

---

## Real-World Showcase & Workflows

1. **Interstellar Gargantua Black Hole (Blender 4.2.5 LTS, Cycles `OPTIX`)**
   - 1-minute `1280×720` @ `24 fps` render with volumetric fog, planar obsidian ocean reflection, 42 orbiting PBR asteroids, composited emissive bloom + anamorphic streaks, `AgX` color grading, and procedural ambient drone score.
   - **~3.5s/frame on T4 `OPTIX`** vs **~180s/frame on CPU** (saved directly to Google Drive, 100% resumable).
2. **Cel-Shaded Comic Storytelling Shorts (Zelva-style `9:16`)**
   - Vertical `720×1280` @ `24 fps` with camera-only Cycles inverted-hull ink outlines, `edge-tts` narration with word-level timing, bold yellow black-outlined captions, and procedural sound beds (`~1.0–1.9s/frame` on T4 `OPTIX`).
3. **Auto-Trimmed Gameplay Highlight Montage**
   - Scans raw `2340×1080` Free Fire MAX recordings via GPU **EasyOCR** + red headshot damage detection, filters attacker kills vs victim deaths, trims clean clips, cuts out portrait photos with **`bria-rmbg-2.0`**, syncs kinetic typography to **`librosa`** BPM beats, and exports straight to Drive.
4. **Hybrid 3D Explainer Shorts (Blender Skill Submodule)**
   - Bundled as a git submodule in [`hybrid-3d-explainer-shorts/`](./hybrid-3d-explainer-shorts/) from [`pandeymynk/hybrid-3d-explainer-shorts`](https://github.com/pandeymynk/hybrid-3d-explainer-shorts.git). Clone with:
     ```bash
     git clone --recurse-submodules https://github.com/mdsarfarajali/without-gpu-blender.git
     ```

---

## Instructions for AI Agents

Full drop-in agent instructions live in [`AGENTS.md`](./AGENTS.md) (auto-read by Claude Code, Cursor, Codex, and Antigravity). Key rules:

1. Start with `open_colab_browser_connection` and verify GPU via `nvidia-smi`.
2. Remember: `add_code_cell` takes `code`, while `update_cell` takes `content`.
3. `run_code_cell` times out after `3m0s` even though Colab keeps executing — use `get_cells(includeOutputs=true)` instead of blindly re-running.
4. **Always re-enable `OPTIX`/`CUDA` inside every headless Blender launch** (see [`examples/blender_gpu_enable.py`](./examples/blender_gpu_enable.py)).
5. Never upload private user media to public hosts; always use Google Drive or Colab's Files panel.
6. When hitting free-tier GPU limits, instruct the user to switch **Chrome profiles** (`authuser=0`), **not** Google accounts inside the same profile (`?authuser=1`).

---

## Repository Structure

```text
without-gpu-blender/
├── README.md                          # Complete guide, architecture & workflows
├── AGENTS.md                          # Drop-in instructions for AI coding agents
├── CONTRIBUTING.md                    # Contribution guidelines
├── LICENSE                            # MIT License
├── .gitignore                         # Excludes renders/, temp/, media & caches
├── .gitmodules                        # Submodule link to hybrid-3d-explainer-shorts
├── .github/
│   └── ISSUE_TEMPLATE/
│       ├── bug_report.md
│       └── feature_request.md
├── examples/
│   ├── blender_gpu_enable.py          # Reusable headless Cycles OPTIX/CUDA helper
│   ├── colab_check.py                 # Quick T4 GPU + Drive mount check
│   └── mcp_config.antigravity.json    # Antigravity MCP config template
└── hybrid-3d-explainer-shorts/        # Git submodule (pandeymynk/hybrid-3d-explainer-shorts)
```

---

## Troubleshooting

| Issue | Cause | Fix |
| :--- | :--- | :--- |
| `ValueError: mount failed` | Drive popup timed out (2 min) | Re-run mount cell and approve **Connect to Google Drive → Allow** promptly |
| `Cannot connect to GPU backend` | Free-tier Colab T4 usage limit reached | **Switch Chrome profile** (`authuser=0`) — not Google account in same tab — or wait ~12–24 hrs |
| Colab disconnects on `?authuser=1` | Account switch reloads page & drops `#mcpProxyToken=` | Use a **separate Chrome profile** signed into the second account |
| Blender renders ~180s/frame on CPU | Headless launch didn't re-enable `OPTIX`/`CUDA` | Call `enable_blender_gpu()` from [`examples/blender_gpu_enable.py`](./examples/blender_gpu_enable.py) |
| Cycles comic outline turns mesh black | Cycles ignores `material.use_backface_culling` | Drive `MixShader(Transparent, Emission)` with `Backfacing` × `Is Camera Ray` |
| `run_code_cell` times out after `3m0s` | Long OCR/render exceeded MCP timeout | Call `get_cells(includeOutputs=true)` — Colab keeps running |
| Folder not found in `MyDrive` | Trailing space / case mismatch | Inspect `os.listdir("/content/drive/MyDrive")` with `.strip().lower()` |
| `HTTP Error 503` fetching fonts | GitHub raw rate limit | Install via `apt-get install -y fonts-montserrat` in Colab |

---

## Contributing

Contributions, helper scripts, and new cloud GPU workflow recipes are welcome! See [`CONTRIBUTING.md`](./CONTRIBUTING.md).

## License

Original docs, configs, and example scripts in this repository are licensed under the [MIT License](./LICENSE). The bundled `hybrid-3d-explainer-shorts` submodule carries its own upstream license.
