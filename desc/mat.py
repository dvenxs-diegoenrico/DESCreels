"""Materiales. La luz se calcula sobre blanco; el color plano viaja en el pase 'col'
y la identidad de cada pieza (para el trazo) en 'aux'. El sombreado final lo hace tinta.py."""
import bpy

# Paleta de la campaña
CREMA = '#F4F1EA'
NARANJA = '#FF8A00'
ROSA = '#E4007C'
NEGRO = '#0A0A0A'
MORADO = '#3B1E5E'
AZUL = '#1D3FBB'

_n = [0]


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mat(nombre, color=CREMA, brillo=0.0, tex=None, tex_brillo=None, plano=0.0, una_pieza=False, tex_lin=None, linea=0.0):
    """color: hex. brillo: 0 a 1, la pieza 'se enciende' (celdas con error).
    tex: imagen para el color, por UV. plano=1 ignora la luz (ojos, pantallas).
    tex_lin: imagen en grises con trazos dibujados que se entintan. linea=1: la pieza entera es un trazo de tinta.
    una_pieza: todas las piezas con este material comparten contorno (sin trazo entre ellas)."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (0.8, 0.8, 0.8, 1)
    nt.links.new(dif.outputs[0], out.inputs[0])

    aov = nt.nodes.new('ShaderNodeOutputAOV')
    aov.aov_name = 'col'
    if tex:
        it = nt.nodes.new('ShaderNodeTexImage')
        it.image = bpy.data.images.load(tex, check_existing=True)
        it.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(it.outputs['Color'], aov.inputs['Color'])
    else:
        aov.inputs['Color'].default_value = (*rgb(color), 1)

    _n[0] += 1
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    suma = nt.nodes.new('ShaderNodeMath')
    suma.operation = 'ADD'
    suma.inputs[1].default_value = (_n[0] * 0.137) % 1.0
    if not una_pieza:
        nt.links.new(oi.outputs['Random'], suma.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath')
    fr.operation = 'FRACT'
    nt.links.new(suma.outputs[0], fr.inputs[0])
    comb = nt.nodes.new('ShaderNodeCombineColor')
    nt.links.new(fr.outputs[0], comb.inputs[0])
    if tex_brillo:
        ib = nt.nodes.new('ShaderNodeTexImage')
        ib.image = bpy.data.images.load(tex_brillo, check_existing=True)
        ib.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(ib.outputs['Color'], comb.inputs[1])
    else:
        comb.inputs[1].default_value = brillo
    comb.inputs[2].default_value = plano
    aux = nt.nodes.new('ShaderNodeOutputAOV')
    aux.aov_name = 'aux'
    nt.links.new(comb.outputs[0], aux.inputs['Color'])
    lin = nt.nodes.new('ShaderNodeOutputAOV')
    lin.aov_name = 'lin'
    if tex_lin:
        il = nt.nodes.new('ShaderNodeTexImage')
        il.image = bpy.data.images.load(tex_lin, check_existing=True)
        il.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(il.outputs['Color'], lin.inputs['Color'])
    else:
        lin.inputs['Color'].default_value = (linea, linea, linea, 1)
    return m


_tinta = {}


def tinta():
    """Material para trazos dibujados en 3D (pliegues, pestañas, rayas): se funden con el contorno."""
    if 'm' not in _tinta or _tinta['m'].name not in bpy.data.materials:
        _tinta['m'] = mat('tinta_3d', NEGRO, linea=1.0, una_pieza=True)
    return _tinta['m']
