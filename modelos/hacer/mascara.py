import cv2, numpy as np
im = cv2.imread('/home/user/DESCreels/referencias/estilo_oficina.png')
H, W = im.shape[:2]
def corta(nombre, seguro, fuera, zona, caja, S=1024):
    """grabcut: 'zona' es el poligono amplio, 'seguro' lineas o poligonos que si son personaje, 'fuera' los que no."""
    m = np.full((H, W), cv2.GC_BGD, np.uint8)
    cv2.fillPoly(m, [np.array(zona, np.int32)], cv2.GC_PR_FGD)
    for p in seguro: cv2.fillPoly(m, [np.array(p, np.int32)], cv2.GC_FGD)
    for p in fuera: cv2.fillPoly(m, [np.array(p, np.int32)], cv2.GC_BGD)
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    a = ((m == 1) | (m == 3)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    a = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9)))
    inv = 1 - a; n, lab, st, _ = cv2.connectedComponentsWithStats(inv)      # tapa hoyos chicos
    for i in range(1, n):
        if st[i, 4] < 2500: a[lab == i] = 1
    al = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.0)
    rgba = np.dstack([im, (al * 255).astype(np.uint8)])
    x0, y0, x1, y1 = caja; r = rgba[y0:y1, x0:x1]
    s = max(r.shape[:2]); L = int(s * 1.12); q = np.zeros((L, L, 4), np.uint8)
    oy, ox = (L - r.shape[0]) // 2, (L - r.shape[1]) // 2
    q[oy:oy + r.shape[0], ox:ox + r.shape[1]] = r
    cv2.imwrite(nombre + '_rgba.png', cv2.resize(q, (S, S), interpolation=cv2.INTER_AREA))
    np.save(nombre + '_marco.npy', np.array([x0 - ox, y0 - oy, L]))          # para proyectar la pintura despues
    v = q[..., :3] * (q[..., 3:] / 255.) + np.array([80, 200, 80]) * (1 - q[..., 3:] / 255.)
    return cv2.resize(v.astype(np.uint8), (700, 700))
E1 = corta('excel',
  seguro=[[(180,520),(300,400),(400,380),(500,430),(560,560),(560,650),(500,780),(400,820),(200,700)], [(20,560),(100,520),(150,650),(180,850),(60,900),(10,800)],
          [(80,1000),(330,830),(480,860),(530,1050),(460,1150),(480,1480),(300,1540),(200,1450),(100,1200)], [(500,1480),(600,1440),(610,1500),(540,1540)]],
  fuera=[[(545,840),(700,780),(700,1160),(560,1160),(552,1060)], [(455,1165),(700,1150),(700,1420),(570,1420),(545,1750),(490,1750),(488,1240)], [(0,1395),(60,1390),(150,1440),(140,1750),(0,1750)],
         [(0,0),(1008,0),(1008,330),(420,330),(300,330),(230,350),(150,395),(50,425),(0,470)], [(150,1570),(500,1590),(500,1792),(100,1792)], [(625,300),(1008,300),(1008,1792),(640,1792)]],
  zona=[(0,480),(60,430),(300,335),(460,360),(580,450),(605,640),(600,850),(548,1100),(490,1200),(492,1400),(628,1440),(628,1530),(240,1585),(150,1560),(60,1390),(0,1400)],
  caja=(0,330,632,1585))
E2 = corta('ana',
  seguro=[[(770,650),(860,640),(910,700),(880,800),(820,830),(770,770)], [(800,600),(900,570),(970,580),(990,640),(980,740),(900,640)], [(650,900),(760,840),(850,850),(960,920),(970,980),(880,1050),(700,1020),(630,1010)],
          [(860,900),(930,780),(945,800),(890,900)], [(660,1010),(880,1060),(890,1078),(690,1040)], [(905,830),(940,820),(930,960),(900,900)]],
  fuera=[[(900,1062),(1008,990),(1008,1200),(900,1200)], [(530,1050),(660,1045),(900,1085),(900,1250),(530,1250)], [(540,800),(640,820),(660,880),(620,960),(620,1040),(540,1060)], [(990,690),(1008,650),(1008,925),(985,925),(966,860),(968,740)]],
  zona=[(612,980),(640,900),(700,850),(740,820),(700,740),(715,640),(790,570),(890,550),(985,575),(1008,650),(1008,1000),(905,1075),(880,1090),(660,1048),(620,1035)],
  caja=(610,548,1008,1092))
cv2.imwrite('mascaras.png', np.hstack([E1, E2]))
