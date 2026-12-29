"""La vendedora: treinta y tantos, cabello recogido, celular en la mano, cejas que lo dicen todo.
Muñeca por piezas con articulaciones (vacíos), para posarla en cada toma."""
import math
from mathutils import Vector
from .. import geo
from ..mat import mat, ROSA, NEGRO, NARANJA, CREMA

PIEL, PELO, PANTALON = '#C8875A', '#1C1226', '#2B1747'
RX, RY, RZ = 0.27, 0.26, 0.285          # cabeza


def _cara(x, z, fuera=0.0):
    k = 1 + 0.30 * min(0.0, z) / RZ
    q = max(0.0, 1 - (x / (RX * k)) ** 2 - (z / RZ) ** 2)
    return -RY * math.sqrt(q) - fuera


def construir(pos=(0, 0, 0), giro=0.0, ceja_alta=1.0, mirada=(0.9, 0.0), parpado=0.4, blusa=ROSA):
    M = dict(piel=mat('v_piel', PIEL), cara=mat('v_cara', PIEL, una_pieza=True), pelo=mat('v_pelo', PELO), blusa=mat('v_blusa', blusa),
             pantalon=mat('v_pantalon', PANTALON), zapato=mat('v_zapato', NARANJA), suela=mat('v_suela', CREMA),
             ojo=mat('v_ojo', '#FFFDF5'), tinta=mat('v_tinta', NEGRO), rosa=mat('v_rosa', ROSA),
             cel=mat('v_cel', '#15101C'), funda=mat('v_funda', NARANJA), labio=mat('v_labio', '#8E2F45'))
    raiz = geo.vacio('vendedora', pos, rot=(0, 0, giro))
    P = dict(raiz=raiz, mat=M)

    # ---- piernas: pantalón ancho, con quiebre en la rodilla -------------------
    for s in (-1, 1):
        def arr(t, a, s=s):
            return 1 + 0.05 * math.sin(a * 3 + s) * math.sin(t * 9) + 0.06 * math.exp(-((t - 0.52) / 0.05) ** 2)
        geo.tubo('pierna', [(s * 0.105, 0, 0.84), (s * 0.115, -0.015, 0.50), (s * 0.13, 0.01, 0.30), (s * 0.15, 0.0, 0.085)],
                 [0.125, 0.112, 0.125, 0.165], M['pantalon'], lados=16, padre=raiz, arruga=arr, tapa=0.1)
        geo.esfera('zapato', 1, esc=(0.088, 0.17, 0.062), pos=(s * 0.155, -0.075, 0.062), mat=M['zapato'], padre=raiz,
                   rot=(0, 0, s * 0.22))
        geo.caja('suela', (0.17, 0.33, 0.03), (s * 0.155, -0.075, 0.016), M['suela'], padre=raiz, rot=(0, 0, s * 0.22), bisel=0.012)

    # ---- torso: blusa suelta, cadera a un lado --------------------------------
    cadera = geo.vacio('cadera', (0, 0, 0.80), raiz, rot=(0, 0.06, 0))

    def arr_b(t, a):
        return 1 + 0.035 * math.sin(a * 5 + t * 7) * (1 - t) + 0.05 * math.sin(a * 2 + 1.0) * (t < 0.2)
    geo.tubo('blusa', [(0.02, 0, -0.10), (0.01, 0, 0.08), (0, -0.01, 0.27), (0, 0, 0.44), (0, 0.005, 0.53)],
             [0.245, 0.185, 0.2, 0.215, 0.10], M['blusa'], lados=20, plano=0.74, padre=cadera, arruga=arr_b, tapa=0.3)
    geo.tubo('cuello', [(0, 0.005, 0.50), (0, 0, 0.66)], [0.062, 0.058], M['piel'], lados=12, padre=cadera)
    # gafete
    geo.tubo('cordon', [(-0.07, -0.09, 0.52), (-0.03, -0.165, 0.36), (0.0, -0.17, 0.26), (0.03, -0.165, 0.36), (0.07, -0.09, 0.52)],
             0.008, M['suela'], lados=6, padre=cadera)
    geo.caja('gafete', (0.085, 0.012, 0.115), (0.0, -0.172, 0.20), M['suela'], padre=cadera, rot=(0.05, 0, 0.12), bisel=0.005)
    geo.caja('gafete_franja', (0.087, 0.014, 0.03), (0.004, -0.173, 0.235), M['funda'], padre=cadera, rot=(0.05, 0, 0.12))

    # ---- cabeza ---------------------------------------------------------------
    cab = geo.vacio('cabeza', (0, 0, 0.90), cadera)       # el centro del cráneo
    P['cabeza'] = cab

    def craneo(c):
        k = 1 + 0.30 * min(0.0, c.z) / RZ
        return Vector((c.x * k, c.y * (1 + 0.1 * min(0.0, c.z) / RZ), c.z))
    geo.esfera('craneo', 1, esc=(RX, RY, RZ), mat=M['cara'], padre=cab, sub=4, f=craneo)

    def pelo(c):
        raya = 0.235 + 0.25 * c.x             # raya de lado: la frente se asoma más de un lado
        if (c.y < 0.03 and c.z < raya) or (c.z < 0.0 and c.y < 0.16):
            return c * 0.84
        return c
    geo.esfera('pelo', 1, esc=(RX * 1.06, RY * 1.07, RZ * 1.08), mat=M['pelo'], padre=cab, sub=4, f=pelo)
    geo.esfera('chongo', 0.135, esc=(1.05, 1, 0.9), pos=(0.03, 0.10, 0.345), mat=M['pelo'], padre=cab, sub=3)
    geo.toro('liga', 0.085, 0.022, M['rosa'], pos=(0.025, 0.085, 0.27), rot=(0.3, 0.05, 0), padre=cab)
    for i, (a, b, c) in enumerate((((0.0, 0.1, 0.44), (0.07, 0.1, 0.52), (0.15, 0.12, 0.50)),
                                   ((-0.02, 0.12, 0.44), (-0.08, 0.15, 0.50), (-0.12, 0.2, 0.46)))):
        geo.tubo('mechon', [a, b, c], [0.022, 0.016, 0.004], M['pelo'], lados=6, padre=cab)
    for s in (-1, 1):
        geo.esfera('oreja', 1, esc=(0.035, 0.045, 0.065), pos=(s * 0.262, 0.03, -0.02), mat=M['piel'], padre=cab, sub=2)
        geo.toro('arete', 0.042, 0.010, M['rosa'], pos=(s * 0.275, 0.03, -0.115), rot=(math.pi / 2, 0, math.pi / 2), padre=cab, seg=14, lados=6)

    P['ojos'] = []
    for s in (-1, 1):
        ex, ez = s * 0.108, -0.03
        e = geo.vacio('ojo', (ex, _cara(ex, ez, -0.012), ez), cab)
        geo.esfera('blanco', 1, esc=(0.078, 0.03, 0.088), mat=M['ojo'], padre=e, sub=3)
        pup = geo.esfera('pupila', 1, esc=(0.040, 0.014, 0.046), mat=M['tinta'], padre=e, sub=2,
                         pos=(mirada[0] * 0.036, -0.022, mirada[1] * 0.03 - 0.008))
        zl = 0.085 - 0.07 * parpado
        lid = geo.esfera('parpado', 1, esc=(0.086, 0.034, 0.055), mat=M['cara'], padre=e, sub=3, pos=(0, -0.004, zl))
        geo.tubo('pestana', [(-0.085, -0.028, zl - 0.045), (0, -0.04, zl - 0.052), (0.085, -0.028, zl - 0.042), (0.112, -0.02, zl - 0.015)],
                 [0.004, 0.009, 0.009, 0.003], M['tinta'], lados=6, padre=e)
        P['ojos'].append(dict(eje=e, pupila=pup, parpado=lid))

    # cejas: una baja y plana, la otra hasta arriba
    def ceja(pts, gr):
        return geo.tubo('ceja', [(x, _cara(x, z, 0.012), z) for x, z in pts], gr, M['pelo'], lados=8, padre=cab, plano=1.0)
    h = 0.065 * ceja_alta
    P['cejas'] = [ceja(((-0.195, 0.125), (-0.12, 0.118), (-0.035, 0.085)), [0.012, 0.024, 0.02]),
                  ceja(((0.04, 0.125 + h * 0.6), (0.105, 0.15 + h), (0.165, 0.14 + h * 0.9), (0.205, 0.10 + h * 0.5)),
                       [0.018, 0.025, 0.02, 0.008])]
    geo.esfera('nariz', 1, esc=(0.04, 0.055, 0.05), pos=(0.012, _cara(0.01, -0.10, 0.02), -0.105), mat=M['piel'], padre=cab, sub=2)
    # boca: una línea apretada, cargada a un lado
    P['boca'] = geo.tubo('boca', [(x, _cara(x, z, 0.006), z) for x, z in ((-0.03, -0.195), (0.02, -0.19), (0.07, -0.192), (0.105, -0.205))],
                         [0.004, 0.009, 0.009, 0.004], M['tinta'], lados=8, padre=cab)

    # ---- brazos ---------------------------------------------------------------
    LB, LA = 0.30, 0.29
    P['brazos'] = {}
    for s in (-1, 1):
        hom = geo.vacio('hombro', (s * 0.205, 0, 0.44), cadera)

        def arr_m(t, a):
            return 1 + 0.07 * math.sin(a * 4 + t * 11) * t
        geo.tubo('manga', [(0, 0, 0.02), (0, 0, -LB * 0.5), (0, 0, -LB)], [0.088, 0.082, 0.085], M['blusa'], lados=12,
                 padre=hom, arruga=arr_m, tapa=0.4)
        codo = geo.vacio('codo', (0, 0, -LB), hom)
        geo.toro('puno', 0.078, 0.03, M['blusa'], padre=codo, pos=(0, 0, 0.015), esc=(1, 1, 1.5), seg=14)
        geo.tubo('antebrazo', [(0, 0, 0.02), (0, 0, -LA * 0.5), (0, 0, -LA)], [0.062, 0.056, 0.046], M['piel'], lados=10, padre=codo)
        mano = geo.vacio('mano', (0, 0, -LA), codo)
        P['brazos'][s] = dict(hombro=hom, codo=codo, mano=mano)

    # brazo con el celular (lado -x)
    b = P['brazos'][-1]
    W = lambda p: raiz.matrix_world @ Vector(p)
    muneca = (-0.235, -0.20, 1.215)
    geo.apuntar(b['hombro'], W((-0.335, -0.03, 0.985)))
    geo.apuntar(b['codo'], W(muneca))
    m = geo.vacio('mano_celular', muneca, raiz, rot=(0.12, 0.10, -0.22))     # la mano se posa aparte del brazo
    b['mano'] = m
    cel = geo.vacio('celular', (0.02, -0.012, 0.185), m, rot=(-0.12, 0.0, 0.08))
    geo.caja('funda', (0.155, 0.024, 0.30), (0, 0, 0), M['funda'], padre=cel, bisel=0.016)
    geo.caja('pantalla', (0.135, 0.006, 0.275), (0, 0.013, 0), M['cel'], padre=cel)
    geo.caja('isla', (0.06, 0.012, 0.085), (-0.032, -0.014, 0.085), M['cel'], padre=cel, bisel=0.008)
    geo.esfera('dorso', 1, esc=(0.072, 0.04, 0.08), pos=(-0.005, -0.04, 0.055), mat=M['piel'], padre=m, sub=3)
    for i in range(4):                      # dedos abrazando el celular
        z = 0.035 + i * 0.037
        geo.tubo('dedo', [(-0.03, -0.055, z), (0.05, -0.054, z + 0.006), (0.108, -0.032, z + 0.008), (0.105, 0.0, z + 0.008)],
                 [0.020, 0.021, 0.019, 0.016], M['piel'], lados=8, padre=m)
    geo.tubo('pulgar', [(-0.04, -0.04, 0.05), (-0.072, -0.025, 0.11), (-0.062, -0.0, 0.165)], [0.024, 0.023, 0.018], M['piel'], lados=8, padre=m)
    P['celular'] = cel

    # brazo en jarra (lado +x)
    b = P['brazos'][1]
    geo.apuntar(b['hombro'], W((0.45, 0.07, 1.03)))
    geo.apuntar(b['codo'], W((0.235, -0.04, 0.83)))
    m = b['mano']
    geo.esfera('puno_mano', 1, esc=(0.075, 0.07, 0.065), pos=(0, 0, -0.045), mat=M['piel'], padre=m, sub=3)
    geo.tubo('pulgar_j', [(-0.03, -0.05, -0.02), (-0.075, -0.06, -0.05), (-0.09, -0.045, -0.09)], [0.022, 0.021, 0.016], M['piel'], lados=8, padre=m)
    return P
