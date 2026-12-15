# Cabeça 3D estilo manequim (cinza, sem cabelo) para o MEND GUY Cervical AI.
# Modelo original, gerado por código: pode ser usado no produto comercial.
# Blender 4.2+ / 5.x. Rodar: blender -b -P blender/make_head.py
# Gera ../head.glb (site) e head_preview.png (prévia).
import math, os, bpy, bmesh
from mathutils import Vector

# ---------------- CONFIG ----------------
try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:  # colado no editor de texto do Blender
    HERE = os.path.expanduser("~")
OUT_GLB = os.path.join(HERE, "..", "head.glb")
OUT_PNG = os.path.join(HERE, "head_preview.png")
SKIN = (0.80, 0.80, 0.80, 1.0)
ROUGH = 0.5
SEG, RING = 128, 96
RENDER = True
# ----------------------------------------

bpy.ops.wm.read_factory_settings(use_empty=True)
V = Vector

def g(p, c, s, h):
    """bump gaussiano: centro c, raios s=(sx,sy,sz), altura h (negativo = cava)"""
    d = p - V(c)
    return h * math.exp(-((d.x / s[0]) ** 2 + (d.y / s[1]) ** 2 + (d.z / s[2]) ** 2))

def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def head_mesh():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=SEG, v_segments=RING, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()                  # frente = -Y, topo = +Z
        f = max(0.0, -n.y)                     # peso da face
        o = 0.0
        # face mais plana que o crânio
        o += g(n, (0, -0.92, -0.33), (0.30, 0.6, 0.24), 0.07)   # focinho (boca/maxila)
        # testa e arco das sobrancelhas
        o += g(n, (0, -0.95, 0.42), (0.5, 0.6, 0.18), 0.03)
        for s in (-1, 1):
            o += g(n, (0.30 * s, -0.93, 0.26), (0.17, 0.6, 0.05), 0.05)
            # órbita (cava) + globo/pálpebra fechada (bump menor dentro)
            o += g(n, (0.30 * s, -0.94, 0.14), (0.15, 0.6, 0.09), -0.10)
            o += g(n, (0.30 * s, -0.95, 0.135), (0.10, 0.6, 0.05), 0.07)
            o += g(n, (0.30 * s, -0.95, 0.11), (0.10, 0.6, 0.012), -0.02)   # linha dos cílios
            # maçãs do rosto
            o += g(n, (0.42 * s, -0.86, -0.02), (0.14, 0.6, 0.10), 0.05)
            o += g(n, (0.42 * s, -0.80, -0.30), (0.12, 0.6, 0.12), -0.035)   # bochecha abaixo do zigomático
            # asas do nariz
            o += g(n, (0.075 * s, -0.99, -0.16), (0.045, 0.6, 0.04), 0.06 * f)
            # cantos da boca (leve cava)
            o += g(n, (0.17 * s, -0.95, -0.40), (0.05, 0.6, 0.05), -0.02)
        # nariz: dorso fino + ponta
        o += g(n, (0, -1.0, 0.0), (0.06, 0.6, 0.17), 0.085 * f)
        o += g(n, (0, -1.0, -0.13), (0.085, 0.6, 0.08), 0.16 * f)
        o += g(n, (0, -0.99, -0.21), (0.05, 0.6, 0.03), -0.05 * f)          # base sob a ponta
        # filtro labial, lábios e queixo
        o += g(n, (0, -0.99, -0.29), (0.05, 0.6, 0.05), -0.015 * f)
        o += g(n, (0, -0.98, -0.355), (0.13, 0.6, 0.035), 0.055 * f)        # lábio superior
        o += g(n, (0, -0.98, -0.395), (0.12, 0.6, 0.010), -0.030 * f)       # rima
        o += g(n, (0, -0.97, -0.44), (0.11, 0.6, 0.04), 0.045 * f)          # lábio inferior
        o += g(n, (0, -0.96, -0.52), (0.09, 0.6, 0.035), -0.025 * f)        # sulco mentolabial
        o += g(n, (0, -0.88, -0.64), (0.19, 0.6, 0.11), 0.09)               # queixo
        # têmporas levemente cavas
        for s in (-1, 1):
            o += g(n, (0.85 * s, -0.45, 0.25), (0.2, 0.25, 0.2), -0.03)
        p = n * (1.0 + o)
        # proporções: crânio redondo atrás, mandíbula afinando, rosto oval
        low = sstep(0.05, -0.95, n.z)
        back = max(0.0, n.y)
        p.x *= 0.80 * (1.0 - 0.20 * low)
        p.y *= 0.98 * (1.0 - 0.18 * low * (1 - f)) + 0.0
        p.y += 0.10 * back * max(0.0, n.z + 0.2)       # occipital cheio
        p.y -= 0.06 * low * f                          # queixo para frente
        p.z *= 1.08
        p.z -= 0.08 * low * low                        # mandíbula mais longa
        v.co = p
    me = bpy.data.meshes.new("Cranio")
    bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    return bpy.data.objects.new("Cranio", me)

def ear(s):
    """orelha: anel achatado (hélice) + concha"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        r = math.hypot(n.y, n.z)
        dent = -0.55 * math.exp(-(r / 0.55) ** 2) if n.x * s > 0 else 0.0   # concha no lado de fora
        x = n.x * (1.0 + dent)
        v.co = V((x * 0.07, n.y * 0.15, n.z * 0.27))
    me = bpy.data.meshes.new("Orelha"); bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new("Orelha", me)
    ob.location = (0.80 * s, 0.10, -0.02)
    ob.rotation_euler = (math.radians(-8), 0, math.radians(-14 * s))
    return ob

def neck():
    """pescoço que alarga na base, como busto de manequim"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=0.66, radius2=0.48, depth=1.3)
    for v in bm.verts:
        t = (v.co.z + 0.65) / 1.3                     # 0 base, 1 topo
        k = 0.48 + 0.20 * (1 - t) ** 2.2
        r = math.hypot(v.co.x, v.co.y)
        if r > 1e-6:
            v.co.x *= k / r * 1.0; v.co.y *= k / r * 0.92
    me = bpy.data.meshes.new("Pescoco"); bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new("Pescoco", me)
    ob.location = (0, 0.14, -1.35)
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
parts = [head_mesh(), ear(-1), ear(1), neck()]
for ob in parts:
    ob.data.materials.append(mat)
    col.objects.link(ob)

bpy.context.view_layer.objects.active = parts[0]
for ob in parts:
    ob.select_set(True)
bpy.ops.object.join()
head = bpy.context.view_layer.objects.active
head.name = "Cabeca"
bpy.context.scene.cursor.location = (0, 0.1, -0.95)     # pivô na parte alta do pescoço
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
head.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=True)

if RENDER:
    scn = bpy.context.scene
    tgt = bpy.data.objects.new("Alvo", None); tgt.location = (0, 0, 0.9); col.objects.link(tgt)
    for name, loc, e in (("Key", (2.5, -3.5, 3.0), 250), ("Fill", (-3, -2.5, 1.0), 90), ("Rim", (0, 3, 3), 200)):
        L = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); L.data.energy = e; L.data.size = 2
        L.location = loc; col.objects.link(L)
        k = L.constraints.new('TRACK_TO'); k.target = tgt; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    scn.world = bpy.data.worlds.new("W")
    scn.world.color = (0.35, 0.37, 0.32)
    scn.render.engine = 'CYCLES'; scn.cycles.samples = 24; scn.cycles.device = 'CPU'
    scn.render.resolution_x = scn.render.resolution_y = 360
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); col.objects.link(cam)
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    cam.data.lens = 55; scn.camera = cam
    for i, loc in enumerate(((0, -5.2, 0.9), (2.9, -4.3, 1.0), (5.2, 0, 0.9))):
        cam.location = loc
        scn.render.filepath = OUT_PNG.replace(".png", f"_{i}.png")
        bpy.ops.render.render(write_still=True)
print("OK:", os.path.abspath(OUT_GLB))
