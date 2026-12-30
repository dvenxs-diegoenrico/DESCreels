"""Las cinco tomas como escenas que se pueden posar. Cada función arma la escena para una pose `q`
y devuelve (look, extra): los ajustes del acabado y datos para lo que se dibuja encima."""
import os, math, random
import numpy as np
from desc import render, esculpido, geo
from desc.mat import mat, ROSA, NARANJA, CREMA
from desc.sets import taller, comedor, playa
from desc.personajes import dueno
from desc.personajes.excel import textura
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP, PAN = os.path.join(RAIZ, 'salidas/_tmp'), os.path.join(RAIZ, 'guion1/pantalla')
RAYOS = ((-.05, .02), .80, ((-.16, .07), (-.03, .10), (.12, .05)), 1.25)
CEJA_ANA = [(.105, .690, .0, .034, (.085, .036)), (-.050, .740, .004, -.016, (.06, .035)), (-.012, .520, .010, .006, (.03, .03))]
k_ = lambda g, f: [(x, z, dx * f, dz * f, r) for x, z, dx, dz, r in g]


def t1(q):
    """Oficina. q: respiro 0/1, ceja 0..1"""
    M = taller.construir(TMP)
    e = esculpido.traer('excel', pos=(-1.0, .2, 0), alto=5.3, brilla=True)
    if q.get('respiro'):
        e.scale = (5.3 * 1.006, 5.3, 5.3 * .988)
        esculpido.gesto(e, [(.099, .760, 0, -.006, (.07, .03)), (.202, .735, 0, -.006, (.06, .03))])
    a = esculpido.traer('ana', pos=(.98, -2.0, 1.78), alto=2.12)
    if q.get('ceja'): esculpido.gesto(a, k_(CEJA_ANA, q['ceja']))
    taller.escritorio(M); taller.silla(); taller.basura()
    render.camara((0, -10, 2.69), (0, 0, 2.69), lente=47)
    render.sol((.30, .85, -.55), fuerza=2.9)
    render.luz_ventana(pos=(-6.5, -4.0, 6.0), mira=(.2, -3.4, 0), fuerza=5200, cono=30); render.contraluz()
    return dict(foco=9.4, desfase=.8, trazo=1.15, pleno=1.25, rayos=RAYOS), {}


def t2a(q):
    """Primer plano del Excel. q: fase cansado|toma|cof|fin, k 0..1 (vuelo de la celda)"""
    fase, k = q.get('fase', 'cof'), q.get('k', 1.0)
    taller.construir(TMP)
    e = esculpido.traer('excel', pos=(-1.0, .2, 0), alto=5.3, brilla=True)
    W = lambda x, y, z: (-1 + x * 5.3, .2 + y * 5.3, z * 5.3)
    TOS = [(.092, .827, 0, .022, (.09, .05)), (.205, .805, 0, .026, (.07, .05)), (.112, .625, .0, -.030, (.09, .045)), (.105, .672, 0, .012, (.07, .025))]
    if fase == 'toma':
        esculpido.gesto(e, k_(TOS, .6))
        geo.esfera('boca', 1, esc=(.13, .16, .10), pos=W(.108, -.205, .660), rot=(.1, .22, .1), mat=mat('boca', '#3A0F2E'), sub=4)
    elif fase == 'cof':
        esculpido.gesto(e, TOS)
        geo.esfera('boca', 1, esc=(.27, .16, .15), pos=W(.110, -.205, .650), rot=(.1, .22, .1), mat=mat('boca', '#3A0F2E'), sub=4)
        geo.esfera('lengua', 1, esc=(.15, .08, .06), pos=W(.114, -.226, .634), rot=(.1, .22, 0), mat=mat('lengua', '#C2406A'), sub=3)
    elif fase == 'fin':
        esculpido.gesto(e, [(.092, .827, 0, -.012, (.09, .05)), (.205, .805, 0, -.012, (.07, .05)), (.099, .752, 0, -.008, (.07, .03)), (.202, .728, 0, -.008, (.06, .03))])
    if fase in ('cof', 'fin'):
        cel_t = mat('celda_ref', tex=os.path.join(PAN, 'celda.png'), plano=.9); cel, br = mat('celda', '#FF1F96', brillo=.9), mat('celdab', CREMA)
        cae = .30 if fase == 'fin' else 0.
        p0, p1 = np.array((-.38, -1.5, 3.40)), np.array((.24, -2.5, 3.10 - cae)); p = p0 + (p1 - p0) * k + np.array((0, 0, .22 * math.sin(math.pi * k)))
        s = .30 + .70 * k
        geo.hoja('celda', .62 * s, .36 * s, cel_t, nx=6, ny=4, curva=.14, arruga=.006, pos=tuple(p), rot=(math.pi / 2 - .25, .20 + (1 - k) * .9, .10 - (1 - k) * 1.1 - cae * .5))
        rnd = random.Random(3)
        for i, (x, z, sz, g) in enumerate(((-.08, 3.30, .15, .4), (.10, 3.02, .11, -.5), (-.18, 2.86, .09, .9), (.02, 2.72, .10, 1.2))):       # migajas
            m = np.array((-.38, 3.40)) + (np.array((x, z)) - np.array((-.38, 3.40))) * (.25 + .75 * k) - np.array((0, cae * (1.5 + i * .4)))
            geo.hoja('miga', sz, sz * .7, br if i % 2 else cel, nx=2, ny=2, arruga=.02, semilla=i, pos=(m[0], -2.4 - i * .05, m[1]), rot=(math.pi / 2 + rnd.uniform(-.6, .6) + k * 2, g + k, .3))
    render.camara((-.22, -6.6, 3.62), (-.22, 0, 3.62), lente=54)
    render.sol((.30, .85, -.55), fuerza=2.9); render.contraluz()
    return dict(foco=5.2, desfase=.9, trazo=1.35, punto=13), {}


def t2b(q):
    """Ana. q: ceja 0..1"""
    M = taller.construir(TMP)
    esculpido.traer('excel', pos=(-1.35, .2, 0), alto=5.3, brilla=True)
    a = esculpido.traer('ana', pos=(.98, -2.0, 1.78), alto=2.12)
    if q.get('ceja'): esculpido.gesto(a, k_(CEJA_ANA, q['ceja']))
    taller.escritorio(M); taller.silla()
    render.camara((.72, -6.3, 3.02), (.80, -2, 3.02), lente=62)
    render.sol((.30, .85, -.55), fuerza=2.9); render.contraluz()
    return dict(foco=4.1, hondo=9, desfase=1.0, trazo=1.35, punto=13), {}


def t3(q):
    """Comida familiar. q: vib 0/1, carlos ve|suspira"""
    comedor.construir(TMP, vib=q.get('vib', 1))
    if q.get('carlos', 've') == 've':
        dueno.construir(pos=(0, .65, 2.02), escala=.57, mirada=(0, -.62), cabeza=(.24, .06, .02))
    else:
        dueno.construir(pos=(0, .65, 1.97), escala=.57, mirada=(0, -.9), cabeza=(.40, .02, -.05))
    render.camara((0, -7.0, 4.3), (0, 0, .70), lente=48)
    render.sol((.35, .75, -.75), fuerza=2.8); render.contraluz()
    return dict(foco=6.6, desfase=.8, trazo=1.2), {}


def t4(q):
    """Las hojas vuelan y se ordenan en el cotizador. q: tau (s), ui 0..4, sello 0|1 (recién puesto)|2"""
    from scipy.interpolate import PchipInterpolator as Pc
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as wc
    tau, ui, sello = q.get('tau', 3.0), q.get('ui', 4), q.get('sello', 2)
    M = taller.construir(TMP); taller.escritorio(M, x0=-3.2, x1=3.2, fr=-3.0, at=-1.2, alto=1.35)
    P = geo.vacio('pantalla', (.30, -2.2, 3.90), rot=(-.04, .015, -.10)); w, h = 2.06, 2.06 * 1.24
    geo.caja('marco', (w + .26, .20, h + .26), (0, .06, 0), mat('marco4', '#17131F'), padre=P, bisel=.09); geo.caja('orilla', (w + .10, .02, h + .10), (0, -.045, 0), mat('orilla4', '#3A3348'), padre=P, bisel=.004)
    geo.hoja('ui', w, h, mat('ui', tex=os.path.join(PAN, 'cotizador.png' if ui >= 4 else 'cotizador_%d.png' % ui), plano=1.), nx=1, ny=1, pos=(0, -.065, 0), rot=(math.pi / 2, 0, 0), padre=P)
    geo.caja('pie', (.5, .25, 1.2), (0, .2, -h / 2 - .55), mat('pie4', '#3A3348'), padre=P, bisel=.03); geo.caja('base', (1.5, .7, .09), (0, .05, -h / 2 - 1.18), mat('base4', '#17131F'), padre=P, bisel=.03)
    extra = {}
    if sello:
        S = geo.vacio('sello', (1.10, -2.62, 2.84), rot=(math.pi / 2, .24, 0 if sello == 2 else .2)); S.scale = (.74 * (1.32 if sello == 1 else 1),) * 3; n = 18
        geo.tubo('sello', [(0, 0, 0), (0, 0, .10)], [.48, .48], mat('sello', ROSA), lados=40, tapa=.01, padre=S, arruga=lambda t, a: 1 + .055 * math.cos(n * a / 2.0))
        geo.toro('aro', .37, .016, mat('aro4', CREMA, plano=1.), pos=(0, 0, .115), padre=S, seg=40, lados=6)
    rc, rb = textura(TMP); pap, cr = mat('hoja4', tex=rc, tex_brillo=rb), mat('reves', '#EADFC9'); nt = [mat('n4a', '#FFD23F'), mat('n4b', NARANJA)]
    cam = np.array([(.15, 1.55), (-.75, 1.50), (-1.22, 2.05), (-1.18, 3.1), (-1.12, 4.3), (-.80, 5.30), (.05, 5.66), (.80, 5.52)]); u = np.linspace(0, 1, len(cam)); fx, fz = Pc(u, cam[:, 0]), Pc(u, cam[:, 1])
    N = 46
    for i in range(N):
        r = random.Random(500 + i); t0 = (i / N + .16 * tau) % 1.0; t = t0 ** 1.35; g = (1 - t) ** .8      # abajo, amontonadas; arriba, ya derechas
        gx, gz, s0, u0, v0, ry, c0, a1, a2, a3 = r.gauss(0, .16), r.gauss(0, .12), r.random(), r.uniform(0, .7), r.uniform(0, .7), r.random(), r.uniform(-.4, .4), r.uniform(-.8, .8), r.uniform(-.7, .7), r.uniform(-.6, .6)
        x, z = float(fx(t)) + gx * (.35 + g), float(fz(t)) + gz * (.35 + g)
        s = (.34 + .30 * s0 + .14 * g) * min(1, (1 - t0) / .07, t0 / .05 + .15); y = -3.0 - .5 * ry if x < -.80 or z < 2.4 else -1.85
        giro = tau * (1.5 + a2) * g                                                                        # revolotean mientras suben
        geo.hoja('vuela', s * .78, s, nt[i % 2] if i % 9 == 4 else (cr if i % 7 == 3 else pap), nx=6, ny=7, curva=c0 * (.3 + g), arruga=.014 * g + .002, semilla=i, pos=(x, y, z),
                 rot=(math.pi / 2 + (a1 + math.sin(giro)) * (.25 + g) * .7, -.9 * (1 - t) + a2 * (.2 + g) + .5 * math.cos(giro) * g, a3 * (.2 + g)), uv=(u0, v0, u0 + .20, v0 + .26))
    render.camara((0, -10, 3.15), (0, 0, 3.15), lente=52)
    render.sol((.30, .85, -.55), fuerza=2.9); render.contraluz()
    if sello:
        bpy.context.view_layer.update(); p = wc(bpy.context.scene, bpy.context.scene.camera, S.matrix_world.translation); extra['sello'] = (p.x, 1 - p.y)
    return dict(foco=7.4, hondo=12, desfase=1.0, trazo=1.15, rayos=RAYOS), extra


def t5(q):
    """Playa. q: respiro 0/1"""
    playa.construir(TMP); sl = playa.silla(-.12, -1.0); sl.scale = (.80,) * 3; ct = playa.coctel(1.0, -1.5); ct.scale = (.86,) * 3
    H, X, Y, Z = 1.82, -.13, -1.22, .30
    b = q.get('respiro', 0) * .012
    e = esculpido.traer('excel', pos=(X, Y, Z), alto=H, brilla=True); e.scale = (H, H, H * (1 + b)); Hz = H * (1 + b)
    esculpido.gesto(e, [(.052, .661, -.008, .030, (.05, .034)), (.158, .632, .012, .040, (.05, .040)), (.104, .668, 0, -.026, (.05, .030))])      # sonrisa
    W = lambda x, y, z: (X + x * H, Y + y * H, Z + z * Hz)
    n, r = mat('lentes', '#17131F'), mat('reflejo', '#FF4FA8', plano=1., una_pieza=True)
    for (x, y, z, a) in ((.090, -.285, .752, .086), (.200, -.250, .728, .072)):
        c = geo.vacio('lente', W(x, y, z), rot=(0, .24, .28)); geo.esfera('mica', 1, esc=(a * H * .86, .05, a * H * .62), mat=n, padre=c, sub=4, f=lambda v: type(v)((v.x, v.y, min(v.z, .085))))
        geo.caja('brillo', (.035, .01, .11), (-.05, -.055, .0), r, rot=(0, .6, 0), padre=c); geo.caja('brillo', (.016, .01, .09), (.01, -.055, .0), r, rot=(0, .6, 0), padre=c)
    geo.tubo('puente', [W(.13, -.30, .752), W(.155, -.30, .748), W(.178, -.285, .735)], .022, n, lados=6); geo.tubo('varilla', [W(.02, -.27, .772), W(-.03, -.17, .782)], .022, n, lados=6)
    render.camara((.08, -8.5, 1.42), (.08, 0, 1.42), lente=50)
    render.sol((.45, .75, -.55), fuerza=2.7); render.contraluz(direccion=(-.35, -.8, -.35), fuerza=4.5)
    return dict(foco=7.0, hondo=16, desfase=.7, trazo=1.2, contra_color=(1.0, .78, .42), ambiente=.42), {}


TOMAS = dict(t1=t1, t2a=t2a, t2b=t2b, t3=t3, t4=t4, t5=t5)
