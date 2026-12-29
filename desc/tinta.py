"""El look: híbrido de 3D e ilustración. Luz en pasos con sombras de color, semitonos, rayado a mano,
luz de contorno, trazo de tinta irregular, desfase de impresión que crece con la distancia y grano de papel.
Trabaja sobre los pases de render.py. `pose` cambia el pulso del trazo: igual para los cuadros de una misma pose."""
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


def _hsv(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn + 1e-9
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6.0
    return h % 1.0, np.where(mx > 0, (mx - mn) / (mx + 1e-9), 0), mx


def _rgb(h, s, v):
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1)


def color_sombra(col, tono=0.77, giro=0.30, sat=1.25, val=0.60, tinte=(0.66, 0.50, 0.86), mezcla=0.45):
    """La sombra no es el color más negro: gira hacia el violeta y se satura."""
    h, s, v = _hsv(col)
    dh = ((tono - h + 0.5) % 1.0) - 0.5
    a = _rgb((h + dh * giro) % 1.0, np.clip(s * sat + 0.06, 0, 1), v * val)
    b = col * np.array(tinte, np.float32)
    return a * (1 - mezcla) + b * mezcla


def acabar(p, pose=0, fondo=(0.957, 0.945, 0.918), luz_alta=0.40, luz_baja=0.16, trazo=1.0, punto=11.0,
           desfase=1.0, grano=1.0, rosa=(0.894, 0.0, 0.486), semilla=7, calido=0.6, mancha=1.0, pliegue=0.12,
           pleno=None, foco=None, hondo=None, contra_color=(1.0, 0.80, 0.50), contra_umbral=0.30, rayado=1.0,
           sombra=None, rayos=None):
    """p: pases. foco: distancia nítida (por defecto, lo más cercano). Devuelve imagen RGB uint8."""
    H, W = p['luz'].shape
    k = W / 1080.0
    rng = np.random.default_rng(semilla * 1000 + pose)
    fijo = np.random.default_rng(semilla)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    alfa = np.clip(p['alfa'], 0, 1)
    col = np.clip(p['col'], 0, 1)
    ident, brillo, plano = p['aux'][..., 0], np.clip(p['aux'][..., 1], 0, 1), np.clip(p['aux'][..., 2], 0, 1)
    col = col * alfa[..., None] + np.array(fondo, np.float32) * (1 - alfa[..., None])
    solido = alfa > 0.5
    z = np.where(solido, p['z'], p['z'][solido].max() if solido.any() else 1.0)
    foco = foco or float(np.percentile(z[solido], 12))
    hondo = hondo or float(np.percentile(z[solido], 97))
    lejos = np.clip((z - foco) / max(hondo - foco, 1e-3), 0, 1)          # 0 en foco, 1 al fondo

    if mancha:                      # textura pintada: manchas suaves y motas sobre el color
        mo = (_ruido((H, W), 70 * k, fijo, 3) - 0.5) * 0.14 + (_ruido((H, W), 5 * k, fijo) - 0.5) * 0.07
        col = np.clip(col * (1 + mancha * mo[..., None] * (1 - plano[..., None] * 0.6)), 0, 1)

    ya = np.clip(p['lin'][..., 1] * (1 - np.clip(p['lin'][..., 0], 0, 1)), 0, 1) if p.get('lin') is not None else np.zeros((H, W), np.float32)   # piezas ya pintadas

    if p.get('lin') is not None and p['lin'][..., 2].max() > .5:        # celdas rosas de la criatura: se encienden
        r_, g_, b_ = col[..., 0], col[..., 1], col[..., 2]
        celda = _paso(r_ - g_, .38, .55) * _paso(b_ - g_, .16, .30) * (p['lin'][..., 2] > .5)
        celda = ndi.grey_opening(celda, size=(max(2, int(7 * k)),) * 2)
        brillo = np.maximum(brillo, ndi.gaussian_filter(celda, 1.0 * k)); col = col * (1 - celda[..., None]) + np.array((1.0, .10, .56), np.float32) * celda[..., None]

    # ---- 1. Luz en pasos, sombra de color -------------------------------------
    luz = ndi.gaussian_filter(p['luz'], 1.0 * k)
    luz = np.where(solido, luz, 1.0)
    luz = np.maximum(luz, np.maximum(plano, brillo))
    mano = (_ruido((H, W), 30 * k, rng, 2) - 0.5) * 0.045
    en_sombra = 1 - _paso(luz + mano, luz_alta - 0.01, luz_alta + 0.01)
    som = color_sombra(col) if sombra is None else col * (0.38 + 0.62 * np.array(sombra, np.float32)) * 0.92
    lit = col
    if calido:
        lit = col * (1 - calido * (1 - np.array((1.03, 0.965, 0.86), np.float32)))
    img = lit * (1 - en_sombra[..., None]) + som * en_sombra[..., None]

    som = som * (1 - 0.48 * ya[..., None]) + col * 0.48 * ya[..., None]
    img = lit * (1 - en_sombra[..., None]) + som * en_sombra[..., None]

    # ---- 2. Semitonos en la orilla de la sombra y puntos dentro ------------------
    ang = np.deg2rad(24)
    pp = punto * k
    u = (xx * np.cos(ang) + yy * np.sin(ang)) / pp
    v = (-xx * np.sin(ang) + yy * np.cos(ang)) / pp
    d = np.hypot(u - np.round(u), v - np.round(v))
    ancho = 0.16
    t = np.clip((luz_alta + ancho - (luz + mano)) / ancho, 0, 1) * (1 - en_sombra)     # franja del lado iluminado
    r = 0.56 * np.sqrt(t)
    dots = (1 - _paso(d, r - 0.06, r + 0.06)) * (t > 0.02)
    img = img * (1 - dots[..., None]) + som * dots[..., None]
    d2 = np.hypot(u + 0.5 - np.round(u + 0.5), v + 0.5 - np.round(v + 0.5))
    dentro = (1 - _paso(d2, 0.17, 0.25)) * en_sombra * 0.33
    img = img * (1 - dentro[..., None]) + (som * 0.72) * dentro[..., None]

    # ---- 3. Rayado a mano en lo más oscuro ---------------------------------------
    if rayado:
        hondo_m = 1 - _paso(luz + mano, luz_baja - 0.012, luz_baja + 0.012)
        a2 = np.deg2rad(-38)
        w = (xx * np.cos(a2) + yy * np.sin(a2)) + (_ruido((H, W), 60 * k, rng, 2) - 0.5) * 9 * k
        a_lo = (-xx * np.sin(a2) + yy * np.cos(a2))
        paso_r = 8.5 * k
        fr = np.abs((w / paso_r) % 1.0 - 0.5) * 2
        gr = 0.30 + 0.25 * _ruido((H, W), 40 * k, rng)
        raya = (1 - _paso(fr, gr - 0.12, gr + 0.12))
        corte = _paso(_ruido((H, W), 26 * k, rng, 2), 0.36, 0.44)              # las rayas se interrumpen
        raya = raya * corte * hondo_m * rayado * 0.8
        img = img * (1 - raya[..., None]) + (som * 0.55) * raya[..., None]

    # ---- 4. Luz plena (parches de sol) y contraluz ----------------------------------
    if pleno:
        pl = _paso(luz + mano, pleno, pleno + 0.03) * (1 - np.clip(plano + brillo, 0, 1))
        img = img + pl[..., None] * (1 - img) * np.array((0.50, 0.40, 0.14), np.float32)
    if p.get('contra') is not None and contra_color is not None:
        c = ndi.gaussian_filter(p['contra'], 0.8 * k)
        nrm = p['normal']
        rasante = (np.abs(nrm[..., 1]) < 0.62) & (nrm[..., 2] < 0.8)       # solo donde la forma se voltea
        filo = _paso(c + mano, contra_umbral - 0.02, contra_umbral + 0.02) * solido * rasante
        orilla = ndi.distance_transform_edt(_borde_max(ident) < 0.012) < 11 * k * (0.6 + _ruido((H, W), 50 * k, rng, 2))
        filo = filo * np.where(ya > .5, orilla, 1.0)
        cc = np.clip(col * 0.35 + np.array(contra_color, np.float32) * 0.78, 0, 1)
        img = img * (1 - filo[..., None]) + cc * filo[..., None]

    # ---- 5. Brillo de las celdas con error ------------------------------------------
    if brillo.max() > 0.05:
        halo = ndi.gaussian_filter(brillo, 18 * k) * 1.5 + ndi.gaussian_filter(brillo, 5 * k) * 0.6
        halo = np.clip(halo, 0, 1)[..., None] * 0.7
        img = 1 - (1 - img) * (1 - np.array(rosa, np.float32) * halo)

    # ---- 6. Desfase de impresión: crece con la distancia al foco ----------------------
    if desfase:
        cmy = 1 - np.clip(img, 0, 1)
        s = desfase * k * (1.2 + 6.5 * lejos ** 1.3)
        cmy[..., 0] = ndi.map_coordinates(cmy[..., 0], [yy + 0.35 * s, xx - s], order=1, mode='nearest')
        cmy[..., 1] = ndi.map_coordinates(cmy[..., 1], [yy - 0.45 * s, xx + 0.8 * s], order=1, mode='nearest')
        img = 1 - cmy

    # ---- 7. Trazo de tinta ---------------------------------------------------------------
    lz = np.log(np.maximum(z, 1e-3))
    lap = np.abs(ndi.laplace(lz))
    e_sil = (_borde_max(ident) > 0.012) | (lap > 0.012) | (_borde_max(alfa) > 0.3)
    n = p['normal']
    dn = np.zeros((H, W), np.float32)
    for ax in (0, 1):
        dn = np.maximum(dn, 1 - (n * np.roll(n, 1, axis=ax)).sum(-1))
    dn[0, :] = 0
    dn[:, 0] = 0
    e_plie = (dn > pliegue) & solido & ~e_sil & (ya < .5)
    cerca = np.clip((foco / z), 0.42, 1.2) ** 0.9                           # lo lejano se dibuja más fino

    def linea(e, grueso, vario, escala):
        dist = ndi.distance_transform_edt(~e)
        g = grueso * k * cerca * (1 + vario * (_ruido((H, W), escala * k, rng, 2) - 0.5) * 2
                                  + 0.3 * (_ruido((H, W), 9 * k, rng) - 0.5))
        return 1 - _paso(dist, g - 0.7, g + 0.7)

    tinta = np.maximum(linea(e_sil, 2.7 * trazo, 0.7, 80), linea(e_plie, 1.0 * trazo, 0.8, 45))
    if p.get('lin') is not None:
        dib = ndi.gaussian_filter(np.clip(p['lin'][..., 0], 0, 1), 0.6 * k)
        gr = 0.5 + 0.22 * (_ruido((H, W), 30 * k, rng, 2) - 0.5)
        tinta = np.maximum(tinta, _paso(dib, gr - 0.2, gr + 0.2))
    if ya.any():                    # la linea oscura de la ilustracion se entinta y engorda
        lum = col.mean(-1); base = ndi.gaussian_filter(lum, 7 * k)
        raya_d = _paso(base - lum, 0.09, 0.18) * (base > 0.26) * (1 - _paso(lum, 0.24, 0.33)) * (col[..., 2] < col[..., 0] + 0.05) * ya
        raya_d = ndi.gaussian_filter(ndi.grey_dilation(raya_d, size=(max(1, int(2.4 * k)),) * 2), 0.6 * k)
        tinta = np.maximum(tinta, _paso(raya_d, 0.25, 0.6) * 0.92)
    amp = 2.0 * k
    ox = (_ruido((H, W), 40 * k, rng, 2) - 0.5) * 2 * amp
    oy = (_ruido((H, W), 40 * k, rng, 2) - 0.5) * 2 * amp
    tinta = ndi.map_coordinates(tinta, [yy + oy, xx + ox], order=1, mode='nearest')
    seco = _paso(_ruido((H, W), 2.2 * k, rng), 0.14, 0.28)
    tinta = np.clip(tinta * (0.6 + 0.4 * seco) * 1.12, 0, 1)
    negro = np.array((0.045, 0.035, 0.06), np.float32)[None, None] * (1 - 0.7 * lejos[..., None]) \
        + np.array((0.22, 0.09, 0.26), np.float32)[None, None] * (0.7 * lejos[..., None])
    img = img * (1 - tinta[..., None]) + negro * tinta[..., None]

    if rayos:                       # sol de la ventana: haces en tinta clara, cortados en dos pasos y con puntos
        (ox_, oy_), an_, anchos, lar = rayos
        dx_, dy_ = xx / W - ox_, (yy - H * oy_) / W
        largo = dx_ * np.cos(an_) + dy_ * np.sin(an_); trav = -dx_ * np.sin(an_) + dy_ * np.cos(an_)
        haz = sum(_paso(w_ / 2 * (1 + .5 * largo) - np.abs(trav - c_), 0, .004) for c_, w_ in anchos) * (largo > 0)
        cae = np.clip(1 - largo / lar, 0, 1) * haz * _paso(lejos, .25, .6)
        r_ = 0.62 * np.sqrt(cae); m_ = np.maximum(.38 * _paso(cae, .30, .32), .30 * (1 - _paso(d, r_ - .06, r_ + .06)) * (cae > .02))
        img = 1 - (1 - img) * (1 - m_[..., None] * np.array((1.0, .80, .42), np.float32) * .8)

    # ---- 8. Papel ---------------------------------------------------------------------------
    if grano:
        fino = ndi.gaussian_filter(fijo.normal(0, 1, (H, W)).astype(np.float32), 0.7 * k)
        fibra = ndi.gaussian_filter(fijo.normal(0, 1, (H, W)).astype(np.float32), (0.6 * k, 7 * k))
        man = _ruido((H, W), 220 * k, fijo, 3) - 0.5
        papel = 1 + grano * (0.035 * fino + 0.035 * fibra + 0.04 * man)
        img = img * papel[..., None] * np.array((1.0, 0.99, 0.97), np.float32)
        img = 0.025 + img * 0.975
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def guardar(arr, ruta):
    Image.fromarray(arr).save(ruta)
