"""Toma 3 (10-15 s). Comida familiar: el celular vibra, Don Carlos se resigna."""
from comun import *
from desc.sets import comedor
from desc.personajes import dueno
abrir()
comedor.construir(TMP)
dueno.construir(pos=(0, .65, 2.02), escala=.57, mirada=(0, -.62), cabeza=(.24, .06, .02))
render.camara((0, -7.0, 4.3), (0, 0, .70), lente=48)
render.sol((.35, .75, -.75), fuerza=2.8); render.contraluz()


def encima(im):
    letras.poner(im, ['BZZZ'], (870, 1050), 84, color=letras.NARANJA, giro=-15, sombra=letras.ROSA); letras.poner(im, ['BZZ'], (205, 1070), 66, color=letras.CREMA, giro=14, sombra=letras.ROSA)
    letras.subtitulo(im, ['la memoria de', 'una persona'], y=1500, tam=86)


cerrar('toma3', encima, foco=6.6, desfase=.8, trazo=1.2)
