"""Subtítulos quemados y onomatopeyas, con tinta, desfase rosa y pulso a mano."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FT = os.path.join(RAIZ, 'marca/fonts/Archivo-ExpandedExtraBold.ttf')
CREMA, NEGRO, ROSA, NARANJA = '#F5F2EC', '#0A0A0A', '#E4007C', '#FF8A00'


def _bloque(lineas, tam, color, borde, sombra, inter=1.06, izq=False):
    """lineas: textos, o listas de (texto, color)."""
    f = ImageFont.truetype(FT, tam); L = [[(l, color)] if isinstance(l, str) else l for l in lineas]
    an = [sum(f.getlength(t) for t, _ in l) for l in L]; m = borde * 2 + 30; W, H = int(max(an)) + 2 * m, int(tam * inter * len(L)) + 2 * m
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for paso_ in (0, 1, 2):
        for i, l in enumerate(L):
            x, y = m if izq else (W - an[i]) / 2, m + i * tam * inter
            for t, c in l:
                if paso_ == 0 and sombra: d.text((x + tam * .07, y + tam * .07), t, font=f, fill=sombra, stroke_width=borde, stroke_fill=sombra)
                if paso_ == 1 and borde: d.text((x, y), t, font=f, fill=NEGRO, stroke_width=borde, stroke_fill=NEGRO)
                if paso_ == 2: d.text((x, y), t, font=f, fill=c)
                x += f.getlength(t)
    return im


def _pulso(im, pose, amp=2.2):
    """orilla temblorosa, distinta en cada pose"""
    from scipy.ndimage import map_coordinates as mc, zoom
    a = np.asarray(im, np.float32); r = np.random.default_rng(900 + pose); h, w = a.shape[:2]
    g = [zoom(r.normal(0, 1, (h // 26 + 2, w // 26 + 2)), (h / (h // 26 + 2), w / (w // 26 + 2)), order=3)[:h, :w] * amp for _ in (0, 1)]
    y, x = np.mgrid[0:h, 0:w]; a[..., :3] *= a[..., 3:] / 255
    o = np.stack([mc(a[..., k], [y + g[0], x + g[1]], order=1) for k in range(4)], -1); o[..., :3] /= np.maximum(o[..., 3:], 1) / 255
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8), 'RGBA')


def poner(im, lineas, centro, tam=100, color=CREMA, giro=0, borde=None, sombra=ROSA, pose=0):
    """im: imagen de cualquier tamaño; centro y tam se dan para 1080 de ancho."""
    k = im.width / 1080; b = _bloque(lineas, tam, color, int(tam * .13) if borde is None else borde, sombra)
    b = _pulso(b, pose).rotate(giro, Image.BICUBIC, expand=True)
    if k != 1: b = b.resize((int(b.width * k), int(b.height * k)), Image.LANCZOS)
    im.paste(b, (int(centro[0] * k - b.width / 2), int(centro[1] * k - b.height / 2)), b); return im


def subtitulo(im, lineas, pose=0, y=1440, tam=104):
    return poner(im, lineas, (540, y), tam, giro=1.2, pose=pose)
