# LR-60 · T-Bar Linear Row (FreeCAD 26.3)

Diseño paramétrico en FreeCAD de una **T-Bar Linear Row** con apoyo pectoral y carga por discos, basado en la envolvente y especificaciones oficiales de la **Gym Factory L7YX**:
https://gymfactory.eu/product/l7yx-t-bar-linear-row/

| Dato | Oficial L7YX | Modelo LR-60 |
|---|---|---|
| Longitud total | 1654 mm | **1654,0 mm** |
| Anchura total (asas) | 1100 mm | **1100,0 mm** |
| Altura mostrada | 1241 mm | **1241,1 mm** |
| Huella de anclaje | 550 mm | **550 mm** |
| Perfil principal | 100×50×3 mm | **RHS 100×50×3 S355** |
| Carga nominal | 250 kg | **250 kg** (referencia) |
| Peso | 88 kg (fabricante) | **124,4 kg** calculados (+ disco demo 10,5 kg) |

El incremento de masa es consecuencia directa del sobredimensionado consciente: ejes de guía Ø40 mm con 4 cojinetes sellados LM40UU, subchasis de bancada reforzado, placas de 5 mm y herrajes completos.

## Archivos principales

- `TBarLinearRow_LR60.FCStd` — modelo nativo (copia también en `entrega/LR60_Linear_Row.FCStd`).
- `entrega/Memoria_LR60.pdf` — memoria de diseño y biomecánica (15 páginas; fuente HTML en `entrega/Memoria_LR60.html`).
- `entrega/LR60_Linear_Row_ENSAMBLE.step` — conjunto principal en STEP (sin disco demo, 159 sólidos/compuestos).
- `entrega/LR60_Disco_Demo_20kg.step` — disco bumper demo de 20 kg.
- `planos/` — planos cotizados (lateral, frontal, planta), esquema biomecánico y PDF `LR60_Planos_y_Biomecanica.pdf`.
- `entrega/img/` — renders de presentación, detalles, comparativa de poses y animación `LR60_Recorrido.gif` (carrera de 360 mm).
- `scripts/` — generación y validación: `build_l7yx.py`, `l7yx_helpers.py`, `validate_lr60.py`, `ergonomia_validacion.py`, `export_step.py`, `gui_colorize.py`, `gui_render_all.py`, `postprocess_images.py`, `postprocess_plans.py`, `make_gif.py`, `make_report.py`; datos en `model_data.json`, `ergonomia_resultados.json`, `validation_result.json` y `clearances_result.json`.

## Qué se ha corregido y mejorado respecto a la referencia

- **Respaldo de la pala corregido (yugo lateral, sin barra central).** Se ha eliminado la barra central que atravesaba la espuma y asomaba por la cara de apoyo. El respaldo rígido de 8 mm y el acolchado se unen ahora mediante **dos barras laterales de aluminio 340×74×10 mm (una por cada lado)**, atornilladas con 4 tornillos M8 por lado. La cadena de carga es: acolchado → respaldo → barras laterales → patas de anclaje (84×46×6 mm) → **dos brazos tubulares Ø30** que salen de los laterales de la **corona** (116×88×34 mm) atornillada al poste. Ningún elemento metálico sobresale por la cara de apoyo ni entra en la espuma o el respaldo.
- **Pala en la parte superior y ajuste real de 9 posiciones.** Bastidor bajado a **820 mm**; el poste telescópico de aluminio 76×76×5 (230 mm, 9 taladros Ø12,8) desliza dentro de un **nodo guía central** de 144×100×54 mm con alojamiento 78×78 mm y patines UHMW. El bloqueo de altura es fijo (E09, en el frontal del nodo): carcasa Ø42, pasador inox Ø12,6 con muelle y pomo naranja; en cada paso de 20 mm el pasador alinea con un taladro del poste. Rango −120 … +40 mm con recorrido libre verificado.
- **Pala acolchada con canal de descarga esternal** de 42 × 12 mm, forma trapezoidal 330 × 300/240 mm, 90 mm de espesor, espuma HR + piel PU y respaldo rígido de aluminio.
- **Cuerno de carga centrado en el plano del riel** (Ø49.8 × 366 mm) con brida de 6 tornillos, tope de goma, collar de retención rápido y pasador de seguridad. Carga simétrica, sin vuelco lateral y fuera del recorrido del usuario.
- **Guías lineales sobredimensionadas**: 2 ejes cromados Ø40 mm con 4 cojinetes LM40UU, apoyados en el travesaño inferior y en los semi-travesaños superiores (luz 846 mm); deflexión calculada de 0,20 mm con 150 kg de discos (FS dinámico del cojinete 4,2).
- **Tres pares de agarre**: barra pronada ancha de 1100 mm, empuñaduras semi-pronadas a ±20° y empuñaduras neutras verticales, con mangos huecos de inox 304 moleteado.
- **Resortes calculados**: 2 × Ø58,2 × Ø4,2 mm, 11 espiras activas, k ≈ 3,56 N/mm total, precarga ≈ 167 N (equilibra el peso del carrito en reposo); topes superiores de PU de 9 mm a 1 mm de los retenes en fin de carrera.
- **Bancada y base con dos vigas laterales (sin viga central)**: se ha eliminado la viga base central que unía la parte delantera y la trasera por el medio; en su lugar hay **dos vigas base laterales RHS 100×50×3 mm** (una por lado, en el plano de los largueros del chasis, y=±225 mm), ingleteadas contra la cara frontal de los largueros y apoyadas en las patas delanteras de 60×60×3 mm. El subchasis de la bancada (736 mm de ancho, RHS 30×30×2 mm) descansa sobre ambas vigas mediante 8 patines UHMW, de modo que el hueco central entre placas queda libre. Dos cartelas laterales caladas de 6 mm arriostran cada ángulo larguero–viga. Placas de aluminio 5052-H32 de 5 mm anodizado bronce con bandas EPDM, rampa a 45° hasta 510 mm, hueco central entre placas libre (sin viga ni pedal central) y 4 anclajes M12.
- **Verificación de colisiones (sin intersecciones)**: validación booleana en las 9 posiciones de pala × carro 0/180/360 mm, en 13 posiciones de carrito y en las 9 × 5 combinaciones carrito–pala: 0 intersecciones; el poste entra por una abertura de 84×84 mm en la pared superior del carrito en el ajuste más bajo. Holgura mínima: 2,2 mm (barra lateral–arco de asa en pala −120 / carro 360). Detalle en `scripts/validation_result.json` y `scripts/clearances_result.json`.

## Uso del archivo FreeCAD

1. Abrir `TBarLinearRow_LR60.FCStd` con FreeCAD 26.3 o superior.
2. En la hoja **`Parametros`**:
   - `B20` / alias `Carro_Set_mm`: posición del carrito (0–360 mm). Las expresiones mueven `A20_Carrito_Movil` a lo largo del riel.
   - `B21` / alias `Pala_Set_mm`: desplazamiento de la pala (−120 … +40 mm en pasos de 20). Las expresiones mueven `A30_Pala_Altura` (poste + yugo + pala); el nodo guía y el bloqueo E09 son fijos.
3. Para ver la máquina cargada, activar la visibilidad de `A24_Peso_Demo` **y de todos sus objetos hijos** (el grupo está oculto por defecto).
4. Para regenerar el modelo desde cero:
   ```bash
   /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd scripts/build_l7yx.py
   /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd scripts/validate_lr60.py
   ```
   Después, aplicar colores en la GUI con `scripts/gui_colorize.py` (FreeCAD headless no guarda apariencias) y renderizar con `scripts/gui_render_all.py`.

## Notas

- Diseño conceptual/ingeniería básica; no sustituye cálculos de homologación, planos de taller con tolerancias ni ensayos de fatiga del prototipo.
- Las cotas oficiales pertenecen a Gym Factory L7YX; el modelo LR-60 es una interpretación mejorada con fines de diseño.
- Las uniones soldadas se modelan como sólidos en contacto (sin cordones); la tornillería se representa por sus cabezas.
