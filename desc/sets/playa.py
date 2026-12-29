"""Playa al atardecer: cielo pintado, sol, mar, arena, palmera y silla de playa."""
import math, random, os, numpy as np
from PIL import Image, ImageDraw
from .. import geo
from ..mat import mat, ROSA, NARANJA, CREMA


def _cielo(d):
    r = os.path.join(d, 'cielo.png'); W, H = 1100, 1500; im = Image.new('RGB', (W, H)); g = ImageDraw.Draw(im); rn = random.Random(3)
    cs = ('#3A1C6E', '#5B2386', '#8E2A92', '#C22F8C', '#EC4678', '#FF6D5A', '#FF9340', '#FFB53C', '#FFD45A')
    lim = (0, 170, 330, 480, 620, 760, 890, 1010, 1120)
    for c, y in zip(cs, lim):
        pts = [(0, H), (0, y)] + [(x, y + 16 * math.sin(x / 90 + y) + rn.uniform(-5, 5)) for x in range(0, W + 1, 40)] + [(W, y), (W, H)]; g.polygon(pts, fill=c)
    g.ellipse((390, 700, 990, 1300), fill='#FFE48A'); g.ellipse((440, 750, 940, 1250), fill='#FFF4C2')
    for (x, y, w, c) in ((120, 560, 330, '#FF86A0'), (820, 470, 300, '#E0559B'), (240, 880, 300, '#FFC08A'), (900, 960, 260, '#FFD9A0')):
        for k in range(5): g.ellipse((x - w / 2 + k * w / 6, y - 26 - 14 * math.sin(k * 1.3 + x), x - w / 2 + k * w / 6 + w / 2.6, y + 30), fill=c)
    im.save(r); return r


def _mar(d):
    r = os.path.join(d, 'mar.png'); W, H = 1000, 700; im = Image.new('RGB', (W, H), '#1C8C93'); g = ImageDraw.Draw(im); rn = random.Random(5)
    for y in range(0, H, 14):
        t = y / H; c = ('#157680', '#1C8C93', '#2BA7A0')[int(3 * (1 - t) * .99) if False else rn.randrange(3)]
        g.rectangle((0, y, W, y + 14), fill=c)
    for _ in range(420):
        y = rn.uniform(0, H); x = rn.gauss(620, 260) if rn.random() < .7 else rn.uniform(0, W); w = rn.uniform(20, 110) * (.5 + (y / H)); d_ = abs(x - 620)
        g.rounded_rectangle((x - w / 2, y, x + w / 2, y + 6), 3, fill='#FFE9A0' if d_ < 170 else ('#FF9A6A' if d_ < 320 else '#5CC7B8'))
    im.save(r); return r


def construir(tex):
    rnd = random.Random(9)
    geo.hoja('cielo', 22, 30, mat('cielo5', tex=_cielo(tex), plano=1.), nx=1, ny=1, pos=(0, 14, 9.6), rot=(math.pi / 2, 0, 0)).visible_shadow = False
    geo.hoja('mar', 40, 12.5, mat('mar', tex=_mar(tex), plano=.75), nx=1, ny=1, pos=(-3, 7.6, -.06)).visible_shadow = False
    esp = mat('espuma', '#FFF3DC', una_pieza=True)
    for k, y in enumerate((1.6, 2.15)):
        geo.tubo('ola', [(x, y + .16 * math.sin(x * 1.5 + k * 2) + .05 * math.sin(4 * x), -.02) for x in np.linspace(-7, 7, 22)], .07 - .02 * k, esp, lados=8, plano=.5)
    ar, a2 = mat('arena', '#F6C27A'), mat('arena2', '#E5A25C', una_pieza=True)
    geo.hoja('arena', 40, 14, ar, nx=70, ny=30, arruga=.018, suave=True, semilla=2, pos=(0, -5.4, -.02))
    # palmera
    D = -.28; antes = set(__import__('bpy').data.objects)
    tr, h1, h2 = mat('tronco', '#8A4B2E'), mat('pal1', '#1F6E52'), mat('pal2', '#3E9A55')
    q = [(-2.75, .6, 0), (-2.65, .6, 1.8), (-2.30, .6, 3.6), (-1.75, .6, 5.1)]; geo.tubo('tronco', q, [.24, .18, .15, .13], tr, lados=12, arruga=lambda t, a: 1 + .10 * (math.sin(t * 95) > .2))
    for i, a in enumerate((-2.9, -2.3, -1.2, -.3, .35, .9, 2.4, 3.0)):
        L = 1.9 + .3 * (i % 3); p = [(-1.75 + math.cos(a) * L * u, .55 - .12 * (i % 3), 5.15 + math.sin(a) * L * .5 * u + .55 * math.sin(math.pi * u * .55) - 1.0 * u * u) for u in (0, .3, .6, 1)]
        geo.tubo('nervio', p, [.05, .04, .03, .01], h1, lados=6)
        for k in range(11):
            u = .12 + .08 * k; x = -1.75 + math.cos(a) * L * u; z = 5.15 + math.sin(a) * L * .5 * u + .55 * math.sin(math.pi * u * .55) - 1.0 * u * u
            geo.esfera('foliolo', 1, esc=(.075, .02, .36 * (1.1 - .6 * abs(u - .45))), pos=(x + .05 * math.cos(a), .52 - .12 * (i % 3), z - .24), rot=(0, .5 * math.cos(a), 0), mat=h1 if (k + i) % 2 else h2, sub=2)
    for dx in (-.16, .12): geo.esfera('coco', .16, pos=(-1.75 + dx, .35, 5.0), mat=mat('coco', '#5A2F1E'), sub=3)
    for o in set(__import__('bpy').data.objects) - antes: o.location.x += D


def silla(x=0, y=0):
    r = geo.vacio('sillaplaya', (x, y, 0), rot=(0, 0, .12)); m = mat('palo', '#F4E6C8'); te = [mat('lona%d' % i, c) for i, c in enumerate((ROSA, '#FFF3DC', NARANJA, '#FFF3DC'))]
    for s in (-1, 1):
        geo.tubo('larguero', [(s * .86, -.75, .03), (s * .86, .75, 2.35)], .055, m, lados=8, padre=r); geo.tubo('pata', [(s * .86, .95, .03), (s * .86, -.55, .72)], .055, m, lados=8, padre=r)
        geo.tubo('brazo', [(s * .92, -.62, .95), (s * .92, .20, .98)], .06, m, lados=8, padre=r, plano=.6)
    geo.tubo('trav', [(-.86, .75, 2.33), (.86, .75, 2.33)], .055, m, lados=8, padre=r)
    for i in range(12):
        x0 = -.78 + i * .142; geo.tubo('lona', [(x0, -.62, .42), (x0, .06, .52), (x0, .30, 1.15), (x0, .72, 2.28)], .072, te[i % 4], lados=6, plano=.35, padre=r, tapa=.1)
    return r


def coctel(x, y):
    r = geo.vacio('coctel', (x, y, 0)); mt = mat('mesita', '#C9763E'); geo.tubo('mesa', [(0, 0, .72), (0, 0, .78)], [.42] * 2, mt, lados=26, padre=r, tapa=.01)
    for a in (0, 2.1, 4.2): geo.tubo('pm', [(.12 * math.cos(a), .12 * math.sin(a), .72), (.32 * math.cos(a), .32 * math.sin(a), 0)], .035, mt, lados=6, padre=r)
    geo.tubo('vaso', [(0, 0, .78), (0, 0, 1.26)], [.11, .19], mat('trago', '#FF7A2E'), lados=20, padre=r, tapa=.01); geo.tubo('capa', [(0, 0, 1.05), (0, 0, 1.262)], [.158, .192], mat('trago2', '#FFC93E'), lados=20, padre=r, tapa=.01)
    geo.tubo('popote', [(.02, 0, 1.1), (.12, 0, 1.62), (.26, 0, 1.70)], .022, mat('popote', ROSA), lados=6, padre=r)
    geo.tubo('palito', [(-.05, 0, 1.1), (-.17, 0, 1.68)], .012, mat('palo2', CREMA), lados=5, padre=r); geo.tubo('sombrilla', [(-.13, 0, 1.55), (-.18, 0, 1.76)], [.27, .01], mat('sombrilla', '#E4007C'), lados=12, padre=r, tapa=.02, pasos=1)
    geo.esfera('limon', 1, esc=(.10, .03, .10), pos=(.18, -.05, 1.27), mat=mat('limon', '#B7D43C'), padre=r, sub=3)
    return r
