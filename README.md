# DESC reels

Reels animados en 3D para la campaña del cotizador de DESC. Todo se construye por código con Blender (`bpy`), Cycles en CPU y ffmpeg.

## Cómo correrlo

```
pip install bpy numpy scipy pillow OpenEXR
python3 guion1/toma1.py        # cuadro final 1080x1920
python3 guion1/toma1.py 0.5    # prueba rápida a mitad de tamaño
```

## Qué hay

| Carpeta | Qué es |
| --- | --- |
| `desc/render.py` | Escena, cámara, luz y pases de render |
| `desc/mat.py` | Materiales y paleta. El color plano y la identidad de cada pieza viajan en pases aparte |
| `desc/tinta.py` | El look: luz en pasos, trazo irregular, semitonos, desfase de impresión y grano de papel |
| `desc/geo.py` | Piezas de geometría reutilizables |
| `desc/esculpido.py` | Trae a los personajes esculpidos a cualquier escena |
| `modelos/` | El Excel y Ana: volumen + ilustración pintada encima. `modelos/hacer/` tiene los pasos para repetirlo |
| `desc/personajes/` | Primera versión por piezas, ya no se usa en la toma 1 |
| `desc/sets/` | Escenarios |
| `guion1/` | Un archivo por paso y por toma de "El Excel" |
| `marca/` | Logo y fuentes de la marca |
| `salidas/` | Cuadros y videos aprobables |

## Estado de "Guion 1, versión 2: El Excel"

1. Cuadro fijo del Excel con Ana: aprobado.
2. Un cuadro fijo por toma: aprobado.
3. Borrador de 25 s en baja resolución con tiempos y voz (`salidas/guion1/excel_borrador_vozA.mp4` y `vozB`): en revisión. Se hace con `guion1/borrador.py`; las voces de prueba con `guion1/voz/hacer.py`.
4. Render final 1080x1920, H.264, 25 s, sin voz (`salidas/guion1/excel_final_sin_voz.mp4`): entregado. Se hace con `python3 guion1/borrador.py poses 3 i 1` (i = 0, 1, 2) y luego `python3 guion1/borrador.py video 1 mudo`.
