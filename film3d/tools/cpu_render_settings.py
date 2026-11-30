"""Cycles settings that keep CPU-only renders practical (no GPU in the cloud container).

blender -b shot.blend -P film3d/tools/cpu_render_settings.py -o OUT_#### -F PNG -s 1 -e N -j STEP -a -- SAMPLES W H
Measured on shot 01 (4 cores, 720x1280): 16 samples with full bounces 37 s/frame; these settings at
8 samples 14 s/frame with no visible difference after OpenImageDenoise.
"""
import sys

import bpy

sc = bpy.context.scene
cy = sc.cycles
samples, w, h = (sys.argv[sys.argv.index("--") + 1:] + ["8", "720", "1280"])[:3]
sc.render.engine = "CYCLES"
cy.device = "CPU"
cy.samples = int(samples)
cy.adaptive_threshold = 0.1
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 3
cy.diffuse_bounces = 1
cy.glossy_bounces = 1
cy.transmission_bounces = 1
cy.volume_bounces = 0
cy.transparent_max_bounces = 4
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.blur_glossy = 1.0
cy.use_fast_gi = True            # AO approximation for the bounces we cut
cy.ao_bounces_render = 1
for name, value in (("use_light_tree", False), ("denoising_input_passes", "RGB_ALBEDO_NORMAL"),
                    ("denoising_prefilter", "ACCURATE")):
    try:
        setattr(cy, name, value)
    except (AttributeError, TypeError):
        pass
sc.render.use_persistent_data = True      # keep the scene in memory between frames
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(w), int(h), 100
