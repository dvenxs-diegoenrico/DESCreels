"""Paso 1: cuadro fijo del Excel junto a Ana, en la oficina.
Uso: python3 guion1/paso1_personajes.py [escala] [todo|ella|cara]   (escala 0.5 = prueba rápida)"""
import sys, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from desc import render, tinta
from desc.personajes import excel, vendedora
from desc.sets import oficina

esc = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
cam = sys.argv[2] if len(sys.argv) > 2 else 'todo'
SAL = os.path.join(RAIZ, 'salidas/guion1')
TMP = os.path.join(RAIZ, 'salidas/_tmp')
os.makedirs(TMP, exist_ok=True)

render.nueva(int(1080 * esc), int(1920 * esc), muestras=32 if esc >= 1 else 16, ambiente=0.26)
M = oficina.construir(TMP)
E_ = excel.construir(TMP, pos=(-0.88, 0.75, 0), giro=0.16)
ANA = (0.80, -3.0, 0)
K = 1.22
oficina.silla((ANA[0], ANA[1] + 0.05, 0), giro=0.25, escala=K)
vendedora.construir(pos=ANA, giro=0.22, escala=K)
oficina.escritorio(M, pos=(ANA[0] + 0.55, ANA[1] - 0.74, 0), ancho=2.3, alto=0.97)
oficina.bote_basura((-0.78, -4.55, 0), escala=0.62)
excel.bolas(E_['papel'], [(-0.86, -4.55, 0.66), (-0.66, -4.62, 0.67), (-0.76, -4.45, 0.74), (-0.1, -3.9, 0.14)])
if cam == 'todo':
    render.camara((0.05, -7.4, 1.95), (0.0, 0, 1.45), lente=35)
elif cam == 'ella':
    render.camara((0.5, -6.3, 1.6), (ANA[0], ANA[1], 1.45), lente=50)
else:
    render.camara((-0.6, -5.5, 3.2), (-1.0, 0, 3.3), lente=50)
render.sol((0.42, 0.85, -0.50), fuerza=2.5)
render.luz_ventana()
p = render.render(os.path.join(TMP, 'paso1.exr'))
img = tinta.acabar(p, pose=0, calido=1.0, mancha=1.5, sombra=(0.58, 0.32, 0.46), luz_alta=0.38, luz_baja=0.19, pliegue=0.11, pleno=0.98)
nombre = 'paso1_excel_y_ana.png' if esc >= 1 and cam == 'todo' else 'prueba_%s.png' % cam
tinta.guardar(img, os.path.join(SAL if esc >= 1 and cam == 'todo' else TMP, nombre))
print('listo', nombre)
