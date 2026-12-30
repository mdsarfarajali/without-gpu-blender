"""Reusable helper to force Cycles OPTIX/CUDA GPU in headless Blender.

Headless Blender saves `scene.cycles.device = 'GPU'` in .blend files,
but does NOT persist `compute_device_type` preferences across launches.
Call `enable_blender_gpu()` at the start of every headless render script.
"""

import bpy


def enable_blender_gpu(samples: int = 16, adaptive_threshold: float = 0.04) -> str:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"

    prefs = bpy.context.preferences.addons["cycles"].preferences
    device_used = "CPU"
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == dt]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == dt
                device_used = dt
                print(f"[GPU OK] Using {dt}: {[g.name for g in gpus]}", flush=True)
                break
        except Exception as exc:
            print(f"[GPU] {dt} unavailable: {exc}", flush=True)

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = adaptive_threshold
    scene.cycles.use_denoising = False  # Avoid slow CPU OIDN bottleneck on free Colab
    scene.render.use_persistent_data = True
    return device_used


if __name__ == "__main__":
    enable_blender_gpu()
