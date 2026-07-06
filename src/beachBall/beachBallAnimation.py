import bpy
import random
import os
from math import radians

# Import modular utility toolkit framework
tk = bpy.data.texts["bco602tk.py"].as_module()

# Reset environment state
tk.deleteAllObjectInScene()

# --- SCENE GENERATION ---
tk.generateGroundForScene()

# Attach static collision detection boundaries to the generated ground
col_mod = bpy.context.object.modifiers.new(name='Collision', type='COLLISION')

# --- SIMULATION CONFIGURATION ---
num_spheres = 30
volume_size = 10  
min_radius, max_radius = 0.2, 0.5
max_attempts = 1000

# Tracks current spatial vector allocations and geometry scales
spheres = []
attempts = 0

# Procedural instance loop for parsing valid soft-body sphere coordinates
while len(spheres) < num_spheres and attempts < max_attempts:
    tk.generateSpheresJelly(min_radius, max_radius, volume_size, spheres, attempts)
    attempts += 1

# --- SCENE ENVIRONMENT SETUP ---
bpy.data.worlds["World"].node_tree.nodes["Background"].inputs[0].default_value = (0.1, 0.1, 0.1, 1) 
bpy.data.worlds["World"].node_tree.nodes["Background"].inputs[1].default_value = 0.4 

whiteLamp = tk.create.light((0, -5, 6), lamptype='SUN', energy=6, color=(1, 1, 1))
tk.sel.rotate_x(radians(-60))

myCamera = tk.create.camera((0, -12, 3), lens=35, clip_start=0.1, clip_end=200, type='PERSP', ortho_scale=6)
tk.sel.rotate_x(radians(-85))

# --- PHYSICS INTEGRATION RESOLUTION ---
bpy.context.scene.rigidbody_world.substeps_per_frame = 60
bpy.context.scene.rigidbody_world.solver_iterations = 10

# --- RENDER ENGINE PIPELINE ---
scene = bpy.context.scene
scene.camera = myCamera
scene.frame_start = 1
scene.frame_end = 200
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.fps = 24

# NOTE: Modify output location structure pointing to your active workspace repository directory
OUTPUT_DIR = "/home/user/workspace/render/animations"
scene.render.filepath = os.path.join(OUTPUT_DIR, "softbody_simulation_output.mp4")

scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'

# Free memory caches and bake the physics constraints cache
bpy.ops.ptcache.free_bake_all()
bpy.ops.ptcache.bake_all(bake=True)

# Execute final multi-frame rasterization animation sequence
bpy.ops.render.render(animation=True)