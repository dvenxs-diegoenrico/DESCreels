"""Oficina de fábrica al atardecer, a la escala de los personajes esculpidos (piso z=0, cámara en y=-10)."""
import math, random
from .. import geo
from ..mat import mat, CREMA, ROSA, NARANJA
from .oficina import _loseta, _madera

PARED = 2.6


def construir(tex):
    rnd = random.Random(8)
    geo.hoja('piso', 30, 30, mat('loseta', tex=_loseta(tex)), nx=1, ny=1, uv=(0, 0, 8.5, 8.5), rot=(0, 0, 0.0))
    geo.caja('pared', (30, 0.2, 16), (0, PARED + 0.1, 8), mat('pared', '#E9AE74')).visible_shadow = False
    geo.caja('guardapolvo', (30, 0.06, 1.7), (0, PARED - 0.02, 0.85), mat('guarda', '#B9553A'))
    geo.caja('moldura', (30, 0.1, 0.1), (0, PARED - 0.04, 1.72), mat('moldura', '#7E3A2A'))
    ladr, lad2 = mat('ladrillo', '#CF7F50'), mat('ladrillo2', '#D98F5C')
    for (x, z) in ((-0.95, 6.35), (-0.35, 6.1), (-0.95, 5.9), (-0.55, 6.6), (2.45, 3.0), (2.2, 2.75)):       # yeso caído
        geo.caja('lad', (0.5, 0.03, 0.2), (x, PARED - 0.01, z), ladr if rnd.random() < .5 else lad2, rot=(0, rnd.uniform(-.03, .03), 0), bisel=0.02)
    # ventana
    marco = mat('marco', '#6E3420')
    x0, x1, z0, z1 = -4.6, -1.30, 3.0, 7.6
    geo.caja('cielo', (x1 - x0, 0.02, z1 - z0), ((x0 + x1) / 2, PARED - 0.02, (z0 + z1) / 2), mat('cielo', '#FFE09A', plano=1.0))
    fuera = mat('palma', '#F7B35A', plano=1.0, una_pieza=True)
    for i in range(7):
        a = -0.2 + i * 0.55
        geo.esfera('palma', 1, esc=(0.55, 0.01, 0.10), pos=(-2.05 + 0.4 * math.cos(a), PARED - 0.04, 4.6 + 0.4 * math.sin(a)), rot=(0, -a, 0), mat=fuera, sub=2)
    geo.caja('tronco', (0.1, 0.01, 1.6), (-2.05, PARED - 0.04, 3.8), fuera)
    for x in (x0, x1):
        geo.caja('marco', (0.2, 0.22, z1 - z0 + 0.2), (x, PARED - 0.1, (z0 + z1) / 2), marco, bisel=0.02)
    geo.caja('repisa', (x1 - x0 + 0.5, 0.42, 0.14), ((x0 + x1) / 2, PARED - 0.18, z0 - 0.05), marco, bisel=0.02)
    for k in range(1, 5):
        geo.caja('barra', (0.07, 0.1, z1 - z0), (x0 + (x1 - x0) * k / 5, PARED - 0.08, (z0 + z1) / 2), marco)
    for k in range(1, 7):
        geo.caja('barra', (x1 - x0, 0.1, 0.07), ((x0 + x1) / 2, PARED - 0.08, z0 + (z1 - z0) * k / 7), marco)
    # anaquel de ángulo ranurado
    me, mo, hueco = mat('metal', '#7F8794'), mat('metal_osc', '#4D5060'), mat('ranura', '#1E1A2A')
    ax0, ax1, prof = -0.15, 2.05, 0.8
    ay = PARED - 0.15 - prof / 2
    fr = ay - prof / 2
    for x in (ax0, ax1):
        for y in (fr, ay + prof / 2):
            geo.caja('poste', (0.13, 0.06, 6.5), (x, y, 3.25), me)
        for k in range(26):
            geo.caja('ranura', (0.035, 0.02, 0.09), (x, fr - 0.03, 0.35 + k * 0.24), hueco)
    cs = [mat('m%d' % i, c) for i, c in enumerate((ROSA, NARANJA, CREMA, '#2B2733', '#24357C', '#D9A066', '#F2509E', '#FFB03A', '#3D6E6B'))]
    for j, z in enumerate((1.35, 2.35, 3.35, 4.4, 5.45, 6.4)):
        geo.caja('entrepano', (ax1 - ax0 + 0.16, prof + 0.06, 0.05), ((ax0 + ax1) / 2, ay, z), mo)
        geo.caja('canto', (ax1 - ax0 + 0.18, 0.05, 0.13), ((ax0 + ax1) / 2, fr - 0.02, z - 0.02), me, rot=(0, rnd.uniform(-.008, .008), 0), bisel=0.01)
        if j == 5:
            continue
        x, i = ax0 + 0.14, 0
        while x < ax1 - 0.42:
            c = cs[(i * 4 + j * 3 + rnd.randrange(2)) % len(cs)]
            t = (i * 2 + j) % 5
            if t in (0, 3):                       # rollo de tela o vinil, con centro de cartón
                r, h = rnd.uniform(0.15, 0.21), rnd.uniform(0.42, 0.72)
                geo.tubo('rollo', [(x + r, ay - .15, z + .04), (x + r, ay - .15, z + .04 + h)], [r, r], c, lados=22, tapa=0.01, suave=True)
                geo.tubo('centro', [(x + r, ay - .15, z + h), (x + r, ay - .15, z + .09 + h)], [r * .35] * 2, cs[5], lados=12, tapa=0.01)
                geo.caja('vuelta', (0.012, 0.012, h), (x + r * 1.55, ay - .15 - r * .84, z + .04 + h / 2), hueco)
                x += 2 * r + rnd.uniform(.02, .07)
            elif t == 1:                          # carpetas de argolla
                for q in range(rnd.randint(2, 4)):
                    c2 = cs[(q * 2 + j + i) % len(cs)]
                    geo.caja('carpeta', (0.115, 0.42, 0.62), (x + .06, ay - .12, z + .34), c2, rot=(0, rnd.uniform(-.05, .05), 0), bisel=0.01)
                    geo.caja('lomo', (0.07, 0.01, 0.17), (x + .06, ay - .34, z + .46), cs[2])
                    x += .128
                x += .05
            else:                                 # cajas, algunas encimadas, con cinta y etiqueta
                a, h = rnd.uniform(.38, .58), rnd.uniform(.26, .42)
                for q in range(2 if h < .36 else 1):
                    c2 = cs[(5, 2, 1, 4)[(q + i + j) % 4]]
                    geo.caja('caja', (a * (1 - .12 * q), .46, h), (x + a / 2, ay - .12, z + .03 + h * (q + .5)), c2, rot=(0, 0, rnd.uniform(-.14, .14)), bisel=0.012)
                    geo.caja('etq', (a * .38, .01, h * .36), (x + a * .56, ay - .39, z + .03 + h * (q + .5)), cs[2] if c2 != cs[2] else cs[0], rot=(0, rnd.uniform(-.06, .06), 0))
                x += a + rnd.uniform(.03, .09)
            i += 1
    # arriba: caja grande, rollos y planta colgante
    geo.caja('cajota', (0.85, .6, .55), (1.55, ay, 6.72), cs[5], rot=(0, 0, .08), bisel=.02)
    geo.tubo('maceta', [(.42, ay - .1, 6.44), (.42, ay - .1, 6.86)], [.21, .30], mat('barro', '#C4532F'), lados=18, tapa=0.01)
    v1, v2 = mat('hoja1', '#2F7A46'), mat('hoja2', '#62A83F')
    for t, (dx, lar) in enumerate(((-.45, 1.5), (-.22, 2.1), (.12, 1.1), (.42, .8))):
        pts = [(.42 + dx * u, fr - .1 - .12 * math.sin(u * 3), 6.95 - lar * u ** 1.6) for u in (.2, .45, .7, 1.0)]
        geo.tubo('guia', pts, .014, v1, lados=5)
        for k in range(int(5 + lar * 5)):
            u = .15 + .85 * k / (5 + lar * 5)
            geo.esfera('hoja', 1, esc=(.10, .02, .15), pos=(.42 + dx * u + (.09 if k % 2 else -.09), fr - .14, 6.95 - lar * u ** 1.6), rot=(rnd.uniform(-.4, .4), (1.9 if k % 2 else -1.9) + rnd.uniform(-.4, .4), 0), mat=v1 if k % 3 else v2, sub=2)
    # cartel a la derecha
    geo.caja('cartel', (1.2, .04, 2.0), (3.0, PARED - .03, 5.6), mat('cartel', ROSA), rot=(0, .02, 0))
    return dict(tex=tex)


def escritorio(M, x0=-0.25, x1=3.2, fr=-3.15, at=-1.75, alto=1.80):
    """Escritorio de madera con frente cerrado, cajón, carpeta, taza con plumas y papeles."""
    mad = mat('mad', tex=_madera(M['tex'], 'madera', (176, 88, 42)))
    m2, m3 = mat('mad2', '#9C4E26'), mat('mad3', '#6E3118')
    cx, w = (x0 + x1) / 2, x1 - x0
    geo.hoja('cubierta', w + .16, at - fr + .1, mad, nx=1, ny=1, pos=(cx, (fr + at) / 2, alto + .002), uv=(0, 0, 2, 1))
    geo.caja('canto', (w + .16, at - fr + .1, .12), (cx, (fr + at) / 2, alto - .06), m2, bisel=.015)
    geo.caja('frente', (w - .1, .06, alto - .3), (cx + .05, fr + .12, alto / 2 + .02), m2)
    for k in range(5):                              # duelas
        geo.caja('duela', (.018, .02, alto - .34), (x0 + .42 + k * .52, fr + .085, alto / 2 + .02), m3)
    for x in (x0 + .1, x1 - .1):
        geo.caja('pata', (.17, .17, alto - .1), (x, fr + .12, (alto - .1) / 2), m3, bisel=.02)
    geo.caja('zoclo', (w, .1, .16), (cx, fr + .1, .16), m3)
    # carpeta con hojas
    c = geo.vacio('carp', (.18, fr + .42, alto), rot=(0, 0, .16))
    n1, n2, hj = mat('cn', NARANJA), mat('cn2', '#D96A00'), mat('ch', '#F6EFDD')
    geo.caja('hojas', (.70, .56, .17), (.02, 0, .115), hj, padre=c)
    geo.caja('t1', (.78, .62, .035), (0, 0, .22), n1, padre=c, bisel=.01, rot=(0, .02, 0))
    geo.caja('t2', (.78, .62, .035), (0, 0, .02), n1, padre=c, bisel=.01)
    geo.caja('lomo', (.05, .62, .235), (-.39, 0, .12), n2, padre=c, bisel=.015)
    # taza con plumas
    tx, ty = 1.24, fr + .22
    geo.tubo('taza', [(tx, ty, alto), (tx, ty, alto + .33)], [.15, .16], mat('taza', '#EDE3CF'), lados=22, tapa=.01)
    for i, q in enumerate((ROSA, '#24357C', NARANJA, '#2B2733', '#FFD23F')):
        geo.tubo('pluma', [(tx - .08 + i * .04, ty, alto + .2), (tx - .15 + i * .075, ty - .02, alto + .60 - .06 * (i % 2))], .025, mat('pl%d' % i, q), lados=8, tapa=.7)
    # notas pegadas al frente
    for x, z, g, q in ((.55, 1.3, .08, '#FFD23F'), (.98, 1.18, -.1, '#FF7DBE')):
        geo.hoja('nota', .30, .30, mat('nt' + q, q), nx=3, ny=4, curva=-.08, pos=(x, fr + .055, z), rot=(math.pi / 2, g, 0))


def silla(x=1.25, y=-1.2, z=1.55):
    m = mat('silla', '#332B40')
    geo.caja('respaldo', (1.35, .16, 1.55), (x - .28, y, z + .35), m, rot=(-.06, -.05, .1), bisel=.16, cortes=2, suave=True)


def basura(papel_tex=None, x=-1.02, y=-4.5):
    n, a = mat('bote', '#2E2838'), mat('aro', '#574F66')
    geo.tubo('bote', [(x, y, 0), (x, y, .95)], [.34, .46], n, lados=26, tapa=.01)
    geo.toro('aro', .46, .035, a, pos=(x, y, .95), seg=30, lados=8)
    b = mat('bola', '#EDE2CB')
    for i, (dx, dy, dz, r) in enumerate(((-.18, -.05, 1.02, .21), (.15, -.1, 1.04, .20), (0, .1, 1.18, .22), (.72, -.35, .17, .19))):
        geo.bloque('bola', (r * 2,) * 3, b, pos=(x + dx, y + dy, dz), rot=(i, i * 2, i), celdas=15, pend=.32, salto=.05, semilla=70 + i, sub=4, caja=.95)
