"""Toma 2a (4-7 s). Primer plano: el Excel tose una celda rosa."""
from comun import *
import math, random
from desc import esculpido, geo
from desc.mat import mat, ROSA, CREMA
from desc.sets import taller
abrir()
taller.construir(TMP)
e = esculpido.traer('excel', pos=(-1.0, .2, 0), alto=5.3, brilla=True)
esculpido.gesto(e, [(.092, .827, 0, .022, (.09, .05)), (.205, .805, 0, .026, (.07, .05)), (.112, .625, .0, -.030, (.09, .045)), (.105, .672, 0, .012, (.07, .025))])
W = lambda x, y, z: (-1 + x * 5.3, .2 + y * 5.3, z * 5.3)
geo.esfera('boca', 1, esc=(.27, .16, .15), pos=W(.110, -.205, .650), rot=(.1, .22, .1), mat=mat('boca', '#3A0F2E'), sub=4)
geo.esfera('lengua', 1, esc=(.15, .08, .06), pos=W(.114, -.226, .634), rot=(.1, .22, 0), mat=mat('lengua', '#C2406A'), sub=3)
cel_t = mat('celda_ref', tex=os.path.join(PAN, 'celda.png'), plano=.9)
cel, br, tr = mat('celda', '#FF1F96', brillo=.9), mat('celdab', CREMA), mat('trazo', '#0A0A0A', linea=1.0)
c = geo.hoja('celda', .62, .36, cel_t, nx=6, ny=4, curva=.14, arruga=.006, pos=(.24, -2.5, 3.10), rot=(math.pi / 2 - .25, .20, .10))
rnd = random.Random(3)
for i, (x, z, s, g) in enumerate(((-.08, 3.30, .15, .4), (.10, 3.02, .11, -.5), (-.18, 2.86, .09, .9), (.02, 2.72, .10, 1.2))):       # migajas de papel
    geo.hoja('miga', s, s * .7, br if i % 2 else cel, nx=2, ny=2, arruga=.02, semilla=i, pos=(x, -2.4 - i * .05, z), rot=(math.pi / 2 + rnd.uniform(-.6, .6), g, .3))
render.camara((-.22, -6.6, 3.62), (-.22, 0, 3.62), lente=54)
render.sol((.30, .85, -.55), fuerza=2.9); render.contraluz()


def encima(im):
    letras.poner(im, ['¡COF!'], (800, 960), 132, color=letras.ROSA, giro=-13, sombra=letras.NARANJA)
    letras.subtitulo(im, ['Nadie', 'lo entiende.'], y=1490)


cerrar('toma2a', encima, foco=5.2, desfase=.9, trazo=1.35, punto=13)
