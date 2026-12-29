"""Toma 1 (0-4 s). Oficina: el Excel desplomado, Ana lo mira de reojo. Uso: python3 guion1/toma1.py [escala]"""
from comun import *
from desc import esculpido
from desc.sets import taller
abrir()
M = taller.construir(TMP)
esculpido.traer('excel', pos=(-1.0, .2, 0), alto=5.3, brilla=True)
esculpido.traer('ana', pos=(.98, -2.0, 1.78), alto=2.12)
taller.escritorio(M); taller.silla(); taller.basura()
render.camara((0, -10, 2.69), (0, 0, 2.69), lente=47)
render.sol((.30, .85, -.55), fuerza=2.9)
render.luz_ventana(pos=(-6.5, -4.0, 6.0), mira=(.2, -3.4, 0), fuerza=5200, cono=30); render.contraluz()
cerrar('toma1', lambda im: letras.subtitulo(im, ['un Excel', 'de precios.'], y=1490), foco=9.4, desfase=.8, trazo=1.15, pleno=1.25,
       rayos=((-.05, .02), .80, ((-.16, .07), (-.03, .10), (.12, .05)), 1.25))
