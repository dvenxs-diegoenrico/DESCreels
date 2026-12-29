"""Piezas de geometría reutilizables, hechas con bmesh."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler


def _obj(nombre, bm, mat=None, suave=True, padre=None, sub=0, pos=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(nombre)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = suave
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    if sub:
        m = ob.modifiers.new('sub', 'SUBSURF')
        m.levels = m.render_levels = sub
    if padre:
        ob.parent = padre
    ob.location = pos
    ob.rotation_euler = rot
    return ob


def vacio(nombre, pos=(0, 0, 0), padre=None, rot=(0, 0, 0)):
    ob = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(ob)
    if padre:
        ob.parent = padre
    ob.location = pos
    ob.rotation_euler = rot
    return ob


def apuntar(emp, objetivo, giro=0.0):
    """Gira un vacío para que su eje -Z apunte a un punto del mundo."""
    bpy.context.view_layer.update()
    pm = emp.parent.matrix_world if emp.parent else Matrix()
    loc = pm.inverted() @ Vector(objetivo)
    d = loc - emp.location
    q = d.to_track_quat('-Z', 'Y')
    e = (q.to_matrix() @ Matrix.Rotation(giro, 3, 'Z')).to_euler()
    emp.rotation_euler = e
    bpy.context.view_layer.update()


def esfera(nombre, r=1.0, esc=(1, 1, 1), pos=(0, 0, 0), mat=None, sub=3, padre=None,
           f=None, suave=True, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        co = Vector((v.co.x * esc[0], v.co.y * esc[1], v.co.z * esc[2]))
        v.co = f(co) if f else co
    return _obj(nombre, bm, mat, suave, padre, pos=pos, rot=rot)


def caja(nombre, tam, pos=(0, 0, 0), mat=None, rot=(0, 0, 0), bisel=0.0, padre=None,
         suave=False, f=None, cortes=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    if cortes:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cortes, use_grid_fill=True)
    for v in bm.verts:
        v.co = Vector((v.co.x * tam[0], v.co.y * tam[1], v.co.z * tam[2]))
    if bisel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bisel, segments=2, affect='EDGES')
    if f:
        for v in bm.verts:
            v.co = f(v.co.copy())
    return _obj(nombre, bm, mat, suave, padre, pos=pos, rot=rot)


def _catmull(pts, radios, n):
    pts = [Vector(p) for p in pts]
    if len(pts) < 3 or n <= 1:
        return pts, list(radios)
    P = [pts[0]] + pts + [pts[-1]]
    R = [radios[0]] + list(radios) + [radios[-1]]
    op, orr = [], []
    for i in range(1, len(P) - 2):
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            a = [-.5 * t3 + t2 - .5 * t, 1.5 * t3 - 2.5 * t2 + 1, -1.5 * t3 + 2 * t2 + .5 * t, .5 * t3 - .5 * t2]
            op.append(P[i - 1] * a[0] + P[i] * a[1] + P[i + 1] * a[2] + P[i + 2] * a[3])
            orr.append(R[i - 1] * a[0] + R[i] * a[1] + R[i + 1] * a[2] + R[i + 2] * a[3])
    op.append(pts[-1])
    orr.append(radios[-1])
    return op, orr


def tubo(nombre, pts, radios, mat=None, lados=14, plano=1.0, padre=None, pasos=5, suave=True,
         arriba=(0, 1, 0), pos=(0, 0, 0), rot=(0, 0, 0), tapa=0.5, arruga=None):
    """Tubo que sigue una línea de puntos. radios: uno por punto. plano<1 lo aplasta.
    arruga(t, ang) -> factor de radio, para pliegues de tela."""
    if not hasattr(radios, '__len__'):
        radios = [radios] * len(pts)
    P, R = _catmull(pts, radios, pasos)
    bm = bmesh.new()
    anillos = []
    prev_n = None
    for i, p in enumerate(P):
        tg = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if prev_n is None:
            up = Vector(arriba)
            if abs(up.dot(tg)) > 0.95:
                up = Vector((1, 0, 0))
            nrm = (up - tg * up.dot(tg)).normalized()
        else:
            nrm = (prev_n - tg * prev_n.dot(tg)).normalized()
        prev_n = nrm
        bi = tg.cross(nrm)
        t = i / (len(P) - 1)
        ring = []
        for k in range(lados):
            a = 2 * math.pi * k / lados
            rr = R[i] * (arruga(t, a) if arruga else 1.0)
            ring.append(bm.verts.new(p + (nrm * math.cos(a) * plano + bi * math.sin(a)) * rr))
        anillos.append((ring, p, tg, R[i]))
    for i in range(len(anillos) - 1):
        a, b = anillos[i][0], anillos[i + 1][0]
        for k in range(lados):
            bm.faces.new((a[k], a[(k + 1) % lados], b[(k + 1) % lados], b[k]))
    for ring, p, tg, r, s in ((*anillos[0], -1), (*anillos[-1], 1)):
        c = bm.verts.new(p + tg * s * r * tapa)
        for k in range(lados):
            v = (ring[k], ring[(k + 1) % lados], c)
            bm.faces.new(v if s > 0 else v[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _obj(nombre, bm, mat, suave, padre, pos=pos, rot=rot)


def hoja(nombre, w, h, mat=None, nx=6, ny=8, curva=0.0, arruga=0.0, semilla=0, padre=None,
         pos=(0, 0, 0), rot=(0, 0, 0), suave=False, uv=(0, 0, 1, 1)):
    """Hoja de papel en el plano XY local, con la cara hacia +Z."""
    rnd = random.Random(semilla)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('uv')
    g = [[None] * (nx + 1) for _ in range(ny + 1)]
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            z = curva * w * (math.sin(u * math.pi) * 0.5 + (v - .5) ** 2) + rnd.uniform(-1, 1) * arruga
            g[j][i] = bm.verts.new(((u - .5) * w, (v - .5) * h, z))
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[uvl].uv = (uv[0] + (uv[2] - uv[0]) * a / nx, uv[1] + (uv[3] - uv[1]) * b / ny)
    return _obj(nombre, bm, mat, suave, padre, pos=pos, rot=rot)


def acordeon(nombre, pts, ancho, mat=None, pliegue=0.12, n=10, padre=None, semilla=0):
    """Tira de papel doblada en zigzag que sigue una línea de puntos."""
    rnd = random.Random(semilla)
    P, _ = _catmull(pts, [1] * len(pts), max(2, n // max(1, len(pts) - 1)))
    bm = bmesh.new()
    prev = None
    for i, p in enumerate(P):
        tg = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        lado = tg.cross(Vector((0, -1, 0)))
        if lado.length < 0.2:
            lado = tg.cross(Vector((1, 0, 0)))
        lado.normalize()
        nrm = lado.cross(tg).normalized()
        off = nrm * pliegue * (1 if i % 2 else -1) * rnd.uniform(0.6, 1.2)
        w = ancho * rnd.uniform(0.9, 1.1) * 0.5
        a = bm.verts.new(p + off - lado * w)
        b = bm.verts.new(p + off + lado * w)
        if prev:
            bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    return _obj(nombre, bm, mat, False, padre)


def toro(nombre, R, r, mat=None, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, seg=20, lados=8, esc=(1, 1, 1)):
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c = Vector((math.cos(a) * R, math.sin(a) * R, 0))
        ring = []
        for k in range(lados):
            b = 2 * math.pi * k / lados
            v = c + Vector((math.cos(a) * math.cos(b) * r, math.sin(a) * math.cos(b) * r, math.sin(b) * r))
            ring.append(bm.verts.new((v.x * esc[0], v.y * esc[1], v.z * esc[2])))
        rings.append(ring)
    for i in range(seg):
        a, b = rings[i], rings[(i + 1) % seg]
        for k in range(lados):
            bm.faces.new((a[k], b[k], b[(k + 1) % lados], a[(k + 1) % lados]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _obj(nombre, bm, mat, True, padre, pos=pos, rot=rot)


# ---------------------------------------------------------------------------
# Papel arrugado en bloques
# ---------------------------------------------------------------------------
from mathutils import kdtree
from mathutils.bvhtree import BVHTree


def arrugar(bm, celdas, pend, salto, rnd, tope=0.2):
    """Cada celda se aplasta contra un plano inclinado distinto: facetas planas con dobleces duros."""
    bm.normal_update()
    vs = bm.verts[:]
    sem = [rnd.choice(vs) for _ in range(celdas)]
    kd = kdtree.KDTree(celdas)
    planos = []
    for i, sv in enumerate(sem):
        kd.insert(sv.co, i)
        n = (sv.normal + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * pend).normalized()
        planos.append((sv.co + sv.normal * rnd.uniform(-salto, salto), n))
    kd.balance()
    nuevos = []
    for v in vs:
        _, i, _ = kd.find(v.co)
        p0, n = planos[i]
        den = max(0.35, n.dot(v.normal))
        t = max(-tope, min(tope, n.dot(p0 - v.co) / den))
        nuevos.append(v.co + v.normal * t)
    for v, c in zip(vs, nuevos):
        v.co = c
    bm.normal_update()


def bloque(nombre, dims, mat=None, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, caja=0.55, celdas=12,
           pend=0.32, salto=0.03, semilla=0, sub=4, cono=0.0, T=3.2, f=None, piso=None):
    """Bloque de papel arrugado. caja<1 lo hace más cuadrado. cono lo adelgaza hacia +Z.
    Devuelve (objeto, árbol) para poder pegarle cosas encima."""
    rnd = random.Random(semilla * 7 + 1)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    lisos = {}
    for v in bm.verts:
        q = Vector([math.copysign(abs(c) ** caja, c) for c in v.co])
        k = 1 - cono * q.z
        co = Vector((q.x * dims[0] / 2 * k, q.y * dims[1] / 2 * k, q.z * dims[2] / 2))
        if f:
            co = f(co)
        v.co = co
        lisos[v.index] = co.copy()
    arrugar(bm, celdas, pend, salto * min(dims), rnd, tope=0.22 * min(dims))
    if piso is not None:
        for v in bm.verts:
            v.co.z = max(v.co.z, piso)
    bm.normal_update()
    uvl = bm.loops.layers.uv.new('uv')
    ou, ov = rnd.random(), rnd.random()
    for fc in bm.faces:
        n = fc.normal
        ax = max(range(3), key=lambda a: abs(n[a]))
        for l in fc.loops:
            c = lisos[l.vert.index]
            u, w = ((c.x, c.z), (c.y, c.z), (c.x, c.y))[1 if ax == 0 else (0 if ax == 1 else 2)]
            l[uvl].uv = (u / T + ou, w / T + ov)
    arbol = BVHTree.FromBMesh(bm)
    ob = _obj(nombre, bm, mat, False, padre, pos=pos, rot=rot)
    return ob, arbol


def miembro(nombre, p0, p1, grueso, mat=None, padre=None, **kw):
    """Bloque de papel alargado entre dos puntos (brazos, piernas)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    q = d.to_track_quat('Z', 'Y')
    g = grueso if hasattr(grueso, '__len__') else (grueso, grueso * 0.9)
    return bloque(nombre, (g[0], g[1], d.length + g[0] * 0.5), mat, pos=(p0 + p1) / 2, rot=q.to_euler(), padre=padre, **kw)


def pegar_en(hijo, ob, arbol, origen, direccion, fuera=0.02, giro=0.0):
    """Pega `hijo` (con su cara en +Z) sobre un bloque, lanzando un rayo en coordenadas del bloque."""
    loc, n, _, _ = arbol.ray_cast(Vector(origen), Vector(direccion).normalized())
    if loc is None:
        loc, n, _, _ = arbol.find_nearest(Vector(origen))
    hijo.parent = ob
    hijo.location = loc + n * fuera
    hijo.rotation_euler = (n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(giro, 4, 'Z')).to_euler()
    return loc, n
