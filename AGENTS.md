# AGENTS.md — Instructions for AI Coding Agents

This repository bridges a local AI agent (**Antigravity**, **Claude Code**, **Gemini CLI**, **Windsurf**, etc.) to a **Google Colab Tesla T4 GPU (15 GB VRAM)** via [`googlecolab/colab-mcp`](https://github.com/googlecolab/colab-mcp.git), using **Google Drive** for persistent storage.

## Core Rules

1. **Zero local heavy load:** Run all heavy compute (Blender rendering, AI segmentation, OCR, Whisper, Demucs, FFmpeg transcoding) inside **Google Colab**, never on the user's laptop.
2. **Always use Google Drive for storage:** Save raw inputs, `.blend` files, intermediate rendered frames (for resumable jobs), audio tracks, and final MP4s under `/content/drive/MyDrive/<project_name>/`.
3. **Never upload private media to public hosts:** Ask the user to drop personal videos or photos directly into Google Drive or Colab's `/content/` Files sidebar.

## `colab-mcp` Workflow

1. Call `open_colab_browser_connection` (no arguments) and wait for `true`.
2. Verify unlocked notebook tools (`add_code_cell`, `update_cell`, `run_code_cell`, `get_cells`) and run `!nvidia-smi --query-gpu=name,memory.total --format=csv,noheader`.
3. Remember schema parameter names:
   - `add_code_cell` uses `code`
   - `update_cell` uses `content` (not `code`)
4. **3-minute MCP timeout handling:** `run_code_cell` times out after `3m0s`, even though the Colab cell continues running. Do **not** blindly re-run timed-out cells—call `get_cells(includeOutputs=true)` to inspect live output.
5. **Long renders:** Launch detached via `subprocess.Popen` logging to Google Drive (`render.log`), save frames individually (`frame_0001.png`, ...), and skip already-rendered frames on restart so jobs are 100% resumable.

## Real-World Gotchas (Learned in Production)

- **Headless Blender resets to CPU:** `.blend` files save `scene.cycles.device = 'GPU'`, *not* `preferences.addons['cycles'].preferences.compute_device_type`. Every fresh headless render script **must** explicitly re-enable `OPTIX` / `CUDA` (see [`examples/blender_gpu_enable.py`](./examples/blender_gpu_enable.py)). Without this, renders drop from ~3.5s/frame to ~180s/frame.
- **Avoid CPU `OPENIMAGEDENOISE` on free Colab:** Colab's 2-vCPU CPU makes OIDN add ~20s/frame. Check whether `OPTIX` denoiser exists; otherwise render slightly cleaner pure-GPU samples with `use_denoising = False` + `use_persistent_data = True`.
- **Cycles ignores `material.use_backface_culling`:** For inverted-hull comic ink outlines in Cycles, use `ShaderNodeNewGeometry` (`Backfacing`) combined with `ShaderNodeLightPath` (`Is Camera Ray`) driving a `MixShader(Transparent, EmissionBlack)` so outlines never turn meshes or shadows black.
- **Free-tier GPU limit account switch:** Tell users to switch to a **separate Chrome profile** (`authuser=0`), **not** another Google account inside the same profile (`?authuser=1`), which drops the `#mcpProxyToken=...&mcpProxyPort=...` URL hash.
- **Drive folder names:** Check exact names with `os.listdir('/content/drive/MyDrive')` and match with `.strip().lower()` (trailing spaces happen often).
- **Font downloads in Colab:** Use `apt-get install -y fonts-montserrat` instead of fetching raw TTFs from GitHub (avoids HTTP 503 rate limits).
- **Always verify preview frames & final MP4:** Check preview brightness/exposure stats before committing to full renders, and verify final outputs with `ffprobe`.
