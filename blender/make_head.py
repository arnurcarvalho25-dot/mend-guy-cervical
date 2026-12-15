# Cabeça 3D estilo manequim (cinza, sem cabelo) para o MEND GUY Cervical AI.
# Blender 4.2+ / 5.x. Rodar: blender -b -P make_head.py  (ou: python3 make_head.py com o módulo bpy)
# Gera head.glb (para o navegador) e head_preview.png.
import math, os, bpy, bmesh
from mathutils import Vector

# ---------------- CONFIG ----------------
try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:  # colado no editor de texto do Blender
    HERE = os.path.expanduser("~")
OUT_GLB = os.path.join(HERE, "..", "head.glb")          # vai para a raiz do site
OUT_PNG = os.path.join(HERE, "head_preview.png")
SKIN = (0.72, 0.73, 0.74, 1.0)   # cinza claro, como o NeckCare
ROUGH = 0.55
SEG, RING = 96, 72               # resolução do crânio
# ----------------------------------------

bpy.ops.wm.read_factory_settings(use_empty=True)

def g(p, c, s, h):
    """gaussiana 3D: p, c em Vector; s = (sx, sy, sz); h = altura"""
    d = p - c
    return h * math.exp(-((d.x / s[0]) ** 2 + (d.y / s[1]) ** 2 + (d.z / s[2]) ** 2))

def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def head_mesh():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=SEG, v_segments=RING, radius=1.0)
    for v in bm.verts:
        u = v.co.copy()                 # ponto na esfera unitária (frente = -Y)
        n = u.normalized()
        front = max(0.0, -n.y)
        off = 0.0
        # sobrancelha (arco) e órbitas
        off += g(n, Vector((0, -0.93, 0.30)), (0.55, 0.5, 0.08), 0.05) * front
        for sx in (-1, 1):
            off -= g(n, Vector((0.34 * sx, -0.9, 0.13)), (0.15, 0.5, 0.10), 0.09)
            off += g(n, Vector((0.50 * sx, -0.78, -0.10)), (0.14, 0.5, 0.12), 0.05)   # maçã do rosto
        # nariz: dorso + ponta + asas
        off += g(n, Vector((0, -1.0, 0.05)), (0.06, 0.5, 0.20), 0.10) * front
        off += g(n, Vector((0, -1.0, -0.16)), (0.08, 0.5, 0.08), 0.20) * front
        for sx in (-1, 1):
            off += g(n, Vector((0.08 * sx, -0.98, -0.20)), (0.06, 0.5, 0.05), 0.07) * front
        # boca: lábios e linha
        off += g(n, Vector((0, -0.97, -0.38)), (0.16, 0.5, 0.05), 0.06) * front
        off -= g(n, Vector((0, -0.97, -0.43)), (0.15, 0.5, 0.015), 0.03) * front
        off += g(n, Vector((0, -0.96, -0.50)), (0.13, 0.5, 0.05), 0.045) * front
        # queixo
        off += g(n, Vector((0, -0.85, -0.70)), (0.16, 0.5, 0.10), 0.08)
        p = n * (1.0 + off)
        # proporções: mais alto, mais estreito, mandíbula afinando
        low = sstep(0.0, -1.0, n.z)
        p.x *= 0.80 * (1.0 - 0.28 * low)
        p.y *= 0.95 * (1.0 - 0.10 * low)
        p.z *= 1.05
        p.y -= 0.10 * low * front          # queixo para frente
        p.y += 0.06 * max(0.0, n.z)        # testa um pouco para trás
        v.co = p
    me = bpy.data.meshes.new("Cranio")
    bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    return bpy.data.objects.new("Cranio", me)

def ellipsoid(name, loc, scale, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.scale, ob.rotation_euler = loc, scale, rot
    return ob

def neck():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.50, radius2=0.44, depth=1.1)
    me = bpy.data.meshes.new("Pescoco"); bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new("Pescoco", me)
    ob.location = (0, 0.12, -1.25)
    return ob

def material():
    m = bpy.data.materials.new("Manequim")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = SKIN
    b.inputs["Roughness"].default_value = ROUGH
    return m

col = bpy.data.collections.new("Cabeca"); bpy.context.scene.collection.children.link(col)
mat = material()
parts = [head_mesh(),
         ellipsoid("OrelhaE", (-0.83, 0.08, -0.02), (0.07, 0.17, 0.26), (0, 0, math.radians(-12))),
         ellipsoid("OrelhaD", (0.83, 0.08, -0.02), (0.07, 0.17, 0.26), (0, 0, math.radians(12))),
         neck()]
for ob in parts:
    ob.data.materials.append(mat)
    col.objects.link(ob)

# junta tudo num objeto só, com origem na base do pescoço (pivô do movimento)
bpy.context.view_layer.objects.active = parts[0]
for ob in parts:
    ob.select_set(True)
bpy.ops.object.join()
head = bpy.context.view_layer.objects.active
head.name = "Cabeca"
bpy.context.scene.cursor.location = (0, 0.1, -0.95)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
head.location = (0, 0, 0)

bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=True)

# prévia: câmera de frente, levemente virada, luz de 3 pontos
scn = bpy.context.scene
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); col.objects.link(cam)
cam.location = (1.4, -4.6, 0.9)
tgt = bpy.data.objects.new("Alvo", None); tgt.location = (0, 0, 0.9); col.objects.link(tgt)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cam.data.lens = 60
scn.camera = cam
for name, loc, e in (("Key", (2.5, -3.5, 3.0), 250), ("Fill", (-3, -2.5, 1.0), 80), ("Rim", (0, 3, 3), 200)):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); L.data.energy = e; L.data.size = 2
    L.location = loc; col.objects.link(L)
    k = L.constraints.new('TRACK_TO'); k.target = tgt; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
scn.world = bpy.data.worlds.new("W"); scn.world.use_nodes = True
scn.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.08, 0.09, 1)
scn.render.engine = 'CYCLES'; scn.cycles.samples = 32; scn.cycles.device = 'CPU'
scn.render.resolution_x = scn.render.resolution_y = 480
scn.render.filepath = OUT_PNG
bpy.ops.render.render(write_still=True)
print("OK:", OUT_GLB, OUT_PNG)
