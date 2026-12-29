"""Toma 4 (15-20 s). El Excel se desdobla en hojas que vuelan y se ordenan en el cotizador."""
from comun import *
import math, random
from desc import geo
from desc.mat import mat, ROSA, NARANJA, CREMA
from desc.personajes.excel import textura
from desc.sets import taller
abrir()
M = taller.construir(TMP); taller.escritorio(M, x0=-3.2, x1=3.2, fr=-3.0, at=-1.2, alto=1.35)
# pantalla
P = geo.vacio('pantalla', (.30, -2.2, 3.90), rot=(-.04, .015, -.10)); w, h = 2.06, 2.06 * 1.24
geo.caja('marco', (w + .26, .20, h + .26), (0, .06, 0), mat('marco4', '#17131F'), padre=P, bisel=.09); geo.caja('orilla', (w + .10, .02, h + .10), (0, -.045, 0), mat('orilla4', '#3A3348'), padre=P, bisel=.004)
geo.hoja('ui', w, h, mat('ui', tex=os.path.join(PAN, 'cotizador.png'), plano=1.), nx=1, ny=1, pos=(0, -.065, 0), rot=(math.pi / 2, 0, 0), padre=P)
geo.caja('pie', (.5, .25, 1.2), (0, .2, -h / 2 - .55), mat('pie4', '#3A3348'), padre=P, bisel=.03); geo.caja('base', (1.5, .7, .09), (0, .05, -h / 2 - 1.18), mat('base4', '#17131F'), padre=P, bisel=.03)
# sello
S = geo.vacio('sello', (1.10, -2.62, 2.84), rot=(math.pi / 2, .24, 0)); S.scale = (.74,) * 3; n = 18
geo.tubo('sello', [(0, 0, 0), (0, 0, .10)], [.48, .48], mat('sello', ROSA), lados=40, tapa=.01, padre=S, arruga=lambda t, a: 1 + .055 * math.cos(n * a / 2.0))
geo.toro('aro', .37, .016, mat('aro4', CREMA, plano=1.), pos=(0, 0, .115), padre=S, seg=40, lados=6)
# hojas: salen de un remolino abajo a la izquierda y llegan a la pantalla
rc, rb = textura(TMP); pap, cr = mat('hoja4', tex=rc, tex_brillo=rb), mat('reves', '#EADFC9'); nt = [mat('n4a', '#FFD23F'), mat('n4b', NARANJA)]
rnd = random.Random(12)
import numpy as np
from scipy.interpolate import PchipInterpolator as Pc
cam = np.array([(.15, 1.55), (-.75, 1.50), (-1.22, 2.05), (-1.18, 3.1), (-1.12, 4.3), (-.80, 5.30), (.05, 5.66), (.80, 5.52)]); q = np.linspace(0, 1, len(cam)); fx, fz = Pc(q, cam[:, 0]), Pc(q, cam[:, 1])
for i in range(46):
    t = (i / 45) ** 1.35; g = (1 - t) ** .8                       # abajo van amontonadas y sin orden; arriba, ya derechas
    x, z = float(fx(t)) + rnd.gauss(0, .16) * (.35 + g), float(fz(t)) + rnd.gauss(0, .12) * (.35 + g)
    s = .34 + .30 * rnd.random() + .14 * g; u, v = rnd.uniform(0, .7), rnd.uniform(0, .7); y = -3.0 - .5 * rnd.random() if x < -.80 or z < 2.4 else -1.85
    geo.hoja('vuela', s * .78, s, nt[i % 2] if i % 9 == 4 else (cr if i % 7 == 3 else pap), nx=6, ny=7, curva=rnd.uniform(-.40, .40) * (.3 + g), arruga=.014 * g + .002, semilla=i, pos=(x, y, z),
             rot=(math.pi / 2 + rnd.uniform(-.8, .8) * (.25 + g), -.9 * (1 - t) + rnd.uniform(-.7, .7) * (.2 + g), rnd.uniform(-.6, .6) * (.2 + g)), uv=(u, v, u + .20, v + .26))
render.camara((0, -10, 3.15), (0, 0, 3.15), lente=52)
render.sol((.30, .85, -.55), fuerza=2.9); render.contraluz()


import bpy
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update(); u_ = wc(bpy.context.scene, bpy.context.scene.camera, S.matrix_world.translation)


def encima(im):
    letras.poner(im, ['2 s'], (u_.x * 1080, (1 - u_.y) * 1920), 76, color='#FFFFFF', giro=-13, borde=0, sombra=None)
    letras.subtitulo(im, ['el precio', 'en segundos.'], y=1500)


cerrar('toma4', encima, foco=7.4, hondo=12, desfase=1.0, trazo=1.15, rayos=((-.05, .02), .80, ((-.16, .07), (-.03, .10), (.12, .05)), 1.25))
