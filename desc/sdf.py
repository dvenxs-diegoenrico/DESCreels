"""Esculpido por fórmulas: cada pieza es un sólido continuo, con las formas fundidas entre sí."""
import bpy, numpy as np
from scipy.interpolate import PchipInterpolator as Pc
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from .mat import rgb


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def paso(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def elip(P, c, r):
    q = (P - np.array(c, np.float32)) / np.array(r, np.float32)
    k0 = np.sqrt((q * q).sum(-1)); k1 = np.sqrt(((q / np.array(r, np.float32)) ** 2).sum(-1)) + 1e-6
    return k0 * (k0 - 1) / k1


def tubo(P, pts, radios, esc=(1, 1, 1)):
    pts = np.array(pts, float); n = len(pts); t = np.linspace(0, 1, n); q = np.linspace(0, 1, 160); e = np.array(esc)
    C = np.stack([Pc(t, pts[:, k])(q) if n > 2 else np.interp(q, t, pts[:, k]) for k in range(3)], 1)
    r = np.interp(q, np.linspace(0, 1, len(radios)), radios)
    d, i = cKDTree(C * e).query(P.reshape(-1, 3) * e, workers=-1)
    return (d - r[i]).reshape(P.shape[:-1]).astype(np.float32)


def pieza(nombre, f, caja, h, color, padre=None, suave=.8, pinta=None, material=None):
    """f(P) distancia con signo. color: hex. pinta(V, N, C) retoca el color por punto."""
    ejes = [np.arange(a, b + h, h, dtype=np.float32) for a, b in caja]
    P = np.stack(np.meshgrid(*ejes, indexing='ij'), -1)
    d = gf(f(P), suave)
    d = np.pad(d, 1, constant_values=5.)
    V, T, _, _ = marching_cubes(d, 0.)
    V = (V - 1) * h + np.array([e[0] for e in ejes])
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(V.tolist(), [], T.tolist())      # el orden de marching_cubes ya mira hacia afuera
    me.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
    me.update()
    N = np.empty(len(V) * 3, np.float32); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    C = np.tile(np.array(rgb(color), np.float32), (len(V), 1))
    if pinta:
        C = np.clip(pinta(V, N, C), 0, 1)
    ca = me.color_attributes.new('pintura', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(ob)
    if padre:
        ob.parent = padre
    me.materials.append(material or mat_pintado())
    return ob


def mat_pintado(una_pieza=None):
    """Color por punto. una_pieza: número fijo de identidad, para que varias piezas no se separen con contorno."""
    m = bpy.data.materials.new('pintado'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    for x in list(N): N.remove(x)
    o, d = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeBsdfDiffuse'); L.new(d.outputs[0], o.inputs[0])
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'pintura'
    c = N.new('ShaderNodeOutputAOV'); c.aov_name = 'col'; L.new(a.outputs['Color'], c.inputs['Color'])
    x = N.new('ShaderNodeOutputAOV'); x.aov_name = 'aux'
    if una_pieza is None:
        i, k = N.new('ShaderNodeObjectInfo'), N.new('ShaderNodeCombineColor'); L.new(i.outputs['Random'], k.inputs[0]); L.new(k.outputs[0], x.inputs['Color'])
    else:
        x.inputs['Color'].default_value = (una_pieza, 0, 0, 1)
    l = N.new('ShaderNodeOutputAOV'); l.aov_name = 'lin'; l.inputs['Color'].default_value = (0, 0, 0, 1)
    return m
