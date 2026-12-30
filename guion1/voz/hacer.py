"""Voz en off de prueba (Piper, local y gratis). Deja voz_A.wav, voz_B.wav y tiempos.json.
Uso: python3 guion1/voz/hacer.py carpeta_con_modelos"""
import subprocess, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(AQUI, '../../salidas/_tmp/voz'); MOD = sys.argv[1]
SEG = [  # (inicio, fin, texto)
    (0.25, 3.7, 'Toda empresa tiene un Excel de precios.'),
    (4.1, 6.95, 'Lo hizo alguien que ya no trabaja ahí. Nadie lo entiende.'),
    (7.15, 9.8, 'Y todos le tienen un poquito de miedo.'),
    (10.2, 14.8, 'De ese archivo, y de la memoria de una persona, depende cada cotización que mandas.'),
    (15.2, 19.8, 'Nosotros lo convertimos en un cotizador: tu catálogo, tus reglas, el precio en segundos.'),
    (20.05, 22.45, 'El Excel se puede jubilar. Ya hizo suficiente.'),
    (22.6, 24.95, 'Si cotizar te quita el día, escribe cotizador.')]
VOCES = dict(A='es_MX-claude-high', B='es_MX-ald-medium')
dur = lambda f: float(subprocess.run(['ffprobe', '-v', '0', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
tiempos = None
for v, m in VOCES.items():
    partes, T = [], []
    for i, (a, b, tx) in enumerate(SEG):
        w = os.path.join(TMP, '%s%d.wav' % (v, i)); r = os.path.join(TMP, '%s%d_r.wav' % (v, i))
        subprocess.run(['piper', '-m', os.path.join(MOD, m + '.onnx'), '-f', w], input=tx.encode(), capture_output=True)
        subprocess.run(['ffmpeg', '-y', '-v', '0', '-i', w, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', r])
        d = dur(r); meta = (b - a) if tiempos is None else tiempos[i][1] - tiempos[i][0]
        k = min(1.36 if tiempos is None else 1.6, max(.88 if tiempos else 1.0, d / meta)); T.append((a, a + d / k)); partes.append((r, k, a))
    if tiempos is None: tiempos = T
    fc = ';'.join('[%d]atempo=%.4f,adelay=%d:all=1[a%d]' % (i, k, a * 1000, i) for i, (r, k, a) in enumerate(partes))
    fc += ';' + ''.join('[a%d]' % i for i in range(len(partes))) + 'amix=inputs=%d:normalize=0,apad=whole_dur=25,atrim=0:25,loudnorm=I=-16:TP=-1.5[o]' % len(partes)
    cmd = ['ffmpeg', '-y', '-v', '0']
    for r, _, _ in partes: cmd += ['-i', r]
    subprocess.run(cmd + ['-filter_complex', fc, '-map', '[o]', '-ar', '48000', os.path.join(AQUI, 'voz_%s.wav' % v)])
    print(v, [(round(a, 2), round(b, 2), round(k, 2)) for (a, b), (_, k, _) in zip(T, partes)])
json.dump([dict(ini=a, fin=b, texto=s[2]) for (a, b), s in zip(tiempos, SEG)], open(os.path.join(AQUI, 'tiempos.json'), 'w'), ensure_ascii=False, indent=1)
