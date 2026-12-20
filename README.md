# gym_machines

Diseños CAD paramétricos de máquinas de gimnasio, modelados en **FreeCAD 26.3** y basados en máquinas comerciales reales.

| Máquina | Carpeta | Documentación |
|---|---|---|
| **LR-60 · T-Bar Linear Row** (basada en Gym Factory L7YX) | [`t_linear_row/`](t_linear_row/) | [README del diseño](t_linear_row/README.md) · [Memoria de diseño (PDF)](t_linear_row/entrega/Memoria_LR60.pdf) · [Planos](t_linear_row/planos/) |

## Contenido de cada diseño

- `TBarLinearRow_LR60.FCStd` — modelo nativo de FreeCAD, coloreado, con hoja de parámetros (`Parametros`) y expresiones que mueven el carrito (`B20`) y la altura de la pala (`B21`).
- `entrega/` — copia del FCStd, exportación STEP, memoria de diseño en PDF/HTML e imágenes de presentación.
- `planos/` — planos cotizados (alzado lateral, frontal, planta), esquema biomecánico y PDF conjunto.
- `scripts/` — construcción paramétrica (`build_l7yx.py`), validación de colisiones (`validate_lr60.py`), ergonomía, exportación STEP, postproceso de imágenes y generación de la memoria.

## Reproducir un diseño

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd t_linear_row/scripts/build_l7yx.py
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd t_linear_row/scripts/validate_lr60.py
```

Los scripts de color, render y postproceso asumen la ruta del proyecto en `/Users/fiopans1/gym_machines/t_linear_row` (ver `PROJECT` en cada script).
