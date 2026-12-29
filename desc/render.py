"""Escena, cámara, luz y pases de render. Todo sale a un EXR que lee tinta.py."""
import bpy, math, os
import numpy as np
import OpenEXR
from mathutils import Vector


def nueva(ancho=1080, alto=1920, muestras=32, ambiente=0.22):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    r = s.render
    r.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = muestras
    s.cycles.use_denoising = False
    s.cycles.use_adaptive_sampling = False
    s.cycles.max_bounces = 1
    r.resolution_x, r.resolution_y, r.resolution_percentage = ancho, alto, 100
    r.film_transparent = True
    s.view_settings.view_transform = 'Standard'
    vl = s.view_layers[0]
    vl.use_pass_z = True
    vl.use_pass_normal = True
    vl.lightgroups.add(name='contra')
    for n in ('col', 'aux', 'lin'):
        a = vl.aovs.add()
        a.name, a.type = n, 'COLOR'
    w = bpy.data.worlds.new('mundo')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = ambiente
    s.world = w
    ims = r.image_settings
    ims.media_type = 'MULTI_LAYER_IMAGE'
    ims.file_format = 'OPEN_EXR_MULTILAYER'
    ims.color_depth = '32'
    return s


def camara(pos, mira, lente=50):
    cd = bpy.data.cameras.new('cam')
    cd.lens = lente
    ob = bpy.data.objects.new('cam', cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    d = Vector(mira) - Vector(pos)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = ob
    return ob


def sol(direccion=(0.5, 0.6, -1), fuerza=3.2, angulo=2.0):
    ld = bpy.data.lights.new('sol', 'SUN')
    ld.energy = fuerza
    ld.angle = math.radians(angulo)
    ob = bpy.data.objects.new('sol', ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(direccion).to_track_quat('-Z', 'Y').to_euler()
    return ob


def render(ruta_exr):
    """Renderiza y devuelve los pases como arreglos de numpy."""
    s = bpy.context.scene
    s.render.filepath = ruta_exr
    bpy.ops.render.render(write_still=True)
    return leer(ruta_exr)


def leer(ruta_exr):
    f = OpenEXR.File(ruta_exr, separate_channels=True)
    ch = {}
    for p in f.parts:
        ch.update(p.channels)

    def c(n):
        return np.asarray(ch['ViewLayer.' + n].pixels, dtype=np.float32)

    comb = np.stack([c('Combined.R'), c('Combined.G'), c('Combined.B')], -1).mean(-1)
    if 'ViewLayer.Combined_contra.R' in ch:
        comb = comb - np.stack([c('Combined_contra.R'), c('Combined_contra.G'), c('Combined_contra.B')], -1).mean(-1)
    return dict(
        luz=comb,
        alfa=c('Combined.A'),
        col=np.stack([c('col.R'), c('col.G'), c('col.B')], -1),
        aux=np.stack([c('aux.R'), c('aux.G'), c('aux.B')], -1),
        normal=np.stack([c('Normal.X'), c('Normal.Y'), c('Normal.Z')], -1),
        z=c('Depth.Z'),
        lin=np.stack([c('lin.R'), c('lin.G'), c('lin.B')], -1) if 'ViewLayer.lin.R' in ch else None,
        contra=np.stack([c('Combined_contra.R'), c('Combined_contra.G'), c('Combined_contra.B')], -1).mean(-1)
        if 'ViewLayer.Combined_contra.R' in ch else None,
    )


def luz_ventana(pos=(-7.0, -2.0, 6.5), mira=(-0.9, -3.0, 0.3), fuerza=4200, cono=26, col=3, fil=4):
    """Foco que hace de ventana fuera de cuadro: deja parches de luz con la sombra de los barrotes."""
    import bpy, math
    from . import geo
    from mathutils import Vector
    ld = bpy.data.lights.new('ventana', 'SPOT')
    ld.energy, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = fuerza, math.radians(cono), 0.0, 0.02
    ob = bpy.data.objects.new('ventana', ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    d = (Vector(mira) - Vector(pos)).normalized()
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    r = geo.vacio('gobo', Vector(pos) + d * 2.0, rot=d.to_track_quat('Z', 'Y').to_euler())
    an, al = 0.60, 0.80
    piezas = [geo.caja('g', (3, 1, 0.01), (0, al / 2 + 0.5, 0), padre=r), geo.caja('g', (3, 1, 0.01), (0, -al / 2 - 0.5, 0), padre=r),
              geo.caja('g', (1, al, 0.01), (an / 2 + 0.5, 0, 0), padre=r), geo.caja('g', (1, al, 0.01), (-an / 2 - 0.5, 0, 0), padre=r)]
    for i in range(1, col):
        piezas.append(geo.caja('g', (0.045, al, 0.01), (-an / 2 + an * i / col, 0, 0), padre=r))
    for j in range(1, fil):
        piezas.append(geo.caja('g', (an, 0.045, 0.01), (0, -al / 2 + al * j / fil, 0), padre=r))
    for o in piezas:
        o.visible_camera = False
    return ob


def contraluz(direccion=(-0.6, -0.5, -0.45), fuerza=4.0):
    """Luz de contorno: llega desde atrás y solo dibuja un filo en los bordes. Va en su propio grupo de luz."""
    ob = sol(direccion, fuerza, angulo=1.0)
    ob.name = 'contra'
    ob.lightgroup = 'contra'
    return ob
