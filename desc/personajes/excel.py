"""El Excel: gigante de papel cuadriculado arrugado. Viejo, frágil, cansado, cae bien.
Se usa en los seis guiones. `construir()` devuelve las piezas que se animan."""
import math, random, os
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter
from .. import geo
from ..mat import mat, tinta as tinta_3d, ROSA, NEGRO

T = 3.2            # tamaño en el mundo de una repetición de la textura
N = 26             # cuadros por repetición


def textura(carpeta, semilla=3):
    """Papel cuadriculado con manchas y celdas rosas. Devuelve (color, brillo)."""
    os.makedirs(carpeta, exist_ok=True)
    rc, rb = os.path.join(carpeta, 'excel_col.png'), os.path.join(carpeta, 'excel_brillo.png')
    if os.path.exists(rc) and os.path.exists(rb):
        return rc, rb
    S = 2080
    rnd = random.Random(semilla)
    rng = np.random.default_rng(semilla)
    base = np.array((243, 239, 231), np.float32)
    m = Image.fromarray((rng.random((40, 40)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)
    m = (np.asarray(m, np.float32) / 255 - 0.5)
    arr = np.clip(base[None, None] * (1 + 0.10 * m[..., None]), 0, 255).astype(np.uint8)
    im = Image.fromarray(arr)
    br = Image.new('RGB', (S, S), (0, 0, 0))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(br)
    c = S / N
    for _ in range(26):
        i, j = rnd.randrange(N), rnd.randrange(N)
        caja = (i * c, j * c, (i + 1) * c, (j + 1) * c)
        d.rectangle(caja, fill=ROSA if rnd.random() < 0.8 else '#FF5FB0')
        db.rectangle(caja, fill=(255, 255, 255))
    for i in range(N + 1):
        w = 7 if i % 5 == 0 else 5
        d.line((i * c, 0, i * c, S), fill='#5D7FCB', width=w)
        d.line((0, i * c, S, i * c), fill='#5D7FCB', width=w)
    im.save(rc)
    br.save(rb)
    return rc, rb


def construir(carpeta_tex, pos=(0, 0, 0), giro=0.0, escala=1.0, parpado=0.5, mirada=(0.75, -0.1)):
    """Sentado en el piso, con la mano en la mejilla. parpado: 0 abierto, 1 cerrado."""
    rc, rb = textura(carpeta_tex)
    papel = mat('excel_papel', tex=rc, tex_brillo=rb)
    ojo_m = mat('excel_ojo', '#FFFCF2', plano=0.7)
    iris_m = mat('excel_iris', '#4A2A1C')
    tinta = mat('excel_tinta', NEGRO)
    lid_m = mat('excel_parpado', '#E9E2D4')
    luz_m = mat('excel_brillo_ojo', '#FFFFFF', plano=1.0)
    nota_m = [mat('nota_amarilla', '#F4CB48'), mat('nota_mostaza', '#E0B23C')]
    cinta_m = mat('excel_cinta', '#D9B45A')
    raiz = geo.vacio('excel', pos, rot=(0, 0, giro))
    raiz.scale = (escala,) * 3
    P = dict(raiz=raiz, papel=papel)
    B = lambda *a, **k: geo.bloque(*a, mat=papel, padre=raiz, T=T, **{'caja': 0.47, 'salto': 0.05, **k})
    Mi = lambda n, a, b, g, **k: geo.miembro(n, a, b, g, papel, padre=raiz, T=T, **{'pend': 0.5, 'caja': 0.5, 'salto': 0.05, **k})

    # ---- cuerpo ---------------------------------------------------------------
    torso = B('excel_torso', (2.5, 1.9, 2.6), pos=(0.0, 0.25, 1.25), rot=(-0.10, 0.06, 0), cono=0.22, celdas=26, pend=0.5, semilla=1, piso=-1.25)
    hombros = B('excel_hombros', (2.7, 1.5, 1.0), pos=(0.02, 0.15, 2.25), rot=(-0.15, 0.10, 0), celdas=12, pend=0.5, semilla=2, caja=0.5)
    # piernas: una rodilla arriba, la otra tirada
    Mi('excel_muslo_a', (-0.55, 0.0, 0.55), (-1.15, -1.05, 1.0), (1.0, 0.9), celdas=8, semilla=3)
    Mi('excel_espinilla_a', (-1.15, -1.10, 1.0), (-0.95, -1.75, 0.3), (0.85, 0.8), celdas=7, semilla=4)
    Mi('excel_muslo_b', (0.5, 0.0, 0.5), (0.95, -1.25, 0.48), (1.0, 0.85), celdas=8, semilla=5)
    Mi('excel_espinilla_b', (0.95, -1.25, 0.5), (0.45, -1.95, 0.3), (0.8, 0.75), celdas=7, semilla=6)
    P['pies'] = []
    for s, (x, y, g) in ((-1, (-0.9, -2.05, 0.25)), (1, (0.3, -2.2, -0.3))):
        pie = geo.vacio('excel_pie', (x, y, 0), raiz, rot=(0, 0, g))
        geo.bloque('planta', (0.85, 1.0, 0.62), papel, pos=(0, 0.1, 0.30), padre=pie, celdas=7, pend=0.3, semilla=7 + s, T=T, piso=-0.30)
        for i, dx in enumerate((-0.29, 0.0, 0.29)):
            geo.bloque('dedo_pie', (0.34, 0.5, 0.42 - 0.04 * abs(i - 1)), papel, pos=(dx, -0.52, 0.2), padre=pie, celdas=4, pend=0.28,
                       semilla=10 + i + s, T=T, piso=-0.2, caja=0.6)
        P['pies'].append(pie)

    # ---- brazo que sostiene la cabeza -----------------------------------------
    codo, mano_p = (-1.45, -1.0, 1.40), (-1.08, -0.98, 2.22)
    Mi('excel_brazo_a', (-1.15, 0.05, 2.35), codo, (0.80, 0.72), celdas=7, semilla=20)
    Mi('excel_antebrazo_a', codo, mano_p, (0.70, 0.62), celdas=7, semilla=21)
    mano = geo.vacio('excel_mano_a', (-0.98, -1.0, 2.48), raiz, rot=(0.05, 0.28, 0.45))
    geo.bloque('palma', (0.62, 0.40, 0.66), papel, padre=mano, celdas=5, pend=0.25, semilla=22, T=T)
    for i in range(4):
        geo.bloque('dedo', (0.20, 0.24, 0.42), papel, pos=(-0.26 + i * 0.185, -0.10, 0.46 - 0.03 * abs(i - 1.5)), rot=(0.25, 0.08 * (i - 1.5), 0),
                   padre=mano, celdas=3, pend=0.22, semilla=23 + i, T=T, caja=0.6)
    geo.bloque('pulgar', (0.22, 0.26, 0.46), papel, pos=(0.36, -0.12, 0.05), rot=(0.2, 0.9, 0), padre=mano, celdas=3, pend=0.22, semilla=28, T=T)
    P['mano_a'] = mano
    # ---- brazo caído ------------------------------------------------------------
    Mi('excel_brazo_b', (1.20, 0.05, 2.25), (1.50, -0.55, 1.25), (0.80, 0.72), celdas=7, semilla=30)
    Mi('excel_antebrazo_b', (1.50, -0.55, 1.25), (0.95, -1.30, 0.92), (0.68, 0.6), celdas=6, semilla=31)
    mano_b = geo.vacio('excel_mano_b', (0.82, -1.48, 0.90), raiz, rot=(1.2, 0.1, 0.5))
    geo.bloque('palma', (0.58, 0.34, 0.55), papel, padre=mano_b, celdas=4, pend=0.25, semilla=32, T=T)
    for i in range(4):
        geo.bloque('dedo', (0.18, 0.22, 0.42), papel, pos=(-0.24 + i * 0.165, -0.04, 0.42), rot=(0.5, 0, 0), padre=mano_b, celdas=3,
                   pend=0.2, semilla=33 + i, T=T, caja=0.6)

    # ---- cabeza -----------------------------------------------------------------
    cab = geo.vacio('excel_cabeza', (0.02, -0.40, 3.16), raiz, rot=(0.10, -0.26, 0.10))
    P['cabeza'] = cab
    AN, FO, AL = 1.62, 1.35, 1.50

    def quijada(c):
        k = 1 - 0.16 * max(0.0, -c.z / (AL / 2))
        return Vector((c.x * k, c.y, c.z))
    craneo, arb = geo.bloque('excel_craneo', (AN, FO, AL), papel, padre=cab, celdas=14, pend=0.42, salto=0.035, semilla=40, caja=0.45, T=T, f=quijada)

    def cara(x, z, fuera=0.0):
        loc, n, _, _ = arb.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
        return loc + Vector((0, -fuera, 0))

    P['ojos'] = []

    def domo(c):
        return Vector((c.x, c.y, max(c.z, 0.0)))
    for s, dz in ((-1, 0.02), (1, -0.05)):
        ex, ez = s * 0.36 + 0.03, 0.08 + dz
        e = geo.vacio('excel_ojo', cara(ex, ez, -0.10), cab, rot=(0, s * 0.10 - 0.08, 0))
        rx, rz = 0.27, 0.20
        geo.esfera('globo', 1, esc=(rx, 0.16, rz), mat=ojo_m, padre=e, sub=3)
        px, pz = mirada[0] * rx * 0.42, mirada[1] * rz * 0.4 - 0.03
        pup = geo.vacio('pupila', (px, -0.13, pz), e)
        geo.esfera('iris', 1, esc=(0.105, 0.04, 0.115), mat=iris_m, padre=pup, sub=3)
        geo.esfera('negro', 1, esc=(0.058, 0.03, 0.064), mat=tinta, padre=pup, sub=2, pos=(0.005, -0.022, 0))
        geo.esfera('brillo', 1, esc=(0.026, 0.012, 0.026), mat=luz_m, padre=pup, sub=2, pos=(-0.035, -0.045, 0.04))
        lid = geo.esfera('parpado', 1, esc=(rx * 1.12, 0.19, rz * 1.15), mat=lid_m, padre=e, sub=3, f=domo,
                         rot=(-0.50 + 1.05 * parpado, 0, s * -0.20 - 0.05))
        geo.esfera('parpado_bajo', 1, esc=(rx * 1.10, 0.185, rz * 1.12), mat=lid_m, padre=e, sub=3, f=domo, rot=(math.pi + 0.70, 0, s * -0.06))
        a0 = [(math.cos(a) * rx * 1.25, -0.12 + abs(math.cos(a)) * 0.08, -rz * 0.5 + math.sin(a) * rz * 1.25) for a in (-2.6, -2.1, -1.57, -1.05, -0.55)]
        geo.tubo('ojera', a0, [0.004, 0.013, 0.016, 0.013, 0.004], tinta, lados=6, padre=e)
        P['ojos'].append(dict(eje=e, pupila=pup, parpado=lid))
    # cejas: dos tablas de papel dobladas, cansadas
    geo.bloque('ceja', (0.66, 0.20, 0.13), papel, pos=cara(-0.34, 0.37, 0.05), rot=(0.25, -0.22, 0), padre=cab, celdas=4, pend=0.2, semilla=41, caja=0.35, T=T)
    geo.bloque('ceja', (0.60, 0.20, 0.13), papel, pos=cara(0.42, 0.27, 0.05), rot=(0.25, 0.32, 0), padre=cab, celdas=4, pend=0.2, semilla=42, caja=0.35, T=T)
    geo.bloque('nariz', (0.20, 0.20, 0.34), papel, pos=cara(0.04, -0.16, 0.02), rot=(0.25, 0, 0.04), padre=cab, celdas=3, pend=0.2, semilla=43, cono=0.3, T=T)
    P['boca'] = geo.tubo('excel_boca', [cara(x, z, 0.015) for x, z in ((-0.36, -0.50), (-0.2, -0.455), (0.03, -0.45), (0.26, -0.47), (0.40, -0.54))],
                         [0.006, 0.02, 0.023, 0.02, 0.006], tinta, lados=8, padre=cab)
    geo.bloque('labio', (0.62, 0.22, 0.17), papel, pos=cara(0.03, -0.585, -0.02), rot=(0.1, 0.03, 0), padre=cab, celdas=3, pend=0.15, semilla=44, caja=0.45, T=T)

    # ---- notas adhesivas y cinta ---------------------------------------------------
    rnd = random.Random(5)

    def nota(ob, arbol, origen, giro=0.0, tam=0.34, k=0):
        n = geo.hoja('nota', tam, tam, nota_m[k % 2], nx=3, ny=4, curva=-0.10, semilla=k)
        geo.pegar_en(n, ob, arbol, origen, (0, 1, 0), 0.035, giro)
        geo.hoja('cinta_nota', tam * 0.42, tam * 0.2, cinta_m, nx=2, ny=1, padre=n, pos=(0, tam * 0.5, 0.012), rot=(0, 0, rnd.uniform(-.2, .2)))
        return n
    P['notas'] = [nota(torso[0], torso[1], (0.55, -5, 0.25), 0.1, 0.36, 0), nota(torso[0], torso[1], (-0.15, -5, -0.55), -0.12, 0.38, 1),
                  nota(torso[0], torso[1], (0.75, -5, -0.75), 0.2, 0.34, 2), nota(hombros[0], hombros[1], (-0.95, -5, 0.15), 0.25, 0.34, 3),
                  nota(craneo, arb, (-0.3, -5, 0.62), -0.15, 0.26, 4)]
    for origen, g in (((0.95, -5, 0.3), 0.6), ((0.95, -5, 0.3), -0.6), ((-0.6, -5, 0.2), 0.3)):
        c = geo.hoja('cinta', 0.44, 0.11, cinta_m, nx=3, ny=1)
        geo.pegar_en(c, hombros[0], hombros[1], origen, (0, 1, 0), 0.04, g)
    # rayitas de pluma junto a los dobleces: el dibujo encima del volumen
    for (ob, arb_), puntos in ((torso, ((-0.8, 0.5), (0.2, -0.2), (0.9, 0.7), (-0.4, -0.8), (0.6, -0.5))), (hombros, ((0.5, 0.1), (-0.3, -0.1))),
                               ((craneo, arb), ((-0.55, -0.35), (0.6, 0.55), (0.55, -0.3)))):
        for (x, z) in puntos:
            g = rnd.uniform(-1.0, 1.0)
            for j in range(3):
                h = geo.hoja('rayita', rnd.uniform(0.16, 0.26), 0.014, tinta_3d(), nx=1, ny=1)
                geo.pegar_en(h, ob, arb_, (x + j * 0.05 * math.sin(g), -5, z + j * 0.05 * math.cos(g)), (0, 1, 0), 0.012, g + 1.57)
    return P


def hojas_sueltas(papel, puntos, semilla=1, padre=None):
    """Hojas caídas en el piso. puntos: (x, y, giro)."""
    rnd = random.Random(semilla)
    obs = []
    for i, (x, y, g) in enumerate(puntos):
        u0, v0 = rnd.uniform(0, 0.6), rnd.uniform(0, 0.6)
        obs.append(geo.hoja('hoja_suelta', 0.62, 0.8, papel, nx=4, ny=5, curva=rnd.uniform(-0.05, 0.08), arruga=0.012, semilla=i,
                            pos=(x, y, 0.02 + 0.012 * i), rot=(0, 0, g), uv=(u0, v0, u0 + 0.19, v0 + 0.25), padre=padre))
    return obs


def bolas(papel, puntos, r=0.16, padre=None):
    """Bolas de papel arrugado. puntos: (x, y, z)."""
    return [geo.bloque('bola', (r * 2, r * 1.9, r * 1.8), papel, pos=p, rot=(i, i * 2, i * 3), celdas=7, pend=0.5, semilla=60 + i, sub=3, caja=0.8,
                       T=T, padre=padre)[0] for i, p in enumerate(puntos)]
