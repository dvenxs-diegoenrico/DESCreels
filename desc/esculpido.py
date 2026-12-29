"""Personajes esculpidos: malla con la ilustración pintada encima (modelos/*.blend + *.png).
Alto 1, base en z=0, de frente a -Y. El dibujo ya trae su propia tinta y sombra."""
import bpy, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_n = [0]


def material(nombre, brilla=False):
    m = bpy.data.materials.new('esc_' + nombre)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    for x in list(N):
        N.remove(x)
    out, dif = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeBsdfDiffuse')
    L.new(dif.outputs[0], out.inputs[0])
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'dibujo'
    im = N.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(os.path.join(RAIZ, 'modelos', nombre + '.png'), check_existing=True)
    im.image.colorspace_settings.name = 'Non-Color'; im.interpolation = 'Cubic'
    L.new(uv.outputs[0], im.inputs[0])
    pin = N.new('ShaderNodeAttribute'); pin.attribute_name = 'pintura'
    dir_ = N.new('ShaderNodeAttribute'); dir_.attribute_name = 'directo'
    paso = N.new('ShaderNodeMath'); paso.operation = 'GREATER_THAN'; paso.inputs[1].default_value = 0.97
    L.new(dir_.outputs['Fac'], paso.inputs[0])
    mz = N.new('ShaderNodeMix'); mz.data_type = 'RGBA'
    L.new(paso.outputs[0], mz.inputs[0]); L.new(pin.outputs['Color'], mz.inputs[6]); L.new(im.outputs[0], mz.inputs[7])
    _n[0] += 1
    for aov, val in (('col', None), ('aux', ((_n[0] * 0.391) % 1.0, 0, 0, 1)), ('lin', (0, 1, float(brilla), 1))):    # G: pieza ya dibujada. B: sus celdas rosas brillan
        a = N.new('ShaderNodeOutputAOV'); a.aov_name = aov
        if val is None:
            L.new(mz.outputs[2], a.inputs['Color'])
        else:
            a.inputs['Color'].default_value = val
    return m


def traer(nombre, pos=(0, 0, 0), alto=1.0, giro=0.0, brilla=False):
    with bpy.data.libraries.load(os.path.join(RAIZ, 'modelos', nombre + '.blend')) as (d, h):
        h.objects = [nombre]
    o = h.objects[0]
    bpy.context.scene.collection.objects.link(o)
    o.location, o.scale, o.rotation_euler = pos, (alto,) * 3, (0, 0, giro)
    o.data.materials.append(material(nombre, brilla))
    return o


def gesto(o, mov):
    """Mueve zonas de la malla; la pintura viaja con ella. mov: (x, z, dx, dz, radio) en coordenadas del modelo, solo al frente."""
    import numpy as np
    n = len(o.data.vertices); V = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); B = V.copy()
    for x, z, dx, dz, r in mov:
        r = r if hasattr(r, '__len__') else (r, r)
        cerca = ((B[:, 0] - x) / r[0]) ** 2 + ((B[:, 2] - z) / r[1]) ** 2
        zona = cerca < 1
        if not zona.any(): continue
        fondo = B[zona, 1].min() + .13; w = np.exp(-cerca * 1.6) * (B[:, 1] < fondo) * np.clip((4 - cerca) / 3, 0, 1)
        V[:, 0] += dx * w; V[:, 2] += dz * w
    o.data.vertices.foreach_set('co', V.ravel()); o.data.update()
