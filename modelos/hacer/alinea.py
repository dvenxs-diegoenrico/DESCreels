"""Busca la vista (giro, cabeceo, perspectiva, escala, corrimiento) en que la silueta del volumen calza con el recorte."""
import bpy, sys, numpy as np, cv2, json
from scipy.optimize import minimize
n = sys.argv[1]; base = n.split('_')[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=n + '_0.glb')
o = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
M = np.array(o.matrix_world); V = V @ M[:3, :3].T + M[:3, 3]
al = cv2.imread(base + '_rgba.png', cv2.IMREAD_UNCHANGED)[..., 3]
Q = 192; mk = cv2.resize(al, (Q, Q), interpolation=cv2.INTER_AREA) > 127
Vs = V[::max(1, len(V) // 90000)]
def proy(V, p):
    a, b, f, s, tx, ty = p
    ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b)
    x = V[:, 0] * ca + V[:, 1] * sa; y = -V[:, 0] * sa + V[:, 1] * ca; z = V[:, 2]
    y2 = y * cb - z * sb * -1 * -1; z2 = z * cb + y * sb
    k = s / (1 + f * y2)                      # f=0 ortografica; y2 hacia el fondo
    return .5 + tx + x * k, .5 + ty - z2 * k, y2
def iou(p):
    u, v, _ = proy(Vs, p); i = np.clip((u * Q).astype(int), 0, Q - 1); j = np.clip((v * Q).astype(int), 0, Q - 1)
    m = np.zeros((Q, Q), np.uint8); m[j, i] = 1; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5)))
    return -(m.astype(bool) & mk).sum() / (m.astype(bool) | mk).sum()
N = np.empty(len(V) * 3, np.float32); o.data.vertices.foreach_get('normal', N); N = N.reshape(-1, 3) @ M[:3, :3].T
paso = max(1, len(V) // 260000); Va, Na = V[::paso], N[::paso]; R = 256
sr = cv2.resize(cv2.imread(base + '_rgba.png'), (R, R), interpolation=cv2.INTER_AREA)
ed = cv2.Canny(cv2.GaussianBlur(sr, (0, 0), 1.0), 90, 190); mr = cv2.erode(cv2.resize(mk.astype(np.uint8), (R, R), interpolation=0), np.ones((5, 5))); ed[mr == 0] = 0
dt = np.minimum(cv2.distanceTransform(255 - ed, cv2.DIST_L2, 5), 8)
def rasgos(p):
    u, v, d = proy(Va, p); i = np.clip((u * R).astype(int), 0, R - 1); j = np.clip((v * R).astype(int), 0, R - 1); q = np.argsort(-d)
    im = np.zeros((R, R, 3), np.float32); im[j[q], i[q]] = Na[q]; im = cv2.medianBlur(((im + 1) * 127).astype(np.uint8), 3)
    e = (cv2.Canny(im, 110, 220) > 0) & (mr > 0); return dt[e].mean() / 8 if e.sum() > 50 else 1.
costo = lambda p: 1.0 * iou(p) + 1.3 * rasgos(p) + 1.5 * max(0, abs(p[0]) - .16) + 1.5 * max(0, abs(p[1]) - .16) + 2 * max(0, -p[2])
ys, xs = np.where(mk); cand = []
for a in (-.12, 0, .12):
    for b in (-.1, 0, .1):
        for f in (0, .18):
            u, v, _ = proy(Vs, (a, b, f, 1, 0, 0)); s = np.sqrt(np.ptp(ys) * np.ptp(xs) / Q**2 / (np.ptp(u) * np.ptp(v))); u, v, _ = proy(Vs, (a, b, f, s, 0, 0))
            p0 = [a, b, f, s, (xs.min() + xs.max()) / 2 / Q - (u.min() + u.max()) / 2, (ys.min() + ys.max()) / 2 / Q - (v.min() + v.max()) / 2]; cand.append((costo(p0), p0))
cand.sort(key=lambda c: c[0]); r = None
for c, x0 in cand[:3]:
    for _ in range(2):
        x0 = np.array(x0); sim = np.vstack([x0, x0 + np.diag([.05, .05, .08, .015, .012, .012])])
        q = minimize(costo, x0, method='Nelder-Mead', options=dict(maxiter=110, initial_simplex=sim)); x0 = q.x
    if r is None or q.fun < r[0]: r = (q.fun, list(q.x))
print('rasgos', round(rasgos(r[1]), 3), end=' '); r = (iou(r[1]), r[1])
print(n, 'IoU', round(-r[0], 3), 'giro', round(np.degrees(r[1][0]), 1), 'cabeceo', round(np.degrees(r[1][1]), 1), 'persp', round(r[1][2], 2))
json.dump(r[1], open(n + '_vista.json', 'w'))
# mapa de normales encima del dibujo, para ver si los rasgos coinciden
S = 700; u, v, d = proy(V, r[1])
i = np.clip((u * S).astype(int), 0, S - 1); j = np.clip((v * S).astype(int), 0, S - 1); orden = np.argsort(-d)
im = np.full((S, S), 0, np.float32); im[j[orden], i[orden]] = (np.clip(N[orden] @ np.array([-.5, -.7, .5]), 0, 1) * 255)
im = cv2.morphologyEx(im, cv2.MORPH_CLOSE, np.ones((3, 3)))
src = cv2.resize(cv2.imread(base + '_rgba.png'), (S, S)); g = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_GRAY2BGR)
e = cv2.Canny(cv2.GaussianBlur(src, (0, 0), 1.2), 60, 140); mezcla = g.copy(); mezcla[e > 0] = (120, 0, 255)
cv2.imwrite(n + '_cal.png', np.hstack([g, cv2.addWeighted(src, .5, g, .5, 0)]))
