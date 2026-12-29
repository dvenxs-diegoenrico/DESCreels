"""Ana, ventas: treinta y tantos, cabello recogido, celular en la mano, cejas que lo dicen todo.
Muñeca por piezas con articulaciones (vacíos). Esta pose: sentada en su escritorio, al teléfono."""
import math
from mathutils import Vector, Matrix
from .. import geo
from ..mat import mat, tinta, ROSA, NEGRO, CREMA

PIEL, PELO, MEZCLILLA = '#D19063', '#2C1714', '#2C2B3F'
RX, RY, RZ = 0.27, 0.26, 0.285          # cabeza


def _k(z):
    zz = z / RZ
    return (1 - 0.40 * (-zz) ** 1.35) if zz < 0 else 1.0


def _cara(x, z, fuera=0.0):
    q = max(0.0, 1 - (x / (RX * _k(z))) ** 2 - (z / RZ) ** 2)
    return -min(RY * math.sqrt(q), RY * 0.90) - fuera


def construir(pos=(0, 0, 0), giro=0.0, escala=1.0, giro_cabeza=-0.55, ceja_alta=1.0, mirada=(-0.85, 0.05), parpado=0.25, blusa=ROSA):
    M = dict(piel=mat('a_piel', PIEL), cara=mat('a_cara', PIEL, una_pieza=True), pelo=mat('a_pelo', PELO, una_pieza=True),
             mecha=mat('a_mecha', '#5A3024', una_pieza=True), blusa=mat('a_blusa', blusa), blusa2=mat('a_blusa_oscura', '#B80064'),
             mezclilla=mat('a_mezclilla', MEZCLILLA), valenciana=mat('a_valenciana', '#4A4A66'), tenis=mat('a_tenis', '#F6F2EA'),
             suela=mat('a_suela', '#E0D8C8'), ojo=mat('a_ojo', '#FFFDF5'), iris=mat('a_iris', '#5B2F1C'), tinta=mat('a_tinta', NEGRO),
             luz=mat('a_luz', '#FFFFFF', plano=1.0), oro=mat('a_oro', '#F0B32A'), cel=mat('a_cel', '#2A3566'),
             labio=mat('a_labio', '#B5475A', una_pieza=True), chapa=mat('a_chapa', '#DE7F62', una_pieza=True))
    import bpy
    raiz = geo.vacio('ana', pos, rot=(0, 0, giro))
    raiz.scale = (escala,) * 3
    bpy.context.view_layer.update()
    P = dict(raiz=raiz, mat=M)
    W = lambda p: raiz.matrix_world @ Vector(p)

    # ---- piernas sentadas ---------------------------------------------------------
    for s in (-1, 1):
        cad, rod, tob = (s * 0.12, 0.0, 0.60), (s * 0.15 + 0.03, -0.50, 0.615), (s * 0.13 + 0.10 * (s < 0), -0.46 - 0.10 * (s > 0), 0.13)

        def arr(t, a):
            return 1 + 0.06 * math.sin(a * 3 + t * 13) * (0.3 + t)
        geo.tubo('muslo', [cad, rod], [0.135, 0.112], M['mezclilla'], lados=12, padre=raiz, arruga=arr, tapa=0.6)
        geo.tubo('espinilla', [rod, ((rod[0] + tob[0]) / 2, -0.50, 0.36), tob], [0.112, 0.098, 0.092], M['mezclilla'], lados=12, padre=raiz, arruga=arr)
        geo.toro('valenciana', 0.092, 0.03, M['valenciana'], pos=(tob[0], tob[1], tob[2] + 0.03), padre=raiz, esc=(1, 1, 1.7), seg=14)
        geo.tubo('tobillo', [(tob[0], tob[1], tob[2]), (tob[0], tob[1] - 0.01, 0.05)], 0.05, M['piel'], lados=8, padre=raiz)
        pie = geo.vacio('pie', (tob[0], tob[1] - 0.06, 0), raiz, rot=(0, 0, s * 0.30 + 0.15))
        geo.esfera('tenis', 1, esc=(0.095, 0.185, 0.075), pos=(0, -0.05, 0.085), mat=M['tenis'], padre=pie, sub=3)
        geo.caja('suela', (0.185, 0.37, 0.04), (0, -0.05, 0.02), M['suela'], padre=pie, bisel=0.015)
        for k in range(3):
            geo.tubo('agujeta', [(-0.05, -0.10 - k * 0.045, 0.135 - k * 0.012), (0.05, -0.10 - k * 0.045, 0.135 - k * 0.012)], 0.008, M['suela'], lados=5, padre=pie)

    # ---- torso ------------------------------------------------------------------------
    cadera = geo.vacio('cadera', (0, 0.02, 0.62), raiz, rot=(-0.10, 0.03, 0))

    def arr_b(t, a):
        return 1 + 0.04 * math.sin(a * 5 + t * 8) * (1 - t)
    geo.tubo('blusa', [(0, 0, -0.08), (0, 0, 0.12), (0, -0.01, 0.30), (0, 0, 0.45), (0, 0.005, 0.53)],
             [0.215, 0.185, 0.20, 0.215, 0.10], M['blusa'], lados=20, plano=0.74, padre=cadera, arruga=arr_b, tapa=0.3)
    geo.tubo('cuello', [(0, 0.005, 0.50), (0, 0, 0.67)], [0.062, 0.058], M['piel'], lados=12, padre=cadera)
    for s in (-1, 1):
        geo.caja('solapa', (0.13, 0.03, 0.10), (s * 0.075, -0.06, 0.535), M['blusa'], padre=cadera, rot=(0.55, s * 0.45, s * -0.5), bisel=0.012)
    geo.tubo('aletilla', [(0.0, -0.118, 0.47), (0.0, -0.152, 0.28), (0.0, -0.148, 0.05)], 0.011, M['blusa2'], lados=5, padre=cadera)
    for k in range(3):
        geo.esfera('boton', 0.014, pos=(0.0, -0.155 - 0.004 * (k == 1), 0.38 - k * 0.12), mat=M['blusa2'], padre=cadera, sub=2)

    for pts in (((-0.17, -0.10, 0.36), (-0.10, -0.145, 0.30), (-0.06, -0.15, 0.22)), ((0.17, -0.10, 0.37), (0.11, -0.14, 0.31), (0.08, -0.15, 0.25)),
                ((-0.13, -0.13, 0.10), (-0.05, -0.15, 0.06), (0.03, -0.15, 0.07)), ((0.15, -0.12, 0.13), (0.10, -0.145, 0.06))):
        geo.tubo('pliegue', pts, [0.002] + [0.007] * (len(pts) - 2) + [0.002] if len(pts) > 2 else [0.006, 0.002], tinta(), lados=4, padre=cadera)
    # ---- cabeza -----------------------------------------------------------------------
    cab = geo.vacio('cabeza', (0, 0, 0.90), cadera, rot=(0.12, 0.10, giro_cabeza))
    P['cabeza'] = cab

    def craneo(c):
        zz = c.z / RZ
        x = c.x * _k(c.z) * (1 + 0.06 * math.exp(-((zz + 0.22) / 0.2) ** 2) * (c.y < 0))      # pómulos
        y = max(c.y * (1 + 0.06 * min(0.0, zz)), -RY * 0.90)                                   # cara más plana
        z = c.z * (1 + 0.10 * max(0.0, -zz - 0.45) * (c.y < 0))                                # mentón
        return Vector((x, y, z))
    geo.esfera('craneo', 1, esc=(RX, RY, RZ), mat=M['cara'], padre=cab, sub=4, f=craneo)

    def pelo(c):
        raya = 0.215 + 0.22 * c.x
        if (c.y < 0.03 and c.z < raya) or (c.z < 0.0 and c.y < 0.15):
            return c * 0.84
        return c
    geo.esfera('pelo', 1, esc=(RX * 1.07, RY * 1.08, RZ * 1.09), mat=M['pelo'], padre=cab, sub=4, f=pelo)
    # volumen: mechones gordos que rompen la silueta
    for (x, y, z, r) in ((0.26, 0.05, 0.12, 0.11),
                         (-0.27, 0.06, 0.10, 0.11), (0.0, 0.2, 0.2, 0.17), (0.2, 0.2, 0.0, 0.14), (-0.2, 0.2, 0.0, 0.14), (0.0, 0.27, -0.1, 0.15)):
        geo.esfera('mechon_g', r, pos=(x, y, z), mat=M['pelo'], padre=cab, sub=3, esc=(1, 1, 0.85))
    for (x, y, z, r) in ((0.02, 0.13, 0.385, 0.16),):   # chongo
        geo.esfera('chongo', r, pos=(x, y, z), mat=M['pelo'], padre=cab, sub=3)
    sueltos = (((0.24, -0.11, 0.12), (0.30, -0.15, -0.02), (0.265, -0.14, -0.16), (0.29, -0.11, -0.25)),
               ((-0.25, -0.10, 0.10), (-0.31, -0.13, -0.03), (-0.27, -0.12, -0.17)),
               ((0.05, 0.1, 0.52), (0.13, 0.1, 0.60), (0.21, 0.13, 0.57)), ((-0.03, 0.15, 0.50), (-0.12, 0.2, 0.56), (-0.17, 0.25, 0.50)),
               ((-0.06, -0.20, 0.24), (-0.14, -0.245, 0.17), (-0.17, -0.235, 0.08)))
    for pts in sueltos:
        geo.tubo('mechon', pts, [0.026] + [0.02] * (len(pts) - 2) + [0.005], M['pelo'], lados=6, padre=cab)
    for pts in (((0.10, -0.17, 0.29), (0.20, -0.10, 0.25), (0.275, 0.0, 0.16)), ((-0.05, -0.19, 0.30), (-0.16, -0.13, 0.27), (-0.25, -0.03, 0.18)),
                ((-0.06, 0.03, 0.50), (0.02, -0.02, 0.535), (0.11, 0.02, 0.50))):
        geo.tubo('brillo_pelo', pts, [0.004, 0.012, 0.004], M['mecha'], lados=5, padre=cab, pos=(0, -0.035, 0.035))
    for i in range(9):                         # hebras dibujadas, de la raya hacia afuera
        a0 = -1.1 + i * 0.3
        pts = [(1.085 * RX * math.sin(a0) * math.cos(b), -1.095 * RY * math.cos(a0) * math.cos(b) * (0.5 if abs(a0) > 0.9 else 1) + 0.02, 1.10 * RZ * math.sin(b)) for b in (1.25, 1.0, 0.75, 0.52)]
        geo.tubo('hebra', pts, [0.002, 0.006, 0.006, 0.002], tinta(), lados=4, padre=cab)
    # rizos sueltos y chongo despeinado
    def rizo(p0, largo, amp, fase, gr=0.024, n=6, dy=0.0):
        pts = [(p0[0] + amp * math.sin(fase + i * 1.5) + 0.01 * i * (1 if p0[0] > 0 else -1), p0[1] + dy * i, p0[2] - largo * i / (n - 1)) for i in range(n)]
        geo.tubo('rizo', pts, [gr] * (n - 1) + [0.004], M['pelo'], lados=7, padre=cab)
    rizo((0.275, -0.07, 0.10), 0.36, 0.030, 0.0)
    rizo((0.285, 0.02, 0.08), 0.42, 0.035, 1.2, 0.028)
    rizo((-0.270, -0.08, 0.10), 0.34, 0.030, 2.0)
    rizo((-0.285, 0.02, 0.06), 0.40, 0.035, 0.6, 0.028)
    rizo((-0.10, -0.235, 0.215), 0.17, 0.022, 1.0, 0.017, 5, -0.004)
    rizo((0.13, -0.215, 0.235), 0.13, 0.020, 2.5, 0.015, 5, -0.004)
    for i in range(7):
        a = i * 0.9
        geo.toro('vuelta', 0.085 + 0.02 * (i % 3), 0.026, M['pelo'], pos=(0.02 + 0.05 * math.cos(a), 0.13 + 0.03 * math.sin(a * 1.7), 0.40 + 0.04 * math.sin(a)),
                 rot=(0.9 * math.sin(a * 2.1), 0.9 * math.cos(a * 1.3), a), padre=cab, seg=14, lados=6)
    for s in (-1, 1):
        geo.esfera('oreja', 1, esc=(0.035, 0.045, 0.065), pos=(s * 0.262, 0.03, -0.03), mat=M['piel'], padre=cab, sub=2)
        geo.toro('arete', 0.045, 0.011, M['oro'], pos=(s * 0.275, 0.02, -0.14), rot=(math.pi / 2, 0, math.pi / 2 + 0.3), padre=cab, seg=16, lados=6)

    P['ojos'] = []
    for s in (-1, 1):
        ex, ez = s * 0.118, -0.04
        e = geo.vacio('ojo', (ex, _cara(ex, ez, -0.014), ez), cab, rot=(0, 0, s * 0.18))
        geo.esfera('blanco', 1, esc=(0.090, 0.03, 0.092), mat=M['ojo'], padre=e, sub=3)
        pup = geo.vacio('pupila', (mirada[0] * 0.030, -0.022, mirada[1] * 0.03 - 0.004), e)
        geo.esfera('iris', 1, esc=(0.054, 0.014, 0.062), mat=M['iris'], padre=pup, sub=3)
        geo.esfera('negro', 1, esc=(0.030, 0.012, 0.035), mat=M['tinta'], padre=pup, sub=2, pos=(0, -0.006, 0))
        geo.esfera('brillo', 1, esc=(0.016, 0.006, 0.016), mat=M['luz'], padre=pup, sub=2, pos=(0.02, -0.014, 0.026))
        zl = 0.105 - 0.085 * parpado
        lid = geo.esfera('parpado', 1, esc=(0.098, 0.034, 0.055), mat=M['cara'], padre=e, sub=3, pos=(0, -0.004, zl))
        T = tinta()
        geo.tubo('pestana', [(-0.098, -0.022, zl - 0.050), (-0.03, -0.042, zl - 0.050), (0.06, -0.036, zl - 0.046), (s * 0.125, -0.018, zl - 0.018), (s * 0.150, -0.008, zl + 0.012)],
                 [0.006, 0.014, 0.014, 0.010, 0.002], T, lados=6, padre=e)
        geo.tubo('pliegue_ojo', [(-0.07, -0.036, zl + 0.012), (0.0, -0.046, zl + 0.024), (0.075, -0.036, zl + 0.010)], [0.002, 0.005, 0.002], T, lados=5, padre=e)
        geo.tubo('pestana_baja', [(-0.06, -0.018, -0.088), (0.0, -0.024, -0.098), (0.06, -0.018, -0.086)], [0.002, 0.005, 0.002], T, lados=5, padre=e)
        P['ojos'].append(dict(eje=e, pupila=pup, parpado=lid))

    def ceja(pts, gr):
        return geo.tubo('ceja', [(x, _cara(x, z, 0.012), z) for x, z in pts], gr, M['pelo'], lados=8, padre=cab)
    h = 0.05 * ceja_alta
    P['cejas'] = [ceja(((-0.205, 0.075 + h), (-0.14, 0.125 + h), (-0.03, 0.10 + h * 0.4)), [0.007, 0.021, 0.024]),
                  ceja(((0.035, 0.085), (0.125, 0.12), (0.20, 0.08)), [0.024, 0.021, 0.007])]
    geo.esfera('nariz', 1, esc=(0.036, 0.05, 0.042), pos=(0.0, _cara(0.0, -0.10, 0.015), -0.105), mat=M['cara'], padre=cab, sub=3)
    geo.tubo('nariz_linea', [(x, _cara(x, z, 0.05), z) for x, z in ((-0.03, -0.13), (-0.005, -0.145), (0.02, -0.135))], [0.003, 0.007, 0.003],
             tinta(), lados=5, padre=cab)
    # línea de la nariz y rayitas en las mejillas: dibujo sobre el volumen
    geo.tubo('nariz_puente', [(x, _cara(x, z, 0.012 + 0.03 * (i > 1)), z) for i, (x, z) in enumerate(((0.035, 0.03), (0.04, -0.04), (0.048, -0.10), (0.03, -0.135)))],
             [0.002, 0.005, 0.006, 0.002], tinta(), lados=5, padre=cab)
    for s in (-1, 1):
        for j in range(3):
            x0 = s * (0.150 + j * 0.022)
            geo.tubo('raya_mejilla', [(x0, _cara(x0, -0.095, 0.006), -0.095), (x0 + 0.012, _cara(x0 + 0.012, -0.13, 0.006), -0.13)], [0.004, 0.002], tinta(), lados=4, padre=cab)
    for s in (-1, 1):
        geo.esfera('chapa', 1, esc=(0.062, 0.012, 0.045), pos=(s * 0.165, _cara(s * 0.165, -0.115, -0.004), -0.115), mat=M['chapa'], padre=cab, sub=3,
                   rot=(0, 0, s * 0.55))
    bx = -0.012
    P['boca'] = [geo.tubo('labio_a', [(bx + x, _cara(bx + x, z, 0.008), z) for x, z in ((-0.06, -0.198), (-0.02, -0.188), (0.03, -0.19), (0.06, -0.20))],
                          [0.004, 0.012, 0.012, 0.004], M['labio'], lados=8, padre=cab),
                 geo.tubo('labio_b', [(bx + x, _cara(bx + x, z, 0.008), z) for x, z in ((-0.045, -0.208), (0.0, -0.216), (0.045, -0.21))],
                          [0.006, 0.015, 0.006], M['labio'], lados=8, padre=cab),
                 geo.tubo('boca_linea', [(bx + x, _cara(bx + x, z, 0.021), z) for x, z in ((-0.062, -0.196), (0.0, -0.201), (0.065, -0.203))],
                          [0.002, 0.004, 0.002], M['tinta'], lados=5, padre=cab)]

    # ---- brazos -----------------------------------------------------------------------
    LB, LA = 0.30, 0.34
    P['brazos'] = {}
    for s in (-1, 1):
        hom = geo.vacio('hombro', (s * 0.205, 0, 0.44), cadera)

        def arr_m(t, a):
            return 1 + 0.07 * math.sin(a * 4 + t * 11) * t
        geo.tubo('manga', [(0, 0, 0.02), (0, 0, -LB * 0.5), (0, 0, -LB * 0.85)], [0.092, 0.086, 0.088], M['blusa'], lados=12, padre=hom, arruga=arr_m, tapa=0.4)
        geo.toro('puno', 0.082, 0.03, M['blusa'], padre=hom, pos=(0, 0, -LB * 0.85), esc=(1, 1, 1.6), seg=14)
        codo = geo.vacio('codo', (0, 0, -LB), hom)
        geo.esfera('codo_p', 0.062, mat=M['piel'], padre=codo, sub=2)
        geo.tubo('antebrazo', [(0, 0, 0.0), (0, 0, -LA * 0.5), (0, 0, -LA)], [0.06, 0.056, 0.045], M['piel'], lados=10, padre=codo)
        P['brazos'][s] = dict(hombro=hom, codo=codo)

    # brazo sobre el escritorio (lado -x)
    b = P['brazos'][-1]
    muneca = (-0.02, -0.50, 0.855)
    geo.apuntar(b['hombro'], W((-0.36, -0.20, 0.835)))
    geo.apuntar(b['codo'], W(muneca))
    m = geo.vacio('mano_mesa', muneca, raiz, rot=(0, 0, -1.25))
    geo.esfera('palma', 1, esc=(0.075, 0.09, 0.035), pos=(0, -0.07, 0.0), mat=M['piel'], padre=m, sub=3)
    for i in range(4):
        geo.tubo('dedo', [(-0.05 + i * 0.033, -0.13, 0.0), (-0.055 + i * 0.037, -0.20 - 0.02 * (i in (1, 2)), -0.005), (-0.058 + i * 0.039, -0.245 - 0.025 * (i in (1, 2)), -0.02)],
                 [0.02, 0.019, 0.015], M['piel'], lados=8, padre=m)
    geo.tubo('pulgar', [(0.06, -0.05, 0.0), (0.10, -0.10, -0.005), (0.105, -0.15, -0.015)], [0.022, 0.02, 0.016], M['piel'], lados=8, padre=m)
    b['mano'] = m

    # brazo con el celular en la oreja (lado +x)
    b = P['brazos'][1]
    import bpy
    bpy.context.view_layer.update()
    oreja = raiz.matrix_world.inverted() @ (cab.matrix_world @ Vector((0.30, -0.02, -0.03)))
    muneca = (oreja.x + 0.07, oreja.y + 0.02, oreja.z - 0.19)
    geo.apuntar(b['hombro'], W((0.43, -0.20, 0.98)))
    geo.apuntar(b['codo'], W(muneca))
    m = geo.vacio('mano_celular', oreja, raiz, rot=(0.25, 0.25, giro_cabeza))
    cel = geo.vacio('celular', (0.0, 0.0, 0.03), m, rot=(0.0, 0.0, 0.0))
    geo.caja('cel', (0.028, 0.16, 0.32), (0, 0, 0), M['cel'], padre=cel, bisel=0.012)
    geo.caja('isla', (0.012, 0.06, 0.08), (0.016, 0.03, 0.09), M['tinta'], padre=cel, bisel=0.005)
    geo.esfera('dorso', 1, esc=(0.04, 0.075, 0.085), pos=(0.045, 0.0, -0.10), mat=M['piel'], padre=m, sub=3)
    for i in range(4):
        y = 0.055 - i * 0.037
        geo.tubo('dedo', [(0.05, y, -0.07), (0.04, y - 0.005, 0.0), (0.028, y - 0.012, 0.055 + 0.012 * (i in (1, 2)))], [0.02, 0.019, 0.015], M['piel'], lados=8, padre=m)
    geo.tubo('pulgar', [(0.03, 0.07, -0.11), (0.0, 0.10, -0.06), (-0.012, 0.095, 0.0)], [0.022, 0.02, 0.016], M['piel'], lados=8, padre=m)
    b['mano'] = m
    P['celular'] = cel
    return P
