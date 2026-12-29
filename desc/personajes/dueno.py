"""Don Carlos, el dueño: 58 años, bigote gris, camisa arremangada, lentes colgando. Amable y cansado.
Unidades: la cabeza va de z=-1 a 1. De frente a -Y. La mesa toca los antebrazos en z=-3.5."""
import numpy as np
from .. import geo
from ..sdf import pieza, elip, tubo, smin, smax, paso, mat_pintado
from ..mat import mat, tinta, rgb

PIEL, PELO, CAMISA = '#D98A55', '#A9A3A8', '#2F6FA8'
A = lambda P: np.concatenate([np.abs(P[..., :1]), P[..., 1:]], -1)
OJO = np.array((.33, -.63, .07)); RO = .215


def _cabeza(P):
    Q = A(P); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    d = smin(elip(P, (0, .08, .30), (.80, .88, .78)), elip(P, (0, -.10, -.42), (.68, .66, .60)), .35)
    d = smin(d, elip(Q, (.43, -.52, -.30), (.29, .24, .25)), .16)                       # cachetes
    d = smin(d, elip(Q, (.33, -.72, .33), (.32, .14, .10)), .12)                        # arco de la ceja
    d = smin(d, elip(P, (0, -.62, -.80), (.26, .20, .16)), .12)                         # barbilla
    d = smax(d, -(np.sqrt(((Q - OJO) ** 2).sum(-1)) - RO - .012), .035)                 # cuenca
    r = np.sqrt(((Q - OJO) ** 2).sum(-1)); casc = np.abs(r - RO - .022) - .026
    arr = smax(casc, (OJO[2] + .035 - .26 * (x - OJO[0])) - z, .02)                     # párpado de arriba, caído hacia afuera
    aba = smax(casc, z - (OJO[2] - .115 + .04 * (x - OJO[0])), .02)
    d = smin(smin(d, arr, .035), aba, .035)
    d = smin(d, elip(Q, (.35, -.80, -.17), (.19, .075, .055)), .05)                     # ojeras
    n = tubo(P, ((0, -.78, .26), (0, -.92, .06), (0, -1.06, -.14)), (.095, .11, .16))
    n = smin(n, elip(P, (0, -1.08, -.17), (.215, .20, .185)), .06); n = smin(n, elip(Q, (.18, -.96, -.21), (.12, .13, .105)), .06)
    d = smin(d, n, .09)
    d = d + .035 * np.exp(-(tubo(Q, ((.24, -.93, -.10), (.44, -.80, -.30), (.52, -.66, -.55)), (0, 0)) / .035) ** 2)      # surcos
    for i, zk in enumerate((.56, .68, .79)):                                            # arrugas de la frente
        d = d + .020 * np.exp(-((z - zk - .05 * np.cos(4 * x) + .02 * i) / .017) ** 2) * paso(.52, .30, x) * (y < 0)
    for a in (.10, -.02, -.14):                                                         # patas de gallo
        d = d + .014 * np.exp(-(tubo(Q, ((.56, -.58, OJO[2] + a * .5), (.70, -.42, OJO[2] + a * 1.6)), (0, 0)) / .016) ** 2)
    o = smax(elip(Q, (.82, .06, .02), (.13, .20, .27)), -elip(Q, (.93, -.03, .04), (.08, .12, .17)), .04)
    d = smin(d, o, .05)
    return smin(d, tubo(P, ((0, .12, -.7), (0, .22, -1.7)), (.44, .50)), .12)


def _pinta_piel(V, N, C):
    x = np.abs(V[:, 0]); y, z = V[:, 1], V[:, 2]
    m = lambda c, r, k: (k * np.exp(-((((np.c_[x, y, z] - np.array(c)) / np.array(r)) ** 2).sum(1))))[:, None]
    rojo, som, luz = np.array(rgb('#C9502F')), np.array(rgb('#8A4236')), np.array(rgb('#F5B57C'))
    for c, r, k, t in (((.46, -.68, -.28), (.24, .4, .20), .55, rojo), ((0, -1.15, -.18), (.24, .3, .18), .60, rojo), ((.88, .05, .02), (.2, .3, .3), .45, rojo),
                       ((.35, -.86, -.15), (.22, .2, .08), .50, som), ((.33, -.7, .20), (.26, .3, .08), .35, som), ((0, .1, -1.15), (.8, .8, .30), .45, som),
                       ((0, -.8, .66), (.42, .5, .20), .35, luz), ((.40, -.8, .30), (.2, .3, .06), .3, luz), ((0, -1.2, .02), (.07, .3, .22), .45, luz)):
        k_ = m(c, r, k); C = C * (1 - k_) + t * k_
    barba = (paso(-.18, -.42, z) * paso(-1.0, -.85, z) * paso(.1, -.25, y) * .20)[:, None]
    return C * (1 - barba) + np.array(rgb('#7C6B72')) * barba


def _mechas(col2, k=38, fz=1.0, fx=.4):
    c2 = np.array(rgb(col2))
    return lambda V, N, C: (lambda w: C * (1 - w) + c2 * w)((.55 * (np.sin(k * (V[:, 2] * fz + np.abs(V[:, 0]) * fx + .3 * V[:, 1]) + 3 * np.sin(5 * V[:, 0])) > .35))[:, None])


def _pelo(P):
    Q = A(P); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    on = np.sin(26 * (y + .35 * z) + 4 * np.sin(3 * x)) * .018
    d = elip(P, (0, .13, .36), (.90, .98, .86)) + on
    linea = np.minimum(y + .34 - .62 * x ** 2 * 1.6 + .55 * paso(.62, .95, z) * 0, 9)     # entradas: el pelo empieza atrás en la frente
    d = smax(d, -(y + .40 - .55 * np.exp(-((x - .42) / .20) ** 2) * paso(.35, .7, z) - .15), .05)
    d = smax(d, -(z - (-.05 - .30 * paso(.05, .5, y))), .05)
    copete = tubo(P, ((-.42, -.28, .98), (-.05, -.52, 1.13), (.40, -.30, 1.08)), (.10, .17, .08)) + np.sin(30 * (x + y)) * .012
    d = smin(d, copete, .10)
    return smin(d, elip(Q, (.80, -.10, .16), (.09, .16, .30)) + on, .06)                 # patillas


def _bigote(P):
    Q = A(P); on = .016 * np.sin(44 * (Q[..., 0] * .8 - Q[..., 2] * .9))
    return smin(tubo(Q, ((.0, -1.03, -.40), (.22, -1.02, -.45), (.44, -.88, -.58), (.60, -.72, -.80)), (.11, .165, .13, .02)), elip(P, (0, -.98, -.42), (.20, .13, .10)), .05) + on


def _torso(P):
    Q = A(P); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    d = smin(elip(P, (0, .45, -2.75), (1.30, .82, 1.25)), tubo(Q, ((0, .42, -1.72), (.7, .42, -1.90), (1.22, .38, -2.15)), (.42, .40, .40)), .35)
    d = smin(d, elip(P, (0, .15, -3.35), (1.18, .92, .85)), .3)
    d = d + .035 * np.sin(5 * z + 3 * x + 2 * np.sin(4 * P[..., 0])) * paso(-2.3, -3.2, z) + .02 * np.sin(9 * (z + .8 * x)) * paso(.5, 1.1, x)
    d = d + .03 * np.exp(-((P[..., 0] - .10) / .022) ** 2) * (y < 0) * paso(-1.7, -1.9, z)               # aletilla
    return smax(d, -tubo(P, ((0, .12, -.7), (0, .16, -1.75)), (.46, .46)), .05)


def _manga(P):
    Q = A(P); y, z = Q[..., 1], Q[..., 2]
    d = tubo(Q, ((1.22, .38, -2.15), (1.55, .12, -2.75), (1.52, -.28, -3.18)), (.42, .39, .37))
    d = d + .035 * np.sin(13 * (z - .6 * y) + 2 * np.sin(6 * y)) * paso(-2.3, -2.7, z)
    return smin(d, tubo(Q, ((1.50, -.26, -3.12), (1.45, -.38, -3.24)), (.42, .42)), .03)                    # doblez de la manga


def _brazo(P):
    Q = A(P); d = tubo(Q, ((1.46, -.30, -3.18), (1.16, -.85, -3.26), (.80, -1.22, -3.30)), (.27, .25, .17))
    m = elip(Q, (.70, -1.36, -3.29), (.25, .25, .14))
    for i in range(4):
        a = -.19 + i * .125
        m = smin(m, tubo(Q, ((.70 + a, -1.50, -3.24), (.64 + a * 1.25, -1.76, -3.19), (.60 + a * 1.4, -1.94 + .05 * abs(i - 1.5), -3.36)), (.088, .082, .062)), .018)
    m = smin(m, tubo(Q, ((.54, -1.30, -3.28), (.36, -1.46, -3.27), (.30, -1.62, -3.33)), (.095, .088, .065)), .03)
    return smin(d, m, .08)


def construir(pos=(0, 0, 0), escala=.42, giro=0.0, mirada=(0.0, -.35), cabeza=(.16, .05, .0)):
    r = geo.vacio('don_carlos', pos, rot=(0, 0, giro)); r.scale = (escala,) * 3
    cab = geo.vacio('dc_cabeza', (0, -.02, -.12), r, rot=cabeza); cab.scale = (1.28,) * 3
    P = dict(raiz=r, cabeza=cab); B = ((-1.05, 1.05), (-1.35, 1.12), (-1.6, 1.25))
    pieza('dc_craneo', _cabeza, B, .017, PIEL, cab, pinta=_pinta_piel)
    pieza('dc_pelo', _pelo, B, .020, PELO, cab, suave=.5, pinta=_mechas('#6E6874', 30, .3, .3))
    pieza('dc_bigote', _bigote, ((-.8, .8), (-1.3, -.5), (-.95, -.2)), .013, '#B9B3B6', cab, suave=.5, pinta=_mechas('#77717E', 44, -.9, .8))
    pieza('dc_labio', lambda p: elip(p, (0, -.80, -.63), (.22, .10, .075)), ((-.3, .3), (-1, -.6), (-.8, -.5)), .013, '#A94F3C', cab)
    ce = lambda p: (lambda q: tubo(q, ((.10, -.90, .46), (.33, -.93, .46), (.62, -.72, .30)), (.055, .085, .02)) + .014 * np.sin(50 * (q[..., 0] - q[..., 2])))(A(p))
    pieza('dc_cejas', ce, ((-.75, .75), (-1.1, -.5), (.15, .65)), .012, '#8E8890', cab, suave=.4, pinta=_mechas('#5C5664', 50, -1, 1))
    bl, ir, ng, lz = mat('dc_ojo', '#FBF3E2'), mat('dc_iris', '#5A3320'), mat('dc_pupila', '#0A0A0A'), mat('dc_luz', '#FFFFFF', plano=1.0)
    for s in (-1, 1):
        c = np.array((s * OJO[0], OJO[1], OJO[2])); geo.esfera('ojo', RO, pos=c, mat=bl, padre=cab, sub=4)
        d = np.array((mirada[0] * .5 - s * .06, -1, mirada[1] * .55)); d /= np.linalg.norm(d); e = geo.vacio('mira', c + d * (RO - .012), cab)
        geo.apuntar(e, tuple(np.array((cab.matrix_world @ e.location)) + 0)) if False else None
        geo.esfera('iris', 1, esc=(.098, .03, .098), pos=(0, 0, 0), mat=ir, padre=e, sub=3); geo.esfera('pup', 1, esc=(.05, .03, .05), pos=(0, -.012, 0), mat=ng, padre=e, sub=3)
        geo.esfera('luz', 1, esc=(.022, .02, .022), pos=(-.035, -.03, .035), mat=lz, padre=e, sub=2)
    # cuerpo
    raya = lambda V, N, C: C * (1 - (w := (.5 * (np.sin(V[:, 0] * 26 + .8 * np.sin(V[:, 2] * 3)) > .55))[:, None])) + np.array(rgb('#8FC0DE')) * w
    pieza('dc_torso', _torso, ((-1.75, 1.75), (-.95, 1.35), (-4.1, -1.2)), .028, CAMISA, r, pinta=raya)
    pieza('dc_mangas', _manga, ((-2.05, 2.05), (-.9, .95), (-3.75, -1.65)), .026, CAMISA, r, pinta=raya)
    pieza('dc_brazos', _brazo, ((-1.85, 1.85), (-2.1, .1), (-3.6, -2.85)), .017, PIEL, r, pinta=lambda V, N, C: C)
    def cuello(P):
        Q = A(P); y = Q[..., 1]; band = np.abs(tubo(P, ((0, .20, -1.25), (0, .12, -1.62)), (.60, .70))) - .035
        band = smax(smax(band, (P[..., 2] + 1.34 - .22 * y), .03), -(P[..., 2] + 1.66), .03); band = smax(band, -(Q[..., 0] - .10 + .8 * np.maximum(y + .3, 0) * 3), .03)
        u = np.array((.83, -.10, -.55)); R = Q - np.array((.40, -.56, -1.66)); f = np.maximum(np.maximum(np.abs(R[..., 0] * .9 + R[..., 2] * .35) - .30, np.abs(R[..., 2] - R[..., 0] * .45) - .17), np.abs(R[..., 1] - .55 * R[..., 0] ** 2 + .35 * R[..., 2]) - .045) - .03
        return smin(band, f, .04)
    pieza('dc_cuello', cuello, ((-1.0, 1.0), (-.95, .95), (-2.1, -1.1)), .018, '#4C93C9', r, suave=.6)
    bo = mat('dc_boton', '#F4EBD8')
    for z, y in ((-2.05, -.33), (-2.5, -.45), (-2.95, -.66)):
        geo.esfera('boton', 1, esc=(.05, .03, .05), pos=(.0, y, z), mat=bo, padre=r, sub=2)
    # lentes colgando
    co, ar = mat('dc_cordon', '#1B1624'), mat('dc_armazon', '#7A2E2A')
    for s in (-1, 1):
        geo.tubo('cordon', [(s * .50, -.40, -1.62), (s * .46, -.60, -1.95), (s * .34, -.66, -2.32)], .022, co, lados=6, padre=r)
        geo.toro('aro', .20, .032, ar, pos=(s * .235, -.72, -2.50), rot=(np.pi / 2 - .25, 0, 0), padre=r, seg=22, lados=8, esc=(1, .85, 1))
        geo.esfera('mica', 1, esc=(.19, .012, .16), pos=(s * .235, -.70, -2.50), rot=(-.25, 0, 0), mat=mat('dc_mica', '#CFE6E6'), padre=r, sub=3)
    geo.tubo('puente', [(-.06, -.74, -2.45), (0, -.76, -2.41), (.06, -.74, -2.45)], .026, ar, lados=6, padre=r)
    return P
