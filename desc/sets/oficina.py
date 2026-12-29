"""Oficina de fábrica al atardecer: ventana, anaquel con muestras, escritorio, loseta de barro."""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw
from .. import geo
from ..mat import mat, CREMA, ROSA, NARANJA, AZUL


def _loseta(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    r = os.path.join(carpeta, 'loseta.png')
    rnd = random.Random(4)
    S, n = 1024, 4
    im = Image.new('RGB', (S, S), '#7A3A22')
    d = ImageDraw.Draw(im)
    c = S / n
    for j in range(n):
        for i in range(n):
            k = rnd.uniform(0.86, 1.1)
            col = tuple(int(min(255, v * k)) for v in (201, 104, 58))
            d.rectangle((i * c + 9, j * c + 9, (i + 1) * c - 9, (j + 1) * c - 9), fill=col)
    im.save(r)
    return r


def _madera(carpeta, nombre, base):
    r = os.path.join(carpeta, nombre + '.png')
    rng = np.random.default_rng(len(nombre))
    S = 512
    v = rng.random((S, 1)).astype(np.float32)
    v = np.repeat(np.convolve(v[:, 0], np.ones(5) / 5, 'same')[:, None], S, 1)
    v = v + 0.25 * np.sin(np.linspace(0, 40, S))[None, :] * rng.random((S, 1))
    b = np.array(base, np.float32)
    arr = np.clip(b[None, None] * (0.88 + 0.26 * (v[..., None] - 0.5)), 0, 255).astype(np.uint8)
    Image.fromarray(arr).save(r)
    return r


def construir(carpeta_tex, fondo_y=2.3, pared='#EBB884'):
    rnd = random.Random(2)
    los = mat('loseta', tex=_loseta(carpeta_tex))
    geo.hoja('piso', 24, 24, los, nx=1, ny=1, pos=(0, 0, 0), uv=(0, 0, 10, 10))
    geo.caja('pared', (30, 0.2, 14), (0, fondo_y + 0.1, 6.5), mat('pared', pared)).visible_shadow = False
    geo.caja('zoclo', (30, 0.08, 0.3), (0, fondo_y - 0.03, 0.15), mat('zoclo', '#8A4A2C'))
    # manchas de yeso en la pared
    yeso = mat('yeso', '#DDA672', una_pieza=True)
    for i in range(9):
        geo.esfera('mancha', 1, esc=(rnd.uniform(0.5, 1.4), 0.01, rnd.uniform(0.3, 0.8)), pos=(rnd.uniform(-4, 4), fondo_y - 0.005, rnd.uniform(0.6, 7)), mat=yeso, sub=2)

    # ---- ventana (izquierda) -------------------------------------------------------
    marco = mat('marco', '#7E4426')
    x0, x1, z0, z1 = -4.3, -1.55, 2.0, 6.6
    geo.caja('vidrio', (x1 - x0, 0.02, z1 - z0), ((x0 + x1) / 2, fondo_y - 0.02, (z0 + z1) / 2), mat('vidrio', '#FFE7B0', plano=1.0))
    for i in range(3):       # resplandor: hojas de afuera
        geo.esfera('afuera', 1, esc=(0.5, 0.01, 0.35), pos=(x0 + 0.7 + i * 0.8, fondo_y - 0.035, z0 + 0.8 + (i % 2) * 1.6), mat=mat('afuera%d' % i, '#FFC978', plano=1.0, una_pieza=True), sub=2, rot=(0, i, 0))
    for x in (x0, x1):
        geo.caja('marco', (0.16, 0.14, z1 - z0 + 0.16), (x, fondo_y - 0.08, (z0 + z1) / 2), marco)
    for z in (z0, z1):
        geo.caja('marco', (x1 - x0 + 0.16, 0.14, 0.16), ((x0 + x1) / 2, fondo_y - 0.08, z), marco)
    for k in range(1, 4):
        geo.caja('barra', (0.07, 0.1, z1 - z0), (x0 + (x1 - x0) * k / 4, fondo_y - 0.08, (z0 + z1) / 2), marco)
    for k in range(1, 6):
        geo.caja('barra', (x1 - x0, 0.1, 0.07), ((x0 + x1) / 2, fondo_y - 0.08, z0 + (z1 - z0) * k / 6), marco)
    # ---- anaquel metálico ------------------------------------------------------------
    metal, metal2 = mat('metal', '#9A948C'), mat('metal_osc', '#6F6A66')
    ax0, ax1, prof = -0.45, 2.35, 0.7
    ay = fondo_y - 0.1 - prof / 2
    for x in (ax0, ax1):
        for y in (ay - prof / 2, ay + prof / 2):
            geo.caja('poste', (0.09, 0.09, 5.5), (x, y, 2.75), metal, rot=(0, 0, 0))
    colores = [mat('m_rosa', ROSA), mat('m_naranja', NARANJA), mat('m_crema', CREMA), mat('m_negro', '#2B2733'), mat('m_azul', '#2E3A7A'),
               mat('m_carton', '#D9A066'), mat('m_rosa2', '#F0469A'), mat('m_naranja2', '#F5A23A')]
    for j, z in enumerate((1.45, 2.35, 3.28, 4.2, 5.05)):
        geo.caja('entrepano', (ax1 - ax0 + 0.1, prof + 0.06, 0.09), ((ax0 + ax1) / 2, ay, z), metal2, rot=(0, rnd.uniform(-.008, .008), 0))
        x = ax0 + 0.2
        i = 0
        while x < ax1 - 0.35:
            c = colores[(i * 3 + j * 2 + rnd.randrange(3)) % len(colores)]
            if (i + j) % 2 == 0:            # carrete parado
                r, h = rnd.uniform(0.17, 0.24), rnd.uniform(0.32, 0.55)
                geo.tubo('carrete', [(x + r, ay - 0.05, z + 0.05), (x + r, ay - 0.05, z + 0.05 + h)], [r, r], c, lados=16, tapa=0.02)
                geo.tubo('tapa', [(x + r, ay - 0.05, z + 0.05 + h), (x + r, ay - 0.05, z + 0.1 + h)], [r * 0.3, r * 0.3], metal, lados=8, tapa=0.1)
                x += 2 * r + rnd.uniform(0.03, 0.12)
            else:                           # caja
                a, h = rnd.uniform(0.36, 0.6), rnd.uniform(0.32, 0.56)
                geo.caja('caja', (a, 0.42, h), (x + a / 2, ay - 0.05, z + 0.045 + h / 2), c, rot=(0, 0, rnd.uniform(-.15, .15)), bisel=0.012)
                if i % 2:
                    geo.caja('etiqueta', (a * 0.5, 0.01, h * 0.3), (x + a / 2, ay - 0.265, z + 0.045 + h * 0.55), colores[2], rot=(0, 0.05, 0))
                x += a + rnd.uniform(0.04, 0.12)
            i += 1
    # maceta arriba del anaquel
    barro = mat('barro', '#C4643A')
    hoja1, hoja2 = mat('hoja_v', '#3F7D3C'), mat('hoja_v2', '#63A24E')
    px, pz = ax0 + 0.55, 5.14
    geo.tubo('maceta', [(px, ay, pz), (px, ay, pz + 0.42)], [0.2, 0.3], barro, lados=14, tapa=0.02)
    for i in range(22):
        a, l = rnd.uniform(0, 6.28), rnd.uniform(0.25, 0.55)
        cae = i % 3 == 0
        geo.esfera('hoja', 1, esc=(0.11, 0.02, 0.2), pos=(px + math.cos(a) * l, ay - 0.1 + math.sin(a) * 0.2 - 0.1 * cae, pz + 0.5 + rnd.uniform(0, 0.45) - (0.9 * rnd.random() if cae else 0)),
                   mat=hoja1 if i % 2 else hoja2, sub=2, rot=(rnd.uniform(-.6, .6), rnd.uniform(-1.2, 1.2), a))
    # cartel rosa
    geo.caja('cartel', (1.6, 0.04, 2.2), (3.25, fondo_y - 0.03, 4.9), mat('cartel', ROSA), rot=(0, 0.02, 0))
    return dict(madera=mat('madera', tex=_madera(carpeta_tex, 'madera', (181, 101, 47))), madera2=mat('madera_osc', '#8B4A22'))


def escritorio(M, pos=(0, 0, 0), ancho=2.0, fondo=0.95, alto=0.80):
    """Escritorio de madera abierto, con carpeta y bote de plumas. El origen es el centro, en el piso."""
    r = geo.vacio('escritorio', pos)
    geo.hoja('cubierta_tex', ancho + 0.1, fondo + 0.1, M['madera'], nx=1, ny=1, pos=(0, 0, alto + 0.003), padre=r)
    geo.caja('cubierta', (ancho + 0.1, fondo + 0.1, 0.07), (0, 0, alto - 0.035), M['madera2'], padre=r, bisel=0.01)
    geo.caja('faldon', (ancho - 0.1, 0.05, 0.2), (0, -fondo / 2 + 0.08, alto - 0.17), M['madera2'], padre=r)
    geo.caja('faldon', (0.05, fondo - 0.1, 0.2), (-ancho / 2 + 0.08, 0, alto - 0.17), M['madera2'], padre=r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.caja('pata', (0.10, 0.10, alto - 0.07), (sx * (ancho / 2 - 0.08), sy * (fondo / 2 - 0.08), (alto - 0.07) / 2), M['madera2'], padre=r,
                     rot=(0, sx * 0.015, 0))
    # carpeta naranja
    c = geo.vacio('carpeta', (-0.60, -0.14, alto + 0.01), r, rot=(0, 0, 0.12))
    geo.caja('hojas', (0.50, 0.36, 0.10), (0.01, 0, 0.07), mat('c_hojas', '#F3EFE6'), padre=c)
    geo.caja('tapa_a', (0.54, 0.40, 0.03), (0, 0, 0.135), mat('c_tapa', NARANJA), padre=c, bisel=0.008, rot=(0, -0.02, 0))
    geo.caja('tapa_b', (0.54, 0.40, 0.03), (0, 0, 0.015), mat('c_tapa2', NARANJA), padre=c, bisel=0.008)
    geo.caja('lomo', (0.04, 0.40, 0.15), (-0.27, 0, 0.075), mat('c_lomo', '#E87400'), padre=c, bisel=0.008)
    geo.toro('ojillo', 0.03, 0.01, mat('c_ojillo', '#6F6A66'), pos=(-0.292, -0.1, 0.075), rot=(0, math.pi / 2, 0), padre=c, seg=10, lados=5)
    # bote de plumas
    bx = ancho / 2 - 0.2
    geo.tubo('bote', [(bx, -0.25, alto), (bx, -0.25, alto + 0.26)], [0.105, 0.115], mat('bote', '#E9E2D2'), lados=14, padre=r, tapa=0.02)
    for i, col in enumerate((ROSA, '#2B2733', NARANJA, '#2E3A7A')):
        geo.tubo('pluma', [(bx - 0.05 + i * 0.035, -0.25, alto + 0.2), (bx - 0.09 + i * 0.06, -0.26, alto + 0.46 - 0.03 * (i % 2))], 0.017, mat('pluma%d' % i, col), lados=6, padre=r, tapa=0.8)
    return r


def silla(pos=(0, 0, 0), giro=0.0, escala=1.0):
    r = geo.vacio('silla', pos, rot=(0, 0, giro))
    r.scale = (escala,) * 3
    m = mat('silla', '#3A3442')
    geo.caja('respaldo', (0.62, 0.10, 0.80), (0, 0.30, 1.0), m, padre=r, bisel=0.06, rot=(-0.10, 0, 0), cortes=2)
    geo.caja('asiento', (0.62, 0.56, 0.10), (0, 0.02, 0.50), m, padre=r, bisel=0.04)
    geo.tubo('poste', [(0, 0.05, 0.10), (0, 0.05, 0.46)], 0.04, mat('silla_metal', '#6F6A66'), lados=8, padre=r)
    for i in range(5):
        a = i * 1.2566 + 0.3
        geo.tubo('pata', [(0, 0.05, 0.12), (math.cos(a) * 0.34, 0.05 + math.sin(a) * 0.34, 0.06)], 0.03, m, lados=6, padre=r)
        geo.esfera('rueda', 0.05, pos=(math.cos(a) * 0.34, 0.05 + math.sin(a) * 0.34, 0.05), mat=m, padre=r, sub=2)
    return r


def bote_basura(pos=(0, 0, 0), escala=1.0):
    r = geo.vacio('basura', pos)
    r.scale = (escala,) * 3
    geo.tubo('bote', [(0, 0, 0.0), (0, 0, 0.95)], [0.42, 0.55], mat('basura', '#34303C'), lados=18, padre=r, tapa=0.02)
    geo.toro('aro', 0.55, 0.035, mat('basura_aro', '#4A4654'), pos=(0, 0, 0.95), padre=r, seg=24, lados=6)
    return r
