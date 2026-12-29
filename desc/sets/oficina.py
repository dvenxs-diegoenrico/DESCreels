"""Oficina de fábrica: pared, piso y estantes con muestras."""
import math, random
from .. import geo
from ..mat import mat, CREMA, ROSA, NARANJA, AZUL, MORADO


def construir(pared='#FF9A1F', piso='#40245F', fondo_y=2.1):
    rnd = random.Random(2)
    geo.caja('piso', (30, 30, 0.2), (0, 0, -0.1), mat('piso', piso))
    geo.caja('pared', (30, 0.2, 14), (0, fondo_y + 0.1, 6.5), mat('pared', pared))
    geo.caja('zoclo', (30, 0.08, 0.26), (0, fondo_y - 0.03, 0.13), mat('zoclo', '#2B1747'))
    madera = mat('madera', '#B9743A')
    carton = mat('carton', '#D9A766')
    telas = [mat('tela_azul', AZUL), mat('tela_rosa', ROSA), mat('tela_crema', CREMA), mat('tela_morada', '#6A3FA0'),
             mat('tela_amarilla', '#FFD84A')]
    # dos tablas chuecas con muestras
    for j, (z, x0, x1, inc) in enumerate(((4.75, -3.1, -0.5, 0.025), (5.85, -2.9, 0.3, -0.02))):
        w = x1 - x0
        cx = (x0 + x1) / 2
        geo.caja('tabla', (w, 0.55, 0.07), (cx, fondo_y - 0.3, z), madera, rot=(0, inc, 0), bisel=0.01)
        for bx in (x0 + 0.3, x1 - 0.3):
            geo.caja('mensula', (0.06, 0.5, 0.34), (bx, fondo_y - 0.27, z - 0.2), mat('mensula%d' % j, '#2B1747'))
        x = x0 + 0.25
        i = 0
        while x < x1 - 0.3:
            tipo = (i + j) % 3
            if tipo == 0:       # rollos de tela parados
                r = rnd.uniform(0.11, 0.15)
                h = rnd.uniform(0.6, 0.85)
                geo.tubo('rollo', [(x + r, fondo_y - 0.3, z + 0.04), (x + r + rnd.uniform(-.05, .05), fondo_y - 0.3, z + 0.04 + h)], [r, r * 0.95],
                         telas[(i + 2 * j) % 5], lados=14, tapa=0.05)
                geo.tubo('carrete', [(x + r, fondo_y - 0.3, z + h), (x + r, fondo_y - 0.3, z + h + 0.1)], 0.035, carton, lados=8)
                x += 2 * r + 0.06
            elif tipo == 1:     # caja
                a, h = rnd.uniform(0.42, 0.6), rnd.uniform(0.3, 0.45)
                geo.caja('caja', (a, 0.42, h), (x + a / 2, fondo_y - 0.3, z + 0.035 + h / 2), carton, rot=(0, 0, rnd.uniform(-.12, .12)), bisel=0.012)
                geo.caja('etiqueta', (a * 0.45, 0.01, h * 0.35), (x + a / 2, fondo_y - 0.52, z + 0.035 + h / 2), mat('etq%d%d' % (i, j), CREMA))
                x += a + 0.08
            else:               # pila de prendas dobladas
                a = 0.5
                for k in range(rnd.randint(3, 5)):
                    geo.caja('prenda', (a + rnd.uniform(-.04, .04), 0.4, 0.085), (x + a / 2 + rnd.uniform(-.02, .02), fondo_y - 0.3, z + 0.08 + k * 0.088),
                             telas[(k + i) % 5], bisel=0.03, rot=(0, 0, rnd.uniform(-.08, .08)))
                x += a + 0.1
            i += 1
