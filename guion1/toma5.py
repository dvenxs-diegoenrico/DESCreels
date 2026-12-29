"""Toma 5 (20-25 s). Playa: el Excel, ya chiquito, jubilado. Cierre con COTIZADOR y logo."""
from comun import *
import math
from desc import esculpido, geo
from desc.mat import mat, ROSA
from desc.sets import playa
abrir(ambiente=.42)
playa.construir(TMP); sl = playa.silla(-.12, -1.0); sl.scale = (.80,) * 3; ct = playa.coctel(1.0, -1.5); ct.scale = (.86,) * 3
H, X, Y, Z = 1.82, -.13, -1.22, .30
e = esculpido.traer('excel', pos=(X, Y, Z), alto=H, brilla=True)
esculpido.gesto(e, [(.052, .661, -.008, .030, (.05, .034)), (.158, .632, .012, .040, (.05, .040)), (.104, .668, 0, -.026, (.05, .030))])      # sonrisa
W = lambda x, y, z: (X + x * H, Y + y * H, Z + z * H)
n, r = mat('lentes', '#17131F'), mat('reflejo', '#FF4FA8', plano=1., una_pieza=True)
for (x, y, z, a) in ((.090, -.285, .752, .086), (.200, -.250, .728, .072)):
    c = geo.vacio('lente', W(x, y, z), rot=(0, .24, .28)); geo.esfera('mica', 1, esc=(a * H * .86, .05, a * H * .62), mat=n, padre=c, sub=4, f=lambda v: type(v)((v.x, v.y, min(v.z, .085)))); geo.caja('brillo', (.035, .01, .11), (-.05, -.055, .0), r, rot=(0, .6, 0), padre=c); geo.caja('brillo', (.016, .01, .09), (.01, -.055, .0), r, rot=(0, .6, 0), padre=c)
geo.tubo('puente', [W(.13, -.30, .752), W(.155, -.30, .748), W(.178, -.285, .735)], .022, n, lados=6); geo.tubo('varilla', [W(.02, -.27, .772), W(-.03, -.17, .782)], .022, n, lados=6)
render.camara((.08, -8.5, 1.42), (.08, 0, 1.42), lente=50)
render.sol((.45, .75, -.55), fuerza=2.7); render.contraluz(direccion=(-.35, -.8, -.35), fuerza=4.5)


def encima(im):
    letras.poner(im, ['Si cotizar', 'te quita el día,'], (540, 345), 76, giro=0, sombra=letras.ROSA)
    letras.poner(im, [[('escribe', letras.CREMA)], [('COTIZADOR', '#FF2C97')]], (540, 560), 118, giro=-2, sombra=letras.NEGRO)
    lg = Image.open(os.path.join(PAN, 'logo-black.png')).convert('RGBA'); w = int(440 * im.width / 1080); lg = lg.resize((w, int(w * lg.height / lg.width)), Image.LANCZOS)
    im.paste(lg, ((im.width - w) // 2, int(1545 * im.width / 1080 - lg.height / 2)), lg)


cerrar('toma5', encima, foco=7.0, hondo=16, desfase=.7, trazo=1.2, contra_color=(1.0, .78, .42))
