import sys, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ)
from PIL import Image
from desc import render, tinta, letras
SAL, TMP, PAN = os.path.join(RAIZ, 'salidas/guion1'), os.path.join(RAIZ, 'salidas/_tmp'), os.path.join(RAIZ, 'guion1/pantalla')
os.makedirs(TMP, exist_ok=True)
ESC = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0


def abrir(**k):
    render.nueva(int(1080 * ESC), int(1920 * ESC), muestras=32 if ESC >= 1 else 12, **{'ambiente': .36, **k})


def cerrar(nombre, encima=None, **look):
    p = render.render(os.path.join(TMP, nombre + '.exr'))
    im = Image.fromarray(tinta.acabar(p, pose=0, **look))
    if encima: encima(im)
    f = os.path.join(SAL if ESC >= 1 else TMP, nombre + '.png'); im.save(f); print('listo', f)
