# Render fotográfico do pé: pele com subsuperfície e poros, unha translúcida, fundo verde profundo.
import bpy, numpy as np, json, sys, math, os
from mathutils import Vector
cfg = json.loads(sys.argv[sys.argv.index('--') + 1])
D = os.path.dirname(os.path.abspath(__file__)) + '/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
S = 0.01

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def add_mesh(name, v, f, mat, attrs=None):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', (v * S).ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', f[:, ::-1].ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3))
    me.update(calc_edges=True); me.validate(); me.shade_smooth()
    for k, a in (attrs or {}).items():
        at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', a)
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n

# ---------- pele ----------
skin = bpy.data.materials.new('skin'); skin.use_nodes = True
nt = skin.node_tree; L = nt.links
b = nt.nodes['Principled BSDF']
tc = N(nt, 'ShaderNodeTexCoord')
red = N(nt, 'ShaderNodeAttribute', attribute_name='red')
cre = N(nt, 'ShaderNodeAttribute', attribute_name='crease')
noiseC = N(nt, 'ShaderNodeTexNoise'); noiseC.inputs['Scale'].default_value = 55; noiseC.inputs['Detail'].default_value = 4
L.new(tc.outputs['Object'], noiseC.inputs['Vector'])
mixR = N(nt, 'ShaderNodeMix', data_type='RGBA')
mixR.inputs[6].default_value = (*srgb(cfg.get('skin', '#D9A890')), 1)
mixR.inputs[7].default_value = (*srgb(cfg.get('skinred', '#CF8C7A')), 1)
mathR = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
L.new(red.outputs['Fac'], mathR.inputs[0]); mathR.inputs[1].default_value = 0.75
L.new(noiseC.outputs['Fac'], mathR.inputs[2])
mathR2 = N(nt, 'ShaderNodeMath', operation='SUBTRACT'); L.new(mathR.outputs[0], mathR2.inputs[0]); mathR2.inputs[1].default_value = 0.42
clampR = N(nt, 'ShaderNodeClamp'); L.new(mathR2.outputs[0], clampR.inputs[0])
L.new(clampR.outputs[0], mixR.inputs[0])
L.new(mixR.outputs[2], b.inputs['Base Color'])
b.inputs['Subsurface Weight'].default_value = 1.0
b.inputs['Subsurface Radius'].default_value = (3.67, 1.37, 0.68)
b.inputs['Subsurface Scale'].default_value = cfg.get('sss_scale', 0.0011)
b.inputs['Specular IOR Level'].default_value = 0.5
b.inputs['IOR'].default_value = 1.4
# rugosidade variável
noiseRo = N(nt, 'ShaderNodeTexNoise'); noiseRo.inputs['Scale'].default_value = 140
L.new(tc.outputs['Object'], noiseRo.inputs['Vector'])
mapRo = N(nt, 'ShaderNodeMapRange'); mapRo.inputs['To Min'].default_value = 0.36; mapRo.inputs['To Max'].default_value = 0.55
L.new(noiseRo.outputs['Fac'], mapRo.inputs['Value']); L.new(mapRo.outputs['Result'], b.inputs['Roughness'])
# relevo: poros + microtextura + vincos
pores = N(nt, 'ShaderNodeTexVoronoi'); pores.inputs['Scale'].default_value = cfg.get('pore_scale', 2600)
pores.feature = 'F1'
L.new(tc.outputs['Object'], pores.inputs['Vector'])
micro = N(nt, 'ShaderNodeTexNoise'); micro.inputs['Scale'].default_value = 900; micro.inputs['Detail'].default_value = 8; micro.inputs['Roughness'].default_value = 0.7
L.new(tc.outputs['Object'], micro.inputs['Vector'])
h1 = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(pores.outputs['Distance'], h1.inputs[0]); h1.inputs[1].default_value = 0.6
h2 = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(micro.outputs['Fac'], h2.inputs[0]); h2.inputs[1].default_value = 0.5; L.new(h1.outputs[0], h2.inputs[2])
h3 = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(cre.outputs['Fac'], h3.inputs[0]); h3.inputs[1].default_value = cfg.get('crease', -1.4); L.new(h2.outputs[0], h3.inputs[2])
bump = N(nt, 'ShaderNodeBump'); bump.inputs['Strength'].default_value = cfg.get('bump', 0.32); bump.inputs['Distance'].default_value = 0.00025
L.new(h3.outputs[0], bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
b.inputs['Coat Weight'].default_value = 0.06; b.inputs['Coat Roughness'].default_value = 0.35
b.inputs['Sheen Weight'].default_value = 0.08

# ---------- unha ----------
nail = bpy.data.materials.new('nail'); nail.use_nodes = True
nt2 = nail.node_tree; L2 = nt2.links; b2 = nt2.nodes['Principled BSDF']
ae = N(nt2, 'ShaderNodeAttribute', attribute_name='edge')
al = N(nt2, 'ShaderNodeAttribute', attribute_name='lun')
m1 = N(nt2, 'ShaderNodeMix', data_type='RGBA')
m1.inputs[6].default_value = (*srgb(cfg.get('nailbed', '#D9A398')), 1)
m1.inputs[7].default_value = (*srgb(cfg.get('lunula', '#E8C8BC')), 1)
L2.new(al.outputs['Fac'], m1.inputs[0])
m2 = N(nt2, 'ShaderNodeMix', data_type='RGBA'); L2.new(ae.outputs['Fac'], m2.inputs[0])
L2.new(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*srgb(cfg.get('nailedge', '#EADBC8')), 1)
L2.new(m2.outputs[2], b2.inputs['Base Color'])
b2.inputs['Roughness'].default_value = cfg.get('nailrough', 0.28)
b2.inputs['Subsurface Weight'].default_value = cfg.get('nailsss', 0.85)
b2.inputs['Subsurface Radius'].default_value = (2.2, 1.1, 0.7)
b2.inputs['Subsurface Scale'].default_value = 0.0007
b2.inputs['Coat Weight'].default_value = cfg.get('nailcoat', 0.3); b2.inputs['Coat Roughness'].default_value = 0.2
tc2 = N(nt2, 'ShaderNodeTexCoord')
ridge = N(nt2, 'ShaderNodeTexNoise'); ridge.inputs['Scale'].default_value = 400; ridge.inputs['Detail'].default_value = 3
L2.new(tc2.outputs['Object'], ridge.inputs['Vector'])
bump2 = N(nt2, 'ShaderNodeBump'); bump2.inputs['Strength'].default_value = 0.08; bump2.inputs['Distance'].default_value = 0.0002
L2.new(ridge.outputs['Fac'], bump2.inputs['Height']); L2.new(bump2.outputs['Normal'], b2.inputs['Normal'])

fm = np.load(D + 'foot_mesh2.npz'); fa = np.load(D + 'foot_attr2.npz')
add_mesh('foot', fm['v'], fm['f'], skin, {'red': fa['red'], 'crease': fa['crease']})
nm = np.load(D + 'nails_mesh2.npz')
for i in range(5):
    add_mesh(f'nail{i}', nm[f'v{i}'], nm[f'f{i}'], nail, {'edge': nm[f'e{i}'], 'lun': nm[f'l{i}']})

# ---------- chão verde profundo ----------
bpy.ops.mesh.primitive_plane_add(size=6, location=(0.13, 0, 0))
pl = bpy.context.active_object
fl = bpy.data.materials.new('floor'); fl.use_nodes = True
bf = fl.node_tree.nodes['Principled BSDF']
bf.inputs['Base Color'].default_value = (*srgb(cfg.get('floor', '#1E4A3E')), 1)
bf.inputs['Roughness'].default_value = 0.8; bf.inputs['Specular IOR Level'].default_value = 0.25
pl.data.materials.append(fl)
if cfg.get('catcher'):
    pl.is_shadow_catcher = True

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*srgb(cfg.get('world', '#2A5446')), 1)
bg.inputs[1].default_value = cfg.get('amb', 0.25)

tgt = Vector(cfg.get('target', (0.15, 0.0, 0.03)))
ctgt = Vector(cfg['cam'].get('target', tgt))
def sph(az, el, dist, t=tgt):
    a = math.radians(az); e = math.radians(el)
    return t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist
def area(name, d, color):
    Lg = bpy.data.lights.new(name, 'AREA'); Lg.size = d['size']; Lg.energy = d['energy']; Lg.color = color; Lg.shape = 'DISK'
    o = bpy.data.objects.new(name, Lg); sc.collection.objects.link(o)
    o.location = sph(d['az'], d['el'], d['dist'])
    o.rotation_euler = (tgt - o.location).to_track_quat('-Z', 'Y').to_euler()
area('key', cfg['key'], (1.0, 0.95, 0.88))
if 'rim' in cfg: area('rim', cfg['rim'], (0.9, 0.97, 1.0))
if 'fill' in cfg: area('fill', cfg['fill'], (1.0, 1.0, 1.0))

cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
c = cfg['cam']
co.location = sph(c['az'], c['el'], c['dist'], ctgt)
co.rotation_euler = (ctgt - co.location).to_track_quat('-Z', 'Y').to_euler()
co.rotation_euler.rotate_axis('Z', math.radians(c.get('roll', 0)))
cam.lens = c.get('lens', 70); cam.sensor_width = 36; cam.sensor_fit = c.get('fit', 'AUTO')
cam.shift_x = c.get('sx', 0); cam.shift_y = c.get('sy', 0)
if c.get('focus'):
    cam.dof.use_dof = True
    cam.dof.focus_distance = (Vector(c['focus']) * S - co.location).length
    cam.dof.aperture_fstop = c.get('fstop', 4)

r = sc.render; r.engine = 'CYCLES'
sc.cycles.device = 'CPU'; sc.cycles.samples = cfg.get('samples', 48); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
r.film_transparent = bool(cfg.get('catcher'))
r.resolution_x, r.resolution_y = cfg['res']; r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = cfg.get('look', 'AgX - Medium High Contrast')
sc.view_settings.exposure = cfg.get('exposure', 0.0)
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if cfg.get('catcher') else 'RGB'; r.image_settings.color_depth = '16'
r.filepath = cfg['out']
bpy.ops.render.render(write_still=True)
from bpy_extras.object_utils import world_to_camera_view
for name, P in cfg.get('probe', {}).items():
    p = world_to_camera_view(sc, co, Vector(P) * S)
    print('PROBE', name, round(p.x, 4), round(1 - p.y, 4))
