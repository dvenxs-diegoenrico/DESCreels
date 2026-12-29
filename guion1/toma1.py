"""Toma 1: oficina. El Excel desplomado y Ana al teléfono. Uso: python3 guion1/toma1.py [escala]"""
import sys, os, math
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from desc import render, tinta, esculpido
from desc.sets import taller
esc = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
SAL, TMP = os.path.join(RAIZ, 'salidas/guion1'), os.path.join(RAIZ, 'salidas/_tmp')
os.makedirs(TMP, exist_ok=True)
render.nueva(int(1080 * esc), int(1920 * esc), muestras=32 if esc >= 1 else 12, ambiente=0.36)
M = taller.construir(TMP)
esculpido.traer('excel', pos=(-1.0, 0.2, 0), alto=5.3, brilla=True)
esculpido.traer('ana', pos=(0.98, -2.0, 1.78), alto=2.12)
taller.escritorio(M)
taller.silla()
taller.basura()
ang = math.radians(float(sys.argv[2])) if len(sys.argv) > 2 else 0.0        # giro de cámara, para pruebas
render.camara((10 * math.sin(ang), -10 * math.cos(ang), 2.69), (0, 0, 2.69), lente=47)
render.sol((0.30, 0.85, -0.55), fuerza=2.9)
render.luz_ventana(pos=(-6.5, -4.0, 6.0), mira=(0.2, -3.4, 0.0), fuerza=5200, cono=30)
render.contraluz()
p = render.render(os.path.join(TMP, 'toma1_%g.exr' % math.degrees(ang)))
f = os.path.join(SAL if esc >= 1 else TMP, 'toma1_%g.png' % math.degrees(ang))
tinta.guardar(tinta.acabar(p, pose=0, foco=9.4, desfase=0.8, trazo=1.15, pleno=1.25,
                           rayos=((-0.05, 0.02), 0.80, ((-0.16, .07), (-0.03, .10), (0.12, .05)), 1.25)), f); print('listo', f)
