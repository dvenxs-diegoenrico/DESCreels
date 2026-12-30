"""Animación completa de "El Excel", 25 s a 24 fps, personajes en doses (12 poses por segundo) y cámara en unos.
  python3 guion1/borrador.py poses N i [escala]   rinde las poses i de cada N (para repartir en procesos)
  python3 guion1/borrador.py video [escala] [A|B] junta cuadros, texto y voz
escala 0.5 = borrador 540x960."""
import sys, os, json, math, hashlib, subprocess, random
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ); sys.path.insert(0, os.path.join(RAIZ, 'guion1'))
from PIL import Image
FPS, DUR = 24, 25.0
NP = int(DUR * 12)
VOZ = json.load(open(os.path.join(RAIZ, 'guion1/voz/tiempos.json')))
paso = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))


def pose(p):
    """qué se ve en la pose p (1/12 s): (toma, q)"""
    t = p / 12
    if t < 4: return 't1', dict(respiro=int(t / .75) % 2, ceja=.7 if t >= 2.6 else 0)
    if t < 7:
        u = t - 4
        if u < .9: return 't2a', dict(fase='cansado')
        if u < 1.25: return 't2a', dict(fase='toma')
        if u < 2.2: return 't2a', dict(fase='cof', k=round(min(1, .34 + (u - 1.25) / .5), 2))
        return 't2a', dict(fase='fin', k=1.0)
    if t < 10: return 't2b', dict(ceja=0 if t - 7 < .9 else (1.25 if t - 7 < 1.07 else 1.0))
    if t < 15: return 't3', dict(vib=p % 2 if (t - 10 < 3.6 and int((t - 10) / .9) % 2 == 0) or t - 10 < .9 else 0, carlos='ve' if t - 10 < 3.4 else 'suspira')
    if t < 20:
        u = t - 15
        return 't4', dict(tau=round(u, 3), ui=0 if u < .9 else 1 if u < 1.6 else 2 if u < 2.3 else 3 if u < 3.2 else 4, sello=0 if u < 3.6 else 1 if u < 3.77 else 2)
    return 't5', dict(respiro=int((t - 20) / 1.0) % 2)


def camara2d(f):
    """encuadre en unos: (zoom, cx, cy) sobre el cuadro rendido"""
    t = f / FPS; r = random.Random(f)
    if t < 4: return 1.0 + .10 * t / 4, .5, .44
    if t < 7:
        u = t - 4; s = 1.0 + .04 * u / 3; tiembla = .012 * (1 - (u - 1.25) / .5) if 1.25 <= u < 1.75 else 0
        return s + (.05 if 1.25 <= u < 1.4 else 0), .5 + r.uniform(-1, 1) * tiembla, .5 + r.uniform(-1, 1) * tiembla
    if t < 10: u = t - 7; return 1.04 + .05 * u / 3 + (.05 if .9 <= u < 1.0 else 0), .5, .47
    if t < 15: u = t - 10; k = paso(1.5, 2.5, u); return 1.75 - .75 * k, .5, .72 - .22 * k
    if t < 20: u = t - 15; return 1.10 - .10 * paso(0, 1.2, u) + (.03 if 3.6 <= u < 3.72 else 0), .5, .5
    return 1.07 - .07 * (t - 20) / 5, .5, .52


SUB = [  # trozos de subtítulo por frase de la voz
    [['Toda empresa', 'tiene'], ['un Excel', 'de precios.']],
    [['Lo hizo alguien'], ['que ya no', 'trabaja ahí.'], ['Nadie', 'lo entiende.']],
    [['Y todos', 'le tienen'], ['un poquito', 'de miedo.']],
    [['De ese archivo,'], ['y de la memoria', 'de una persona,'], ['depende cada', 'cotización'], ['que mandas.']],
    [['Nosotros', 'lo convertimos'], ['en un cotizador:'], ['tu catálogo,', 'tus reglas,'], ['el precio', 'en segundos.']],
    [['El Excel se', 'puede jubilar.'], ['Ya hizo', 'suficiente.']], []]


def subtitulo(t):
    for seg, trozos in zip(VOZ, SUB):
        if not trozos or not (seg['ini'] - .05 <= t < seg['fin'] + .25): continue
        pesos = [len(' '.join(x)) + 4 for x in trozos]; a = seg['ini']
        for x, w in zip(trozos, pesos):
            b = a + (seg['fin'] - seg['ini']) * w / sum(pesos)
            if t < b or x is trozos[-1]: return x, t - a
            a = b
    return None, 0


def encima(im, f):
    from desc import letras
    t = f / FPS; p = f // 2; k = im.width / 1080
    if 5.25 <= t < 6.3: letras.poner(im, ['¡COF!'], (745, 950), 118 * (1.25 if t < 5.34 else 1), color=letras.ROSA, giro=-13 + (4 if t < 5.34 else 0), sombra=letras.NARANJA, pose=p)
    if 10 <= t < 13.6 and pose(p)[1].get('vib'):
        g = t < 11.6
        letras.poner(im, ['BZZZ'], (850, 900) if g else (870, 1050), 110 if g else 84, color=letras.NARANJA, giro=-15, sombra=letras.ROSA, pose=p); letras.poner(im, ['BZZ'], (215, 1010) if g else (205, 1070), 84 if g else 66, giro=14, sombra=letras.ROSA, pose=p)
    if 18.6 <= t < 20:
        ex = json.load(open(os.path.join(BD, 'p%03d.json' % p))).get('sello')
        if ex:
            z, cx, cy = camara2d(f); x, y = (ex[0] - cx) * z + .5, (ex[1] - cy) * z + .5
            letras.poner(im, ['2 s'], (x * 1080, y * 1920), 76 * (1.3 if t < 18.77 else 1), color='#FFFFFF', giro=-13, borde=0, sombra=None, pose=p)
    if t >= 22.6:
        letras.poner(im, ['Si cotizar', 'te quita el día,'], (540, 345), 76, giro=0, sombra=letras.ROSA, pose=p)
        if t >= 23.5: letras.poner(im, [[('escribe', letras.CREMA)], [('COTIZADOR', '#FF2C97')]], (540, 560), 118 * (1.18 if t < 23.6 else 1), giro=-2, sombra=letras.NEGRO, pose=p)
        lg = Image.open(os.path.join(RAIZ, 'guion1/pantalla/logo-black.png')).convert('RGBA'); w = int(440 * k); lg = lg.resize((w, int(w * lg.height / lg.width)), Image.LANCZOS)
        im.paste(lg, ((im.width - w) // 2, int(1545 * k - lg.height / 2)), lg)
    s, edad = subtitulo(t)
    if s: letras.subtitulo(im, s, pose=p, y=1490 - (14 if edad < .084 else 0), tam=104 if max(map(len, s)) < 13 else 90)


ESC = 1.0
BD = os.path.join(RAIZ, 'salidas/_tmp/b')


def poses(n, i):
    from desc import render, tinta
    import escenas
    os.makedirs(BD, exist_ok=True)
    grupos = {}
    for p in range(NP):
        grupos.setdefault(json.dumps(pose(p), sort_keys=True), []).append(p)
    for j, (clave, ps) in enumerate(sorted(grupos.items())):
        if j % n != i or all(os.path.exists(os.path.join(BD, 'p%03d.png' % p)) for p in ps): continue
        toma, q = json.loads(clave)
        render.nueva(int(1080 * ESC), int(1920 * ESC), muestras=32 if ESC >= 1 else 10, ambiente=.42 if toma == 't5' else .36)
        look, extra = escenas.TOMAS[toma](q); look.pop('ambiente', None)
        exr = os.path.join(BD, 'r%d.exr' % i); pas = render.render(exr)
        for p in ps:                                   # mismo dibujo, otro pulso de tinta en cada pose
            Image.fromarray(tinta.acabar(pas, pose=p, **look)).save(os.path.join(BD, 'p%03d.png' % p)); json.dump(extra, open(os.path.join(BD, 'p%03d.json' % p), 'w'))
        os.remove(exr); print('pose', toma, q, len(ps), flush=True)


def video(voz):
    W, H = int(1080 * ESC), int(1920 * ESC); C = os.path.join(BD, 'cuadros'); os.makedirs(C, exist_ok=True)
    for f in range(int(DUR * FPS)):
        im = Image.open(os.path.join(BD, 'p%03d.png' % (f // 2))).convert('RGB'); z, cx, cy = camara2d(f)
        w, h = W / z, H / z; x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h / 2, 0), H - h)
        im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)); encima(im, f); im.save(os.path.join(C, '%04d.png' % f))
    for v in voz:
        sal = os.path.join(RAIZ, 'salidas/guion1', 'excel_%s_%s.mp4' % ('borrador' if ESC < 1 else 'final', 'sin_voz' if v == 'mudo' else 'voz' + v))
        audio = [] if v == 'mudo' else ['-i', os.path.join(RAIZ, 'guion1/voz/voz_%s.wav' % v)]
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', os.path.join(C, '%04d.png')] + audio + ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20' if ESC < 1 else '16', '-preset', 'slow']
                       + ([] if v == 'mudo' else ['-c:a', 'aac', '-b:a', '160k']) + ['-t', str(DUR), '-movflags', '+faststart', sal]); print('listo', sal)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'poses': ESC = float(a[3]) if len(a) > 3 else 1.0; BD += '_%g' % ESC; poses(int(a[1]), int(a[2]))
    else: ESC = float(a[1]) if len(a) > 1 else 1.0; BD += '_%g' % ESC; video(a[2:] or ['A', 'B'])
