"""Quick Google Colab environment check: Tesla T4 GPU + Drive mount."""

import os
import subprocess
from google.colab import drive

# 1. Verify GPU availability
try:
    gpu = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
        text=True,
    ).strip()
    print(f"GPU Ready: {gpu}")
except Exception:
    print("GPU: NOT ATTACHED — Switch Runtime -> Change runtime type -> T4 GPU")

# 2. Mount Google Drive for persistent storage
if not os.path.ismount("/content/drive"):
    drive.mount("/content/drive")

print("Google Drive Mounted:", os.path.ismount("/content/drive"))
print("Top-level MyDrive items:", sorted(os.listdir("/content/drive/MyDrive"))[:25])
