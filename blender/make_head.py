# Cabeça 3D neutra do Cervical AI, a partir da malha base do MakeHuman (CC0, uso comercial livre).
# Fonte: https://github.com/makehumancommunity/makehuman (makehuman/data)
# Rodar: MH=/caminho/makehuman/makehuman/data blender -b -P blender/make_head.py   (ou python3 com o módulo bpy)
import os, math, bpy, bmesh
from mathutils import Matrix
MH = os.environ["MH"]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT", os.path.join(HERE, "..", "head.glb"))
CUT = 0.17          # altura do corte do pescoço, em alturas de cabeça abaixo do queixo

verts, faces, group = [], [], ""
KEEP = {"body", "helper-l-eye", "helper-r-eye"}
for l in open(f"{MH}/3dobjs/base.obj"):
    p = l.split()
    if not p: continue
    if p[0] == "v": verts.append([float(x) for x in p[1:4]])
    elif p[0] == "g": group = p[1]
    elif p[0] == "f" and group in KEEP: faces.append(([int(x.split("/")[0]) - 1 for x in p[1:]], group))
# média de adultos: 3 origens x 2 sexos
targets = [(f"{a}-{s}-young", 1 / 6) for a in ("african", "asian", "caucasian") for s in ("male", "female")]
targets += [(f"universal-{s}-young-averagemuscle-averageweight", 1 / 2) for s in ("male", "female")]
for name, w in targets:
    for l in open(f"{MH}/targets/macrodetails/{name}.target"):
        if l[0] == "#" or not l.strip(): continue
        i, *d = l.split()
        for k in range(3): verts[int(i)][k] += w * float(d[k])
top = max(verts[i][1] for f, g in faces for i in f)
eyes = [verts[i] for f, g in faces if g != "body" for i in f]
eye_y = sum(v[1] for v in eyes) / len(eyes)
H = 2 * (top - eye_y)                       # olhos ficam na metade da altura da cabeça
low = top - H * (1 + CUT)
used = [(f, g) for f, g in faces if all(verts[i][1] > low - 0.3 * H for i in f)]
idx = {}
for f, _ in used:
    for i in f: idx.setdefault(i, len(idx))
# MakeHuman: Y para cima, rosto +Z  ->  Blender: Z para cima, rosto -Y
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("Cabeca")
me.from_pydata([(verts[i][0], -verts[i][2], verts[i][1]) for i in idx], [], [[idx[i] for i in f] for f, _ in used])
ob = bpy.data.objects.new("Cabeca", me); bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
m = ob.modifiers.new("s", "SUBSURF"); m.levels = 1
bpy.ops.object.modifier_apply(modifier="s")
bm = bmesh.new(); bm.from_mesh(me)
# descarta o que não é cabeça/pescoço (braços erguidos ficam longe do eixo) e corta reto
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, low), plane_no=(0, 0, 1), clear_inner=True)
rim = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - low) < 1e-4 for v in e.verts)]
bmesh.ops.holes_fill(bm, edges=rim, sides=0)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.to_mesh(me); bm.free()
# a tampa do corte fica plana, senão sombreia a borda do pescoço em serrilhado
for p in me.polygons: p.use_smooth = any(abs(me.vertices[i].co.z - low) > 1e-3 for i in p.vertices)
# mesma escala e pivô que o app usa: cabeça com 2,25 e origem na parte alta do pescoço
k = 2.25 / H
neck = [v.co for v in me.vertices if v.co.z < low + 0.05 * H]
cy = sum(c.y for c in neck) / len(neck)
me.transform(Matrix.Scale(k, 4) @ Matrix.Translation((0, -cy, -(top - H * 1.02))))
mat = bpy.data.materials.new("Pele"); mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.58, 0.33, 0.21, 1); b.inputs["Roughness"].default_value = 0.6
me.materials.append(mat)
print("triângulos", len(me.polygons), "z", min(v.co.z for v in me.vertices), max(v.co.z for v in me.vertices))
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_apply=True, export_texcoords=False)
