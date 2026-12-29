"""El Excel: criatura enorme de papel cuadriculado arrugado. Vieja, frágil, cansada.
Se usa en los seis guiones. `construir()` devuelve las piezas que se animan."""
import bpy, bmesh, math, random, os
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont
from .. import geo
from ..mat import mat, CREMA, ROSA, NEGRO, NARANJA

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
T = 3.6            # tamaño en el mundo de una repetición de la textura
COLS, FILAS = 9, 18


def textura(carpeta, semilla=3):
    """Dibuja la hoja de cálculo: cuadrícula, números y celdas con error. Devuelve (color, brillo)."""
    os.makedirs(carpeta, exist_ok=True)
    rc, rb = os.path.join(carpeta, 'excel_col.png'), os.path.join(carpeta, 'excel_brillo.png')
    S = 2048
    rnd = random.Random(semilla)
    im = Image.new('RGB', (S, S), CREMA)
    br = Image.new('RGB', (S, S), (0, 0, 0))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(br)
    cw, ch = S / COLS, S / FILAS
    f = ImageFont.truetype(os.path.join(RAIZ, 'marca/fonts/InstrumentSans-SemiBold.ttf'), 58)
    errores = {(3, 8), (6, 10), (2, 4), (7, 5), (5, 14), (1, 12), (4, 1), (8, 16)}
    for j in range(FILAS):
        for i in range(COLS):
            x0, y0 = i * cw, S - (j + 1) * ch
            caja = (x0, y0, x0 + cw, y0 + ch)
            if (i, j) in errores:
                d.rectangle(caja, fill=ROSA)
                db.rectangle(caja, fill=(255, 255, 255))
                d.text((x0 + cw / 2, y0 + ch / 2), '#¡REF!', font=f, fill='#FFFFFF', anchor='mm')
                continue
            q = rnd.random()
            if q < 0.06:
                d.rectangle(caja, fill='#FFE3BF')
            elif q < 0.10:
                d.rectangle(caja, fill='#FFF2A8')
            elif q < 0.13:
                d.rectangle(caja, fill='#DDE4FB')
            if rnd.random() < 0.62:
                t = rnd.choice(['{:,.0f}', '{:.2f}', '{:,.1f}', '${:,.0f}']).format(rnd.choice([1, 10, 100, 1000]) * rnd.uniform(1, 9.9))
                d.text((x0 + cw - 12, y0 + ch / 2), t, font=f, fill='#4A4560', anchor='rm')
    for i in range(COLS + 1):
        d.line((i * cw, 0, i * cw, S), fill='#7FA6C4', width=8)
    for j in range(FILAS + 1):
        d.line((0, j * ch, S, j * ch), fill='#7FA6C4', width=8)
    im.save(rc)
    br.save(rb)
    return rc, rb


def _cuerpo(papel, alto=4.1, semilla=11):
    rnd = random.Random(semilla)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    lisos = {}
    for v in bm.verts:
        x, y, z = v.co
        zc = max(z, -0.5)
        t = (zc + 0.5) / 1.5
        k = 1.0 - 0.40 * t ** 1.6
        X, Y, Z = x * 1.72 * k, y * 1.25 * k, t * alto
        if y < 0:
            Y += y * 0.55 * math.exp(-((t - 0.26) / 0.2) ** 2)        # panza
        X += 0.28 * t * t                                             # se recarga a un lado
        Y -= 0.50 * t ** 2.2                                          # la cabeza cuelga hacia el frente
        Z -= 0.22 * t * t * max(0.0, -y)
        X *= 1 + 0.10 * math.sin(Z * 2.1 + 1.0)                       # silueta chueca
        v.co = Vector((X, Y, Z))
        lisos[v.index] = v.co.copy()
    bm.normal_update()
    # arrugado: cada celda es un plano inclinado distinto
    for n_celdas, pend, salto in ((46, 0.50, 0.07), (130, 0.13, 0.008)):
        semillas = [rnd.choice(bm.verts[:]).co.copy() for _ in range(n_celdas)]
        kd = kdtree.KDTree(n_celdas)
        for i, s in enumerate(semillas):
            kd.insert(s, i)
        kd.balance()
        grad = [Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * pend for _ in semillas]
        off = [rnd.uniform(-salto, salto) for _ in semillas]
        for v in bm.verts:
            _, i, _ = kd.find(v.co)
            h = grad[i].dot(v.co - semillas[i]) + off[i]
            amort = min(1.0, v.co.z / 0.35)
            v.co += v.normal * h * amort
        bm.normal_update()
    for v in bm.verts:
        v.co.z = max(v.co.z, 0.0)
    # UV: proyección por caras, según hacia dónde mira el papel
    uvl = bm.loops.layers.uv.new('uv')
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda a: abs(n[a]))
        for l in f.loops:
            c = lisos[l.vert.index]
            if ax == 1:
                u, w = c.x, c.z
            elif ax == 0:
                u, w = c.y + 0.9, c.z
            else:
                u, w = c.x, c.y + 1.7
            l[uvl].uv = (u / T + 0.5, w / T)
    bm.normal_update()
    arbol = BVHTree.FromBMesh(bm)
    ob = geo._obj('excel_cuerpo', bm, papel, suave=False)
    return ob, arbol


def construir(carpeta_tex, pos=(0, 0, 0), escala=1.0, parpado=0.55, mirada=(-0.5, -0.35)):
    """parpado: 0 abierto, 1 cerrado. mirada: (x, z) de -1 a 1."""
    rc, rb = textura(carpeta_tex)
    papel = mat('excel_papel', tex=rc, tex_brillo=rb)
    papel_liso = mat('excel_papel_liso', '#EFE9DA')
    lid_m = mat('excel_parpado', '#DDD2BC')
    ojo_m = mat('excel_ojo', '#FFFDF2')
    tinta = mat('excel_tinta', NEGRO)
    boca_m = mat('excel_boca', '#2A1240')
    cinta_m = mat('excel_cinta', '#E6D29A')
    notas_m = [mat('nota_amarilla', '#FFD84A'), mat('nota_rosa', '#FF7DBE'), mat('nota_naranja', NARANJA),
               mat('nota_azul', '#9DB4F5')]
    parche_m = mat('excel_parche', '#F7E7A0')

    raiz = geo.vacio('excel', pos)
    raiz.scale = (escala,) * 3
    cuerpo, arbol = _cuerpo(papel)
    cuerpo.parent = raiz
    P = dict(raiz=raiz, cuerpo=cuerpo)

    def pegar(x, z, fuera=0.0):
        loc, n, _, _ = arbol.ray_cast(Vector((x, -10, z)), Vector((0, 1, 0)))
        if loc is None:                    # fuera de la silueta: el punto más cercano
            loc, n, _, _ = arbol.find_nearest(Vector((x, -1.5, z)))
        return loc + n * fuera, n

    def sobre(ob, x, z, fuera=0.02, giro=0.0):
        loc, n = pegar(x, z, fuera)
        ob.parent = raiz
        ob.location = loc
        q = n.to_track_quat('Z', 'Y')
        ob.rotation_euler = (q.to_matrix().to_4x4() @ __import__('mathutils').Matrix.Rotation(giro, 4, 'Z')).to_euler()
        return ob

    # ---- cara ---------------------------------------------------------------
    cx, cz = 0.20, 2.78          # centro de la cara (el cuerpo se recarga a la derecha)
    P['ojos'] = []

    def domo(c):
        return Vector((c.x, c.y, max(c.z, 0.0)))
    for s, dz, r in ((-1, 0.0, 0.40), (1, -0.10, 0.33)):          # ojos disparejos
        ex, ez = cx + s * 0.50, cz + dz
        loc, n = pegar(ex, ez)
        c = loc - n * (r * 0.45)
        e = geo.vacio('excel_ojo_%d' % s, c, raiz)
        geo.esfera('globo', r, mat=ojo_m, padre=e, sub=3)
        pup = geo.esfera('pupila', r * 0.34, esc=(1, 0.4, 1.1), mat=tinta, padre=e, sub=3,
                         pos=(mirada[0] * r * 0.42, -r * 0.92, mirada[1] * r * 0.45))
        # párpados: medio domo que gira sobre el ojo
        lid = geo.esfera('parpado', r * 1.09, mat=lid_m, padre=e, sub=3, f=domo,
                         rot=(-0.55 + 1.25 * parpado, s * -0.16, s * 0.10))
        geo.esfera('parpado_bajo', r * 1.07, mat=lid_m, padre=e, sub=3, f=domo,
                   rot=(math.pi + 0.62, 0, s * -0.08))
        for q, rr in ((0, 0.020), (1, 0.014)):                    # ojeras
            a0 = [(math.cos(a) * r * (1.25 + q * 0.26), -r * (0.62 - abs(math.cos(a)) * 0.3), -r * 0.45 + math.sin(a) * r * (0.85 + q * 0.24))
                  for a in (-2.6, -2.1, -1.57, -1.05, -0.55)]
            geo.tubo('linea_ojera', a0, [rr * 0.3, rr, rr * 1.2, rr, rr * 0.3], tinta, lados=6, padre=e)
        # ceja: tira de papel caída hacia afuera
        geo.caja('ceja', (r * 2.1, 0.09, 0.16), (s * 0.06, -r * 0.80, r * 1.38), papel_liso, rot=(0.3, s * 0.42, 0),
                 padre=e, bisel=0.015)
        P['ojos'].append(dict(eje=e, pupila=pup, parpado=lid, r=r))

    # boca: un suspiro chueco
    bx, bz = cx + 0.02, cz - 0.86
    pts = []
    for i, (dx, dz) in enumerate(((-0.52, -0.09), (-0.3, 0.03), (0.0, 0.07), (0.28, 0.02), (0.5, -0.12))):
        loc, n = pegar(bx + dx, bz + dz, 0.02)
        pts.append(loc)
    P['boca'] = geo.tubo('excel_boca', pts, [0.012, 0.032, 0.038, 0.03, 0.01], tinta, lados=8, padre=raiz)

    # ---- brazos: tiras dobladas que ya no levantan nada -----------------------
    P['brazos'] = []
    for s, hombro, codo, mano in ((-1, (-1.20, -0.45, 2.05), (-1.85, -0.95, 1.0), (-1.45, -1.55, 0.10)),
                                  (1, (1.62, -0.35, 1.85), (2.12, -0.85, 0.85), (1.80, -1.45, 0.09))):
        a = geo.acordeon('excel_brazo', [hombro, codo, mano], 0.40, papel_liso, pliegue=0.085, n=13, padre=raiz, semilla=s + 4)
        m = geo.vacio('excel_mano', mano, raiz, rot=(0, 0, s * 0.5))
        geo.caja('palma', (0.42, 0.40, 0.05), (0, -0.12, 0), papel_liso, padre=m, rot=(0.12, 0, 0), bisel=0.02)
        for i, dx in enumerate((-0.15, 0.0, 0.15)):
            geo.caja('dedo', (0.11, 0.30, 0.045), (dx, -0.44 - 0.03 * (i == 1), 0.03), papel_liso, padre=m,
                     rot=(0.35 + 0.1 * i, 0, dx * 0.9), bisel=0.02)
        geo.caja('pulgar', (0.11, 0.24, 0.045), (s * -0.26, -0.12, 0.03), papel_liso, padre=m, rot=(0.3, 0, s * -0.9), bisel=0.02)
        P['brazos'].append(dict(tira=a, mano=m))

    # ---- parches, cinta y notas ------------------------------------------------
    rnd = random.Random(5)
    # un parche grande de otra hoja, pegado con cinta en las esquinas
    px, pz = -0.62, 1.25
    sobre(geo.hoja('parche', 0.95, 0.70, parche_m, nx=5, ny=4, arruga=0.012, semilla=2), px, pz, 0.04, 0.14)
    for dx, dz, g in ((-0.44, 0.34, 0.8), (0.47, 0.36, -0.7), (-0.42, -0.33, -0.75), (0.48, -0.27, 0.8)):
        sobre(geo.hoja('cinta', 0.36, 0.12, cinta_m, nx=3, ny=1, arruga=0.004, semilla=3), px + dx, pz + dz, 0.075, g)
    # una rasgadura remendada en cruz
    rx, rz = 1.05, 1.35
    pts = [pegar(rx + dx, rz + dz, 0.02)[0] for dx, dz in ((-0.06, 0.5), (0.05, 0.28), (-0.05, 0.05), (0.06, -0.18), (-0.03, -0.42))]
    geo.tubo('rasgadura', pts, [0.006, 0.024, 0.03, 0.022, 0.005], tinta, lados=6, padre=raiz)
    for dz, g in ((0.3, 0.5), (0.0, -0.45), (-0.28, 0.3)):
        sobre(geo.hoja('cinta', 0.46, 0.12, cinta_m, nx=3, ny=1, arruga=0.004, semilla=4), rx, rz + dz, 0.06, g)
    # curita de cinta en la frente
    sobre(geo.hoja('cinta', 0.52, 0.13, cinta_m, nx=3, ny=1), cx - 0.25, cz + 0.78, 0.06, 0.6)
    sobre(geo.hoja('cinta', 0.52, 0.13, cinta_m, nx=3, ny=1), cx - 0.25, cz + 0.78, 0.08, -0.6)
    # notas adhesivas
    for i, (x, z, g, tam) in enumerate(((-1.1, 2.3, 0.2, 0.42), (0.25, 0.62, -0.15, 0.46), (1.42, 2.4, 0.3, 0.40),
                                        (0.55, 1.3, 0.1, 0.38), (-1.25, 0.6, 0.25, 0.42), (0.85, 3.55, -0.2, 0.34))):
        n = geo.hoja('nota', tam, tam, notas_m[i % 4], nx=3, ny=5, curva=-0.16, semilla=i)
        sobre(n, x, z, 0.06, g)
        for k in range(3):                  # rayones de pluma
            geo.caja('rayon', (tam * rnd.uniform(0.4, 0.7), tam * 0.035, 0.004),
                     (rnd.uniform(-0.03, 0.03), tam * (0.2 - 0.2 * k), 0.014), tinta, padre=n)
    # esquinas de hojas que se salen de la silueta
    for i, (x, z, g) in enumerate(((-1.75, 1.75, 0.5), (-1.55, 2.75, 0.9), (-0.55, 3.72, 0.3), (1.25, 3.5, -0.5),
                                   (2.05, 2.3, -0.9), (2.2, 1.2, -0.4), (-1.95, 0.75, 0.3))):
        loc, n = pegar(x, z)
        u0, v0 = rnd.uniform(0, 0.7), rnd.uniform(0, 0.7)
        h = geo.hoja('esquina', 0.75, 0.95, papel, nx=4, ny=5, curva=rnd.uniform(-0.12, 0.12), arruga=0.02, semilla=i,
                     uv=(u0, v0, u0 + 0.21, v0 + 0.27), padre=raiz)
        c = Vector((0.2, 0, 2.0))
        d = (Vector((loc.x, 0, loc.z)) - Vector((c.x, 0, c.z))).normalized()
        h.location = loc + d * 0.12 + Vector((0, 0.25, 0))
        h.rotation_euler = (math.pi / 2 + rnd.uniform(-0.3, 0.3), g, rnd.uniform(-0.3, 0.3))
    P['pegar'] = pegar
    P['materiales'] = dict(papel=papel, papel_liso=papel_liso)
    return P


def hojas_sueltas(papel, puntos, semilla=1, padre=None):
    """Hojas caídas en el piso. puntos: (x, y, giro)."""
    rnd = random.Random(semilla)
    obs = []
    for i, (x, y, g) in enumerate(puntos):
        u0, v0 = rnd.uniform(0, 0.6), rnd.uniform(0, 0.6)
        h = geo.hoja('hoja_suelta', 0.62, 0.8, papel, nx=4, ny=5, curva=rnd.uniform(-0.05, 0.08), arruga=0.012, semilla=i,
                     pos=(x, y, 0.02 + 0.012 * i), rot=(0, 0, g), uv=(u0, v0, u0 + 0.19, v0 + 0.25), padre=padre)
        obs.append(h)
    return obs
