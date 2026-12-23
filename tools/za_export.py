# Blender: exporta las mallas de "3: Joints" de Z-Anatomy (evaluadas, en coordenadas de mundo)
# y las cajas de los huesos de referencia para alinear con BodyParts3D.
# Uso: blender -b --disable-autoexec Startup.blend --python tools/za_export.py -- <carpeta_salida>
import bpy, sys, json, struct, os
out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
dg = bpy.context.evaluated_depsgraph_get()
def coll(n): return [c for c in bpy.data.collections if c.name == n][0]
def chain(o, root):
    # ruta de colecciones del objeto dentro de root
    def rec(c, path):
        if o.name in c.objects: return path + [c.name]
        for ch in c.children:
            r = rec(ch, path + [c.name])
            if r: return r
    return rec(root, []) or []
def geom(o):
    e = o.evaluated_get(dg)
    try: m = e.to_mesh()
    except Exception: return None
    m.calc_loop_triangles()
    if not len(m.loop_triangles): e.to_mesh_clear(); return None
    mw = e.matrix_world
    vs = [tuple(mw @ v.co) for v in m.vertices]
    ts = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return vs, ts
J = coll('3: Joints')
meta = []; blob = bytearray()
for o in sorted(J.all_objects, key=lambda o: o.name):
    if o.type != 'MESH': continue
    g = geom(o)
    if not g: continue
    vs, ts = g
    off = len(blob)
    blob += struct.pack('<%df' % (3 * len(vs)), *[c for v in vs for c in v])
    blob += struct.pack('<%dI' % (3 * len(ts)), *[c for t in ts for c in t])
    meta.append({'name': o.name, 'path': chain(o, J), 'o': off, 'nv': len(vs), 'nt': len(ts)})
open(os.path.join(out, 'joints.bin'), 'wb').write(blob)
S = coll('1: Skeletal system')
bones = {}
for o in S.all_objects:
    if o.type != 'MESH' or o.name.endswith(('.j', '.i', '.t')): continue
    g = geom(o)
    if not g or len(g[1]) < 300: continue
    vs = g[0]
    bones[o.name] = [[min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]]
json.dump({'joints': meta, 'bones': bones}, open(os.path.join(out, 'joints.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('EXPORT', len(meta), 'mallas', sum(m['nt'] for m in meta), 'tri', len(bones), 'huesos', flush=True)
