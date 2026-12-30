"""Comida familiar: mesa con mantel, platos, tortillero, celular vibrando y brazos que se asoman."""
import math, random, numpy as np
from .. import geo
from ..mat import mat, CREMA, ROSA, NARANJA
from ..sdf import pieza, elip, tubo, smin
from PIL import Image, ImageDraw
import os


def _mantel(d):
    r = os.path.join(d, 'mantel.png'); S = 1024; n = 16; im = Image.new('RGB', (S, S), '#F6EBD6'); g = ImageDraw.Draw(im, 'RGBA'); c = S // n
    for i in range(0, n, 2):
        g.rectangle((i * c, 0, i * c + c, S), fill=(226, 74, 60, 120)); g.rectangle((0, i * c, S, i * c + c), fill=(226, 74, 60, 120))
    im.save(r); return r


def _brazo(nombre, p, piel, manga, sem=0):
    a, b, c = p
    f = lambda P: smin(tubo(P, (a, b, c), (.23, .20, .13)), _mano(P, c, np.array(c) - np.array(b)), .06)
    lo = np.minimum.reduce([a, b, c]) - .5; hi = np.maximum.reduce([a, b, c]) + .5
    pieza(nombre, f, tuple(zip(lo, hi)), .022, piel)
    m = lambda P: tubo(P, (np.array(a) - (np.array(b) - np.array(a)) * .6, a), (.34, .31)) + .02 * np.sin(14 * P[..., 0] + 9 * P[..., 1])
    a0 = np.array(a) - (np.array(b) - np.array(a)) * .6; lo = np.minimum(a0, a) - .5; hi = np.maximum(a0, a) + .5
    pieza(nombre + '_manga', m, tuple(zip(lo, hi)), .026, manga)


def _mano(P, c, d):
    d = d / np.linalg.norm(d); l = np.cross(d, (0, 0, 1)); l = l / np.linalg.norm(l); c = np.array(c)
    m = elip(P, c + d * .12, (.17, .17, .10))
    for i in range(4):
        s = (i - 1.5) * .085
        m = smin(m, tubo(P, (c + d * .2 + l * s, c + d * .40 + l * s * 1.1 + np.array((0, 0, .03)), c + d * .52 + l * s * 1.1 - np.array((0, 0, .07))), (.055, .052, .04)), .015)
    return smin(m, tubo(P, (c + l * .12, c + d * .2 + l * .24, c + d * .33 + l * .22), (.06, .055, .04)), .02)


def construir(tex, celular=True, vib=1):
    rnd = random.Random(4)
    geo.caja('pared', (30, .2, 16), (0, 3.2, 5), mat('pared', '#F2B24C')).visible_shadow = False
    geo.caja('franja', (30, .06, 2.2), (0, 3.08, .2), mat('franja', '#1F8A83')); geo.caja('mold', (30, .1, .10), (0, 3.05, 1.32), mat('mold', '#125E5C'))
    # papel picado
    cs = [mat('pp%d' % i, c) for i, c in enumerate((ROSA, NARANJA, '#1FA39A', '#6A3FA0', '#FFD23F'))]
    hu = mat('hueco', '#B87A2A', una_pieza=True)
    for fila, (z, y) in enumerate(((5.55, 2.6), (4.85, 2.85))):
        q = [(-3.2 + i * .8, y, z - .38 * math.sin(math.pi * i / 8)) for i in range(9)]; geo.tubo('hilo', q, .015, mat('hilo%d' % fila, '#2B1747'), lados=5)
        for i in range(8):
            x = -2.8 + i * .8; z0 = z - .38 * math.sin(math.pi * (i + .5) / 8)
            geo.hoja('picado', .70, .60, cs[(i + fila * 2) % 5], nx=4, ny=4, curva=.05, arruga=.01, semilla=i, pos=(x, y - .02, z0 - .32), rot=(math.pi / 2 + rnd.uniform(-.12, .05), rnd.uniform(-.08, .08), 0))
            for dx, dz in ((-.17, .08), (.17, .08), (0, -.05), (-.17, -.16), (.17, -.16)):
                geo.esfera('h', 1, esc=(.055, .01, .055), pos=(x + dx, y - .06, z0 - .32 + dz), mat=hu, sub=2)
    # retratos
    for x, z, a, h, g, c in ((-1.75, 3.15, .75, .95, -.05, '#E9D7B8'), (1.85, 3.3, .85, .70, .05, '#BFD8D2')):
        geo.caja('cuadro', (a, .1, h), (x, 3.05, z), mat('cm' + c, '#7A3A1E'), rot=(0, g, 0), bisel=.02); geo.caja('foto', (a - .18, .12, h - .18), (x, 3.03, z), mat('ft' + c, c), rot=(0, g, 0))
        for q in (-.12, .13):
            geo.esfera('cara', 1, esc=(.10, .02, .12), pos=(x + q, 2.95, z + .06), mat=mat('fc%g' % q + c, '#B9764A'), sub=3); geo.esfera('cpo', 1, esc=(.15, .02, .13), pos=(x + q, 2.955, z - .17), mat=mat('fb%g' % q + c, ROSA if q > 0 else '#2B4C8C'), sub=3)
    # mesa: superficie z=0
    geo.hoja('mantel', 7.5, 6.0, mat('mantel', tex=_mantel(tex)), nx=1, ny=1, pos=(0, -1.6, .001), uv=(0, 0, 1.9, 1.52)); geo.caja('mesa', (7.5, 6.0, .3), (0, -1.6, -.16), mat('mesa', '#8A4322'))
    lo, sa, ve = mat('loza', '#F7F1E3'), mat('salsa', '#C9301C'), mat('verde', '#5E8E2E')
    def plato(x, y, r=.52):
        geo.tubo('plato', [(x, y, .01), (x, y, .09)], [r * .6, r], lo, lados=34, tapa=.02); geo.toro('filo', r * .97, .025, mat('filo', '#2A6CB0'), pos=(x, y, .10), seg=36, lados=6); geo.tubo('fondo', [(x, y, .08), (x, y, .10)], [r * .74] * 2, mat('fondo', '#EADFC8'), lados=30, tapa=.01)
    plato(-1.18, -1.95, .55); plato(1.25, -1.35, .48)
    for i in range(3):                             # tacos
        geo.esfera('taco', 1, esc=(.11, .27, .15), pos=(-1.36 + i * .19, -1.95, .20), rot=(0, -.25, .1), mat=mat('tortilla', '#EBBE6C'), sub=3); geo.esfera('rell', 1, esc=(.05, .24, .10), pos=(-1.36 + i * .19, -1.95, .31), rot=(0, 0, .1), mat=ve if i % 2 else sa, sub=3)
    for i in range(7): geo.esfera('arroz', 1, esc=(.12, .12, .07), pos=(1.25 + .19 * math.cos(i), -1.35 + .19 * math.sin(i), .14), mat=mat('arroz', '#F08A3C'), sub=2)
    geo.tubo('tortillero', [(-1.45, -.55, 0), (-1.45, -.55, .34)], [.36, .42], mat('mimbre', '#C98B3E'), lados=22, tapa=.03)
    geo.esfera('trapo', 1, esc=(.40, .40, .22), pos=(-1.45, -.55, .36), mat=mat('trapo', ROSA), sub=3)
    geo.tubo('molcajete', [(1.38, -.45, 0), (1.38, -.45, .30)], [.22, .33], mat('piedra', '#4A4452'), lados=18, tapa=.02); geo.tubo('sals', [(1.38, -.45, .29), (1.38, -.45, .315)], [.27] * 2, sa, lados=18, tapa=.02)
    geo.tubo('vaso', [(.98, -2.35, 0), (.98, -2.35, .55)], [.15, .19], mat('jamaica', '#B4163F'), lados=20, tapa=.01); geo.toro('bv', .19, .02, lo, pos=(.98, -2.35, .55), seg=24, lados=6)
    _brazo('fam1', ((-2.5, -1.3, .45), (-2.0, -1.0, .52), (-1.75, -.80, .62)), '#B87042', '#FF9A1F'); _brazo('fam2', ((2.45, -.55, .38), (2.05, -.80, .40), (1.78, -.98, .38)), '#E0A074', '#6A3FA0')
    if celular:
        c = geo.vacio('cel', (.0, -.98, .14), rot=(.10, -.07, .13 + (.07 if vib else -.03))); c.scale = (.80,) * 3; geo.caja('cuerpo', (.62, 1.16, .09), (0, 0, 0), mat('cel', '#15101C'), padre=c, bisel=.045)
        geo.caja('pant', (.54, 1.06, .012), (0, 0, .047), mat('pant', '#2B1C5A', plano=1.), padre=c)
        for i, (w, y) in enumerate(((.46, .30), (.46, .06), (.36, -.18))):
            geo.caja('msg', (w, .17, .012), (-.02 - (.46 - w) / 2, y, .056), mat('msg%d' % i, '#F5F2EC' if i else '#FF2D95', plano=1.), padre=c, bisel=.005)
            for k in range(2): geo.caja('ren', (w * (.72 - .2 * k), .026, .006), (-.03 - (.46 - w) / 2 - w * .1 * k, y + .035 - .06 * k, .064), mat('ren', '#15101C'), padre=c)
        tr = mat('vib', '#0A0A0A', linea=1.0)
        for s in ((-1, 1) if vib else ()):
            for k in range(3):
                R = .58 + k * .16; geo.tubo('vibra', [(s * (R * math.cos(a)), 1.25 * R * math.sin(a), .02) for a in (-.55, -.2, .2, .55)], [.012, .034 - .006 * k, .034 - .006 * k, .012], tr, lados=6, padre=c)
