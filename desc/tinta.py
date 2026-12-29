"""El look: sombreado plano en pasos, trazo de tinta irregular, semitonos en la sombra,
desfase de impresión y grano de papel. Trabaja sobre los pases que entrega render.py.
`pose` cambia el pulso del trazo: úsalo igual para los dos cuadros de una misma pose."""
import numpy as np
from scipy import ndimage as ndi
from PIL import Image


def _ruido(shape, escala, rng, oct=1):
    h, w = shape
    out = np.zeros(shape, np.float32)
    amp, tot = 1.0, 0.0
    for o in range(oct):
        e = max(2.0, escala / (2 ** o))
        gh, gw = int(h / e) + 3, int(w / e) + 3
        g = rng.random((gh, gw)).astype(np.float32)
        out += amp * ndi.zoom(g, (h / (gh - 2), w / (gw - 2)), order=3)[:h, :w]
        tot += amp
        amp *= 0.5
    return out / tot


def _paso(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def _borde_max(a, r=1):
    return ndi.maximum_filter(a, size=2 * r + 1) - ndi.minimum_filter(a, size=2 * r + 1)


def acabar(p, pose=0, fondo=(0.957, 0.945, 0.918), sombra=(0.36, 0.24, 0.62),
           luz_alta=0.44, luz_baja=0.22, trazo=1.0, punto=13.0, desfase=0.8, grano=1.0,
           rosa=(0.894, 0.0, 0.486), semilla=7, calido=0.0, mancha=0.0, pliegue=0.24, pleno=0.80):
    """p: pases. Devuelve imagen RGB uint8."""
    H, W = p['luz'].shape
    k = W / 1080.0                      # todo el trazo se mide para 1080 de ancho
    rng = np.random.default_rng(semilla * 1000 + pose)
    rng_fijo = np.random.default_rng(semilla)

    alfa = np.clip(p['alfa'], 0, 1)
    col = np.clip(p['col'], 0, 1)
    ident, brillo, plano = p['aux'][..., 0], np.clip(p['aux'][..., 1], 0, 1), p['aux'][..., 2]
    col = col * alfa[..., None] + np.array(fondo, np.float32) * (1 - alfa[..., None])

    if mancha:                      # textura pintada: manchas suaves y motas sobre el color
        mo = (_ruido((H, W), 60 * k, rng_fijo, 3) - 0.5) * 0.16 + (_ruido((H, W), 5 * k, rng_fijo) - 0.5) * 0.10
        col = np.clip(col * (1 + mancha * mo[..., None] * (1 - plano[..., None] * 0.5)), 0, 1)

    # ---- 1. Luz en pasos -------------------------------------------------
    luz = ndi.gaussian_filter(p['luz'], 1.1 * k)
    luz = np.where(alfa < 0.5, 1.0, luz)
    luz = np.maximum(luz, np.maximum(plano, brillo))
    borde_mano = (_ruido((H, W), 26 * k, rng, 2) - 0.5) * 0.05     # el corte de sombra tiembla
    oscuro = 1 - _paso(luz + borde_mano, luz_baja - 0.012, luz_baja + 0.012)   # sombra plena
    medio = 1 - _paso(luz + borde_mano, luz_alta - 0.012, luz_alta + 0.012)    # zona de puntos

    # ---- 2. Semitonos ----------------------------------------------------
    ang = np.deg2rad(24)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    paso_p = punto * k
    u = (xx * np.cos(ang) + yy * np.sin(ang)) / paso_p
    v = (-xx * np.sin(ang) + yy * np.cos(ang)) / paso_p
    d = np.hypot(u - np.round(u), v - np.round(v))
    grad = np.clip((luz_alta - luz) / (luz_alta - luz_baja + 1e-6), 0, 1)
    radio = 0.26 + 0.20 * grad
    puntos = (1 - _paso(d, radio - 0.07, radio + 0.07)) * medio
    cobertura = np.maximum(puntos, oscuro)

    tinte = np.array(sombra, np.float32)
    col_sombra = col * (0.38 + 0.62 * tinte) * 0.92
    img = col * (1 - cobertura[..., None]) + col_sombra * cobertura[..., None]
    if calido:                      # sol de la tarde: lo iluminado se entibia, y un paso más claro donde pega de lleno
        tib = np.array((1.03, 0.955, 0.83), np.float32)
        img = img * (1 - calido * (1 - cobertura[..., None]) * (1 - tib))
        pleno = _paso(luz + borde_mano, pleno, pleno + 0.03) * (1 - np.clip(plano + brillo, 0, 1))
        img = img + calido * pleno[..., None] * (1 - img) * np.array((0.50, 0.40, 0.14), np.float32)
    # segundo paso: puntos más oscuros dentro de la sombra plena
    u2, v2 = u + 0.5, v + 0.5
    d2 = np.hypot(u2 - np.round(u2), v2 - np.round(v2))
    hondo = 1 - _paso(luz + borde_mano, luz_baja * 0.45 - 0.01, luz_baja * 0.45 + 0.01)
    p2 = (1 - _paso(d2, 0.20, 0.30)) * hondo
    img = img * (1 - 0.45 * p2[..., None]) + (col_sombra * 0.55) * (0.45 * p2[..., None])

    # ---- 3. Brillo de las celdas con error --------------------------------
    if brillo.max() > 0.05:
        halo = ndi.gaussian_filter(brillo, 16 * k) * 1.6 + ndi.gaussian_filter(brillo, 5 * k) * 0.6
        halo = np.clip(halo, 0, 1)[..., None] * 0.75
        img = 1 - (1 - img) * (1 - np.array(rosa, np.float32) * halo)

    # ---- 4. Desfase de impresión (cian y magenta corridos) -----------------
    if desfase:
        cmy = 1 - img
        dx = desfase * k
        cmy[..., 0] = ndi.shift(cmy[..., 0], (-1.5 * dx, 3.5 * dx), order=1, mode='nearest')
        cmy[..., 1] = ndi.shift(cmy[..., 1], (2.0 * dx, -3.0 * dx), order=1, mode='nearest')
        img = 1 - cmy

    # ---- 5. Trazo de tinta ------------------------------------------------
    z = np.where(alfa > 0.5, p['z'], p['z'][alfa > 0.5].max() * 1.5 if (alfa > 0.5).any() else 1.0)
    lz = np.log(np.maximum(z, 1e-3))
    lap = np.abs(ndi.laplace(lz))
    e_sil = (_borde_max(ident) > 0.012) | (lap > 0.012) | (_borde_max(alfa) > 0.3)
    n = p['normal']
    dn = np.zeros((H, W), np.float32)
    for ax, sh in ((0, 1), (1, 1)):
        dn = np.maximum(dn, 1 - (n * np.roll(n, sh, axis=ax)).sum(-1))
    dn[0, :] = 0
    dn[:, 0] = 0
    e_plie = (dn > pliegue) & (alfa > 0.5) & ~e_sil

    def linea(e, grueso, vario, escala):
        dist = ndi.distance_transform_edt(~e)
        g = grueso * k * (1 + vario * (_ruido((H, W), escala * k, rng, 2) - 0.5) * 2
                          + 0.35 * (_ruido((H, W), 9 * k, rng) - 0.5))
        return 1 - _paso(dist, g - 0.7, g + 0.7)

    tinta = np.maximum(linea(e_sil, 2.6 * trazo, 0.62, 70), linea(e_plie, 1.15 * trazo, 0.75, 45))
    # temblor de la mano: el trazo se corre un poco, distinto en cada pose
    amp = 2.2 * k
    ox = (_ruido((H, W), 38 * k, rng, 2) - 0.5) * 2 * amp
    oy = (_ruido((H, W), 38 * k, rng, 2) - 0.5) * 2 * amp
    tinta = ndi.map_coordinates(tinta, [yy + oy, xx + ox], order=1, mode='nearest')
    # tinta seca: pequeños huecos en el trazo
    seco = _paso(_ruido((H, W), 2.2 * k, rng), 0.16, 0.30)
    tinta = np.clip(tinta * (0.55 + 0.45 * seco) * 1.15, 0, 1)
    negro = np.array((0.04, 0.035, 0.05), np.float32)
    img = img * (1 - tinta[..., None]) + negro * tinta[..., None]

    # ---- 6. Papel ---------------------------------------------------------
    if grano:
        fino = rng_fijo.normal(0, 1, (H, W)).astype(np.float32)
        fino = ndi.gaussian_filter(fino, 0.7 * k)
        fibra = ndi.gaussian_filter(rng_fijo.normal(0, 1, (H, W)).astype(np.float32), (0.6 * k, 7 * k))
        mancha = _ruido((H, W), 220 * k, rng_fijo, 3) - 0.5
        papel = 1 + grano * (0.04 * fino + 0.04 * fibra + 0.045 * mancha)
        img = img * papel[..., None] * np.array((1.0, 0.99, 0.965), np.float32)
        img = 0.03 + img * 0.97
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def guardar(arr, ruta):
    Image.fromarray(arr).save(ruta)
