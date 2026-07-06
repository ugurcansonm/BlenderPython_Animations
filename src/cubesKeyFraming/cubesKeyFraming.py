import bpy
import random
import os
from math import radians

# Import modular utility toolkit framework
tk = bpy.data.texts["bco602tk.py"].as_module()

# Reset environment state
tk.deleteAllObjectInScene()

# --- SIMULATION PARAMETERS ---
grid_size = 20
cube_size = 1.0
gap = 0.1
spacing = cube_size + gap
max_height = 1.0

# Animation Timeline Parameters
start_frame = 1
end_frame = 250
keyframe_step = 30
    
bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT'
bpy.context.scene.frame_end = end_frame

# --- GRID GENERATION & KEYFRAMING ---
for x in range(grid_size):
    for y in range(grid_size):
        # Calculate matrix transformation limits for spatial centering
        loc_x = (x * spacing) - (grid_size * spacing / 2)
        loc_y = (y * spacing) - (grid_size * spacing / 2)
        loc_z = random.uniform(0, max_height)
            
        bpy.ops.mesh.primitive_cube_add(size=cube_size, location=(loc_x, loc_y, loc_z))
        
        cube = bpy.context.active_object
        cube.name = f"GridCube_{x}_{y}"
            
        # Refine topological structure with custom bevel layers
        bpy.ops.object.shade_smooth()
        bevel = cube.modifiers.new(name="Bevel", type='BEVEL')
        bevel.width = 0.08
        bevel.segments = 4
            
        mat = tk.createPastelMaterial()
        if cube.data.materials:
            cube.data.materials[0] = mat
        else:
            cube.data.materials.append(mat)
            
        # Interpolate spatial transitions sequentially across the timeline
        for frame in range(start_frame, end_frame + 1, keyframe_step):
            target_z = random.uniform(0.0, max_height)
            cube.location.z = target_z
            cube.keyframe_insert(data_path="location", index=2, frame=frame)

bpy.context.scene.frame_set(1)

# --- SCENE ENVIRONMENT SETUP ---
whiteLamp = tk.create.light((0, -5, 3), lamptype='SUN', energy=8, color=(1, 1, 1))
tk.sel.rotate_x(radians(0))

myCamera = tk.create.camera((0.0, -35, 15), lens=85, clip_start=0.1, clip_end=200, type='PERSP', ortho_scale=6)
tk.sel.rotate_x(radians(-65))

# --- RENDER ENGINE PIPELINE ---
scene = bpy.context.scene
scene.camera = myCamera

scene.frame_start = 1
scene.frame_end = 250
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.fps = 24

# NOTE: Modify output location structure pointing to your active workspace repository directory
OUTPUT_DIR = "/home/user/workspace/render/animations"
scene.render.filepath = os.path.join(OUTPUT_DIR, "procedural_grid_motion.mp4")

scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.eevee.use_raytracing = True
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'

# Pipeline Execution
bpy.ops.ptcache.free_bake_all()
bpy.ops.ptcache.bake_all(bake=True)

bpy.ops.render.render(animation=True)