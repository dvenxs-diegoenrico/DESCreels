"""Toma 2b (7-10 s). Corte a Ana, que alza una ceja."""
from comun import *
from desc import esculpido
from desc.sets import taller
abrir()
M = taller.construir(TMP)
esculpido.traer('excel', pos=(-1.35, .2, 0), alto=5.3, brilla=True)
a = esculpido.traer('ana', pos=(.98, -2.0, 1.78), alto=2.12)
esculpido.gesto(a, [(.105, .690, .0, .034, (.085, .036)), (-.050, .740, .004, -.016, (.06, .035)), (-.012, .520, .010, .006, (.03, .03))])
taller.escritorio(M); taller.silla()
render.camara((.72, -6.3, 3.02), (.80, -2, 3.02), lente=62)
render.sol((.30, .85, -.55), fuerza=2.9); render.contraluz()
cerrar('toma2b', lambda im: letras.subtitulo(im, ['un poquito', 'de miedo.'], y=1490), foco=4.1, hondo=9, desfase=1.0, trazo=1.35, punto=13)
