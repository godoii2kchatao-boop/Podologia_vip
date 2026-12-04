import bpy, numpy as np, json, sys, math, os
from mathutils import Vector, Matrix
cfg = json.loads(sys.argv[sys.argv.index('--')+1])
D = os.path.dirname(os.path.abspath(__file__)) + '/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
S = 0.01  # cm -> m

def add_mesh(name, v, f, mat):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', (v*S).ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', f[:, ::-1].ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3)); 
    me.update(calc_edges=True); me.validate()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def principled(name, color, rough, spec=0.5, sss=0.0, sheen=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.25)
    b.inputs['Subsurface Scale'].default_value = 0.004
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Roughness'].default_value = 0.5
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.3
    return m

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((x+0.055)/1.055)**2.4 if x > 0.04045 else x/12.92 for x in c)

skin = principled('skin', srgb(cfg.get('skin', '#E3C7B2')), 0.5, 0.35, cfg.get('sss', 0.2), 0.25)
nailm = principled('nail', srgb(cfg.get('nailc', '#EED8CF')), 0.3, 0.55, 0.08, 0.1, 0.25)
nt = nailm.node_tree; attr = nt.nodes.new('ShaderNodeAttribute'); attr.attribute_name = 'edge'
mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
mix.inputs[6].default_value = (*srgb(cfg.get('nailc', '#E2BFB2')), 1); mix.inputs[7].default_value = (*srgb(cfg.get('nailedge', '#F2E8DE')), 1)
nt.links.new(attr.outputs['Fac'], mix.inputs[0]); nt.links.new(mix.outputs[2], nt.nodes['Principled BSDF'].inputs['Base Color'])
fm = np.load(D+'foot_mesh.npz'); foot = add_mesh('foot', fm['v'], fm['f'], skin)
nm = np.load(D+'nails_mesh.npz')
for i in range(5):
    ob = add_mesh(f'nail{i}', nm[f'v{i}'], nm[f'f{i}'], nailm)
    at = ob.data.attributes.new('edge', 'FLOAT', 'POINT'); at.data.foreach_set('value', nm[f'e{i}'])

# ground (shadow catcher)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0.13, 0, 0))
pl = bpy.context.active_object
pm = principled('floor', srgb('#F4EEE3'), 0.85, 0.2)
pl.data.materials.append(pm); pl.is_shadow_catcher = cfg.get('catcher', True)

# world: warm ivory ambient
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*srgb('#F3ECE0'), 1); bg.inputs[1].default_value = cfg.get('amb', 0.35)

def area(name, loc, target, size, energy, color=(1,1,1)):
    L = bpy.data.lights.new(name, 'AREA'); L.size = size; L.energy = energy; L.color = color
    L.shape = 'DISK'
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
    o.location = loc
    d = (Vector(target) - Vector(loc)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

tgt = Vector(cfg.get('target', (0.14, 0.0, 0.03)))
# key light: low side light raking across toes
k = cfg.get('key', {'az': 140, 'el': 32, 'dist': 0.9, 'size': 0.55, 'energy': 160})
def sph(az, el, dist):
    a = math.radians(az); e = math.radians(el)
    return tgt + Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)))*dist
area('key', sph(k['az'], k['el'], k['dist']), tgt, k['size'], k['energy'], (1.0, 0.97, 0.92))
f_ = cfg.get('fill', {'az': -40, 'el': 55, 'dist': 1.2, 'size': 1.2, 'energy': 50})
area('fill', sph(f_['az'], f_['el'], f_['dist']), tgt, f_['size'], f_['energy'], (0.95, 0.98, 1.0))

cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
c = cfg['cam']
co.location = sph(c['az'], c['el'], c['dist'])
d = tgt - co.location
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
co.rotation_euler.rotate_axis('Z', math.radians(c.get('roll', 0)))
cam.lens = c.get('lens', 70); cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL'
cam.shift_x = c.get('sx', 0); cam.shift_y = c.get('sy', 0)
if c.get('dof'):
    cam.dof.use_dof = True; cam.dof.focus_distance = c['dof'][0]; cam.dof.aperture_fstop = c['dof'][1]

r = sc.render; r.engine = 'CYCLES'
sc.cycles.device = 'CPU'; sc.cycles.samples = cfg.get('samples', 64)
sc.cycles.use_denoising = True
r.film_transparent = cfg.get('transparent', True)
r.resolution_x, r.resolution_y = cfg['res']; r.resolution_percentage = 100
if 'border' in cfg:
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = cfg['border']
sc.view_settings.view_transform = cfg.get('view', 'AgX'); sc.view_settings.look = cfg.get('look', 'AgX - Base Contrast') if cfg.get('view','AgX')=='AgX' else 'None'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'
r.filepath = cfg['out']
bpy.ops.render.render(write_still=True)
# report projection of the big toe nail centre for CSS
from bpy_extras.object_utils import world_to_camera_view
for name, P in cfg.get('probe', {}).items():
    p = world_to_camera_view(sc, co, Vector(P)*S)
    print('PROBE', name, round(p.x, 4), round(1-p.y, 4))
