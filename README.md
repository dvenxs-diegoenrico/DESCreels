# DESC reels

Reels animados en 3D para la campaña del cotizador de DESC. Todo se construye por código con Blender (`bpy`), Cycles en CPU y ffmpeg.

## Cómo correrlo

```
pip install bpy numpy scipy pillow OpenEXR
python3 guion1/paso1_personajes.py        # cuadro final 1080x1920
python3 guion1/paso1_personajes.py 0.5    # prueba rápida a mitad de tamaño
```

## Qué hay

| Carpeta | Qué es |
| --- | --- |
| `desc/render.py` | Escena, cámara, luz y pases de render |
| `desc/mat.py` | Materiales y paleta. El color plano y la identidad de cada pieza viajan en pases aparte |
| `desc/tinta.py` | El look: luz en pasos, trazo irregular, semitonos, desfase de impresión y grano de papel |
| `desc/geo.py` | Piezas de geometría reutilizables |
| `desc/personajes/` | El Excel y Ana (ventas), para los seis guiones |
| `desc/sets/` | Escenarios |
| `guion1/` | Un archivo por paso y por toma de "El Excel" |
| `marca/` | Logo y fuentes de la marca |
| `salidas/` | Cuadros y videos aprobables |

## Estado de "Guion 1, versión 2: El Excel"

1. Cuadro fijo del Excel con Ana (`salidas/guion1/paso1_excel_y_ana.png`): segunda versión, siguiendo `referencias/estilo_oficina.png`. En revisión.
2. Un cuadro fijo por toma: pendiente.
3. Borrador en baja resolución con tiempos y voz: pendiente.
4. Render final: pendiente.
