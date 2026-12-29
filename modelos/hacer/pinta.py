"""Pinta el volumen con la ilustracion: camara resuelta con puntos marcados a mano + ajuste elastico (RBF).
Lo que el dibujo no ve hereda el color del punto visible mas cercano. Sale un .blend con la malla lista."""
import bpy, sys, numpy as np, cv2, json
from scipy.optimize import least_squares
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
PUNTOS = dict(
 ana_s77=[(307,243,325,227),(396,262,409,263),(322,288,330,285),(327,317,335,327),(350,325,359,337),(304,315,310,316),(328,365,338,370),(301,432,295,435),(387,463,381,485),(466,262,480,285),(400,418,400,416),
  (445,340,462,342),(432,392,430,400),(150,535,129,575),(260,365,235,352),(440,633,450,632),(170,600,156,605),(470,50,480,53),(385,148,395,150),(258,170,250,172),(375,590,370,605),(400,215,415,225),(305,203,333,188),(435,205,447,195),(480,430,475,460)],
 excel_s1234=[(325,200,370,195),(293,188,333,174),(352,185,409,173),(395,205,435,205),(290,153,332,152),(352,130,418,125),(395,135,455,150),(303,243,353,233),(385,258,430,250),(340,285,398,286),(308,30,347,43),(365,42,395,56),
  (470,150,484,150),(335,290,375,263),(235,212,280,207),(262,207,303,192),(290,212,328,197),(240,345,262,323),(295,405,332,415),(232,392,257,382),(370,408,380,402),(435,305,440,305),(440,378,447,380),(260,435,297,430),(325,620,390,620),(235,620,322,620),(200,635,310,653),(200,115,200,118),(200,500,196,500)])
n = sys.argv[1]; base = n.split('_')[0]; sale = sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=n + '_0.glb')
o = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]; bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
import bmesh
b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
vis, islas = set(), []; b.verts.ensure_lookup_table()
for v in b.verts:
    if v.index in vis: continue
    p, c = [v], []; vis.add(v.index)
    while p:
        q = p.pop(); c.append(q)
        for e in q.link_edges:
            w = e.other_vert(q)
            if w.index not in vis: vis.add(w.index); p.append(w)
    islas.append(c)
mx = max(map(len, islas)); bmesh.ops.delete(b, geom=[v for c in islas if len(c) < mx * .004 for v in c], context='VERTS'); b.to_mesh(o.data); b.free()
d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, 420000 / len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d')
g = lambda k, m: (lambda a: (getattr(o.data, k).foreach_get(m, a), a.reshape(-1, 3))[1])(np.empty(len(getattr(o.data, k)) * 3, np.float32))
V, N = g('vertices', 'co'), g('vertices', 'normal')
def proy(V, p):
    a, c, f, s, tx, ty = p[:6]; r = p[6] if len(p) > 6 else 0.; ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(c), np.sin(c)
    x = V[:, 0] * ca + V[:, 1] * sa; y = -V[:, 0] * sa + V[:, 1] * ca; z = V[:, 2]; y2 = y * cb - z * sb; z2 = z * cb + y * sb; k = s / (1 + f * y2)
    x, z2 = x * np.cos(r) - z2 * np.sin(r), x * np.sin(r) + z2 * np.cos(r)
    return .5 + tx + x * k, .5 + ty - z2 * k, y2
pv = json.load(open(n + '_vista.json')); L = np.array(PUNTOS[n], float) / 700; u, v, dep = proy(V, pv); K = []
for gx, gy, *_ in L:                                 # punto 3D visible bajo cada marca
    q = np.where((abs(u - gx) < .006) & (abs(v - gy) < .006))[0]; q = q if len(q) else np.argsort((u - gx)**2 + (v - gy)**2)[:12]; K.append(q[np.argmin(dep[q])])
P3 = V[K]; X0 = np.array([*pv, 0.])
def res(p): a, b_, _ = proy(P3, p); return np.r_[a - L[:, 2], b_ - L[:, 3], .02 * (p[2] - .15), .02 * p[6]]
sol = least_squares(res, X0, loss='soft_l1', f_scale=.015, bounds=([-1.2, -.6, 0, .1, -1, -1, -.3], [1.2, .6, .6, 2, 1, 1, .3])); p = sol.x
a, b_, _ = proy(P3, p); err = np.hypot(a - L[:, 2], b_ - L[:, 3]); print(n, 'giro %.1f cabeceo %.1f persp %.2f' % (np.degrees(p[0]), np.degrees(p[1]), p[2]), 'error px medio %.1f max %.1f' % (err.mean() * 700, err.max() * 700), len(V))
u, v, dep = proy(V, p); rb = RBFInterpolator(np.c_[a, b_], np.c_[L[:, 2] - a, L[:, 3] - b_], kernel='thin_plate_spline', smoothing=2e-4)
def elast(u, v): w = rb(np.c_[np.clip(u, a.min() - .03, a.max() + .03), np.clip(v, b_.min() - .03, b_.max() + .03)]); return u + w[:, 0], v + w[:, 1]
iu, iv = elast(u, v)
# visibilidad: un rayo de cada punto hacia la camara del dibujo
from mathutils.bvhtree import BVHTree; from mathutils import Vector
def vistaV(V):
    ca, sa, cb, sb, r = np.cos(p[0]), np.sin(p[0]), np.cos(p[1]), np.sin(p[1]), p[6]
    x = V[:, 0] * ca + V[:, 1] * sa; y = -V[:, 0] * sa + V[:, 1] * ca; z = V[:, 2]; y2 = y * cb - z * sb; z2 = z * cb + y * sb
    return np.c_[x * np.cos(r) - z2 * np.sin(r), y2, x * np.sin(r) + z2 * np.cos(r)].astype(np.float32)
V, N = vistaV(V), vistaV(N); T = np.empty(len(o.data.polygons) * 3, np.int32); o.data.polygons.foreach_get('vertices', T)
arb = BVHTree.FromPolygons(V.tolist(), T.reshape(-1, 3).tolist()); ojo = np.array([0, -1 / max(p[2], .02), 0]); D = ojo - V; D /= np.linalg.norm(D, axis=1)[:, None]
fr = (N * D).sum(1); libre = np.zeros(len(V), bool)
for q in np.where(fr > .1)[0]: libre[q] = arb.ray_cast(Vector(V[q] + D[q] * .006 + N[q] * .002), Vector(D[q]))[0] is None
im = cv2.imread(base + '_rgba.png', cv2.IMREAD_UNCHANGED).astype(np.float32); S = im.shape[0]; al = cv2.erode((im[..., 3] > 200).astype(np.uint8), np.ones((11, 11)))
en = lambda A: A[np.clip((iv * S).astype(int), 0, S - 1), np.clip((iu * S).astype(int), 0, S - 1)]
ok = libre & (en(al) > 0)
from scipy.ndimage import map_coordinates as mc
C = np.stack([mc(im[..., k], [iv * S - .5, iu * S - .5], order=1, mode='nearest') for k in (2, 1, 0)], 1).astype(np.float32) / 255
_, q = cKDTree(np.c_[V, N * .12][ok]).query(np.c_[V, N * .12][~ok], k=6, workers=-1); C[~ok] = np.median(C[ok][q], axis=1)
print('pintado directo', round(ok.mean() * 100), '%')
ca = o.data.color_attributes.new('pintura', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
me = o.data; F = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', F); uv = me.uv_layers.new(name='dibujo'); uv.data.foreach_set('uv', np.c_[iu[F], 1 - iv[F]].astype(np.float32).ravel())
at = me.attributes.new('directo', 'FLOAT', 'POINT'); at.data.foreach_set('value', ok.astype(np.float32)); o.name = me.name = base; V[:, 2] -= V[:, 2].min(); h = V[:, 2].max(); V /= h; V[:, 0] -= (V[:, 0].min() + V[:, 0].max()) / 2      # alto 1, base en 0, de frente a -Y
me.vertices.foreach_set('co', V.ravel()); me.update(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.clear()
bpy.ops.wm.save_as_mainfile(filepath=sale, compress=True)
rr = cv2.imread(base + '_rgba.png', cv2.IMREAD_UNCHANGED); m = (cv2.erode(rr[..., 3], np.ones((5, 5))) < 200).astype(np.uint8)
cv2.imwrite(sale.replace('.blend', '.png'), cv2.inpaint(rr[..., :3], m, 5, cv2.INPAINT_TELEA) if False else rr[..., :3]); print('caja', np.round(V.min(0), 2), np.round(V.max(0), 2))
