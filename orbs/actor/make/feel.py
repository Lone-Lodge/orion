import sys;sys.path.insert(0,'/home/user/scan')
from poses import *
load();s=setup(10);s.cycles.use_denoising=True;s.cycles.max_bounces=3
for o in bpy.data.objects:
    if 'blood' in o.name:o.hide_render=True
    for m in o.modifiers:
        if m.type=='SUBSURF':m.levels=min(m.levels,1);m.render_levels=m.levels
s.camera=bpy.data.objects['CAM-Camera.2-Frontal'];s.render.resolution_x=s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for k in sys.argv[1].split(','):
    pose(FEEL[k]);s.render.filepath='/tmp/m/f_%s.png'%k;bpy.ops.render.render(write_still=True)
