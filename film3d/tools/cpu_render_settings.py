"""Cycles settings that keep CPU-only renders practical (no GPU in the cloud container).

blender -b shot.blend -P film3d/tools/cpu_render_settings.py -o OUT_#### -F PNG -s 1 -e N -j STEP -a -- SAMPLES W H
"""
import sys

import bpy

sc = bpy.context.scene
samples, w, h = (sys.argv[sys.argv.index("--") + 1:] + ["16", "720", "1280"])[:3]
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(samples)
sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.render.use_persistent_data = True      # keep the scene in memory between frames
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(w), int(h), 100
