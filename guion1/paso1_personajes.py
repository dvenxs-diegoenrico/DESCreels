"""Paso 1: cuadro fijo de la criatura de Excel junto a la vendedora.
Uso: python3 guion1/paso1_personajes.py [escala]   (escala 0.5 = prueba rápida)"""
import sys, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from desc import render, tinta
from desc.personajes import excel, vendedora
from desc.sets import oficina

esc = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
SAL = os.path.join(RAIZ, 'salidas/guion1')
TMP = os.path.join(RAIZ, 'salidas/_tmp')
os.makedirs(TMP, exist_ok=True)

render.nueva(int(1080 * esc), int(1920 * esc), muestras=32 if esc >= 1 else 16)
oficina.construir()
E_ = excel.construir(TMP, pos=(0.75, 0.25, 0))
excel.hojas_sueltas(E_['materiales']['papel'], [(0.6, -2.4, 0.4), (2.3, -1.9, -0.5), (1.3, -3.2, 0.15), (-2.3, -1.0, -0.9)])
vendedora.construir(pos=(-0.28, -4.4, 0), giro=-0.32, ceja_alta=1.0, parpado=0.15)
cam = sys.argv[2] if len(sys.argv) > 2 else 'todo'
if cam == 'todo':
    render.camara((0.45, -9.0, 2.0), (0.45, 0, 1.9), lente=35)
elif cam == 'ella':
    render.camara((-0.5, -7.6, 1.5), (-0.62, -4.4, 1.3), lente=60)
else:
    render.camara((0.9, -6.0, 2.7), (0.95, 0, 2.6), lente=50)
render.sol((0.55, 0.75, -1.0), fuerza=3.3)
p = render.render(os.path.join(TMP, 'paso1.exr'))
img = tinta.acabar(p, pose=0)
nombre = 'paso1_criatura_y_vendedora.png' if esc >= 1 else 'prueba_%s.png' % cam
tinta.guardar(img, os.path.join(SAL if esc >= 1 else TMP, nombre))
print('listo', nombre)
