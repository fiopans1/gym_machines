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
| Peso | 88 kg (fabricante) | **119,4 kg** calculados (+ disco demo 10,5 kg) |
| Piezas del modelo | — | **54** (229 objetos con grupos y hoja de parámetros) |

El incremento de masa frente a los 88 kg oficiales es consecuencia directa del sobredimensionado consciente: dos ejes de guía Ø40 mm con 4 cojinetes LM40UU, dos vigas base laterales, pletinas de anclaje continuas de 550 mm, refuerzos y bancada de tubo RHS de 3 mm (sin cartelas de chapa) y placas de reposapiés de 5 mm.

## Archivos principales

- `TBarLinearRow_LR60.FCStd` — modelo nativo (copia también en `entrega/LR60_Linear_Row.FCStd`).
- `entrega/Memoria_LR60.pdf` — memoria de diseño y biomecánica (15 páginas; fuente HTML en `entrega/Memoria_LR60.html`).
- `entrega/LR60_Linear_Row_ENSAMBLE.step` — conjunto principal en STEP (sin disco demo, 54 sólidos/compuestos).
- `entrega/LR60_Disco_Demo_20kg.step` — disco bumper demo de 20 kg.
- `planos/` — planos cotizados (lateral, frontal, planta), esquema biomecánico y PDF `LR60_Planos_y_Biomecanica.pdf`.
- `entrega/img/` — renders de presentación, detalles, comparativa de poses y animación `LR60_Recorrido.gif` (carrera de 360 mm).
- `scripts/` — generación y validación: `build_l7yx.py`, `l7yx_helpers.py`, `validate_lr60.py`, `clearances_lr60.py`, `ergonomia_validacion.py`, `export_step.py`, `gui_colorize.py`, `gui_render_all.py`, `postprocess_images.py`, `postprocess_plans.py`, `make_gif.py`, `make_report.py`; datos en `model_data.json`, `ergonomia_resultados.json`, `validation_result.json` y `clearances_result.json`.

## Versión simplificada para fabricar en casa

El modelo se ha reducido de 159 a **54 piezas** (más de 100 suprimidas; las simétricas idénticas restantes se agrupan como «×2 / ×4 / ×8») sin perder funcionalidad ni rigidez:

- **Reposapiés de dos piezas**: una placa plana de 736×435×5 mm y una placa de rampa de 736×368×5 mm (aluminio 5052-H32 anodizado bronce), cada una de ancho completo y de una sola pieza. Se eliminan la división central, el hueco, el pedal central, la bisagra de rampa, las tapas traseras y la cantonera. 4 bandas de goma por placa y 6 tornillos M8 por placa.
- **Soporte de la bancada**: 2 travesaños RHS 50×30×3 mm (736 mm) bajo la placa plana y 1 **travesaño de apoyo de la rampa RHS 100×30×3 mm** (736 mm) bajo el borde delantero de la placa y la rampa, los tres **soldados directamente** sobre las dos vigas base laterales (sin patines UHMW ni largueros de subchasis). La rampa se apoya en **3 largueros RHS 50×30×3 mm** (dos en los bordes y uno central), con asiento plano sobre el travesaño de apoyo, unidos en un **travesaño frontal RHS 50×30×3 mm** de 736 mm. Sin cartelas de chapa ni zancas de 2 mm; las bocas extremas de los travesaños van cerradas con tapas de 3 mm.
- **Base**: dos vigas base laterales RHS 100×50×3 mm (sin viga central ni tapas frontales), **2 refuerzos diagonales RHS 50×50×3** entre la cara frontal de cada larguero y la viga base (sustituyen a las cartelas laterales caladas de 6 mm; sin travesaño trasero inferior), 2 patas delanteras RHS 60×60×3 (94 mm), **dos pletinas de anclaje continuas de 550 mm** (trasera 184×550×6 y delantera 120×550×8) con sus dos bases de goma y 8 pernos M12. Se eliminan las cartelas de pie y las 4 placas individuales.
- **Carrito**: caja hueca de aluminio 6061-T6 (6 mm) + placa frontal de 8 mm con 6 tornillos M10 + 4 cojinetes LM40UU. Se eliminan ventanas, tapas laterales, acentos, tornillería de adorno y los 16 tornillos de retenes.
- **Asas**: una estructura soldada de tubos (2 postes Ø32, barra Ø32×1100, 2 arcos Ø30, 2 ramas Ø28 y 4 almas) + 6 empuñaduras inox moleteadas Ø33. Se eliminan bridas, topes, anillos y tornillos de fijación.
- **Cuerno**: brida con cubo soldada a la placa frontal, tubo Ø49.8×366 con remate, tope de goma, collar de retención con tornillo y pomo, y pasador de seguridad. Se eliminan los 6 tornillos de brida, la arandela y las marcas de discos.
- **Pala y yugo**: corona (116×88×34) soldada al poste, 2 barras laterales 340×74×10 con 8 tornillos M8 al respaldo y 2 brazos tubulares Ø30 soldados directamente a las barras (sin patas de anclaje ni tornillos de corona); pala = espuma HR + piel PU con canal esternal + respaldo de aluminio de 8 mm (sin fondo de canal postizo). Poste 76×76×5 con 9 taladros (sin patines) que desliza en un **alojamiento pasante de 80×80 mm** (50 mm de guiado) practicado en un **único travesaño superior RHS 100×50×3** de 400 mm (el mismo perfil que los largueros, sin nodo mecanizado, sin camisa aparte ni taladros de eje); bloqueo fijo en el frontal del travesaño: carcasa, pasador Ø12,6, muelle y pomo (sin brida, grip ni marcas).
- **Sin rotulación ni elementos decorativos**: se eliminan logotipos, textos, barras de acento y tapas superiores de los largueros.

## Qué se ha corregido y mejorado respecto a la referencia

- **Respaldo de la pala corregido (yugo lateral, sin barra central).** El respaldo rígido de 8 mm y el acolchado se unen mediante **dos barras laterales de aluminio 340×74×10 mm (una por cada lado)**, atornilladas con 4 tornillos M8 por lado. La cadena de carga es: acolchado → respaldo → barras laterales → **dos brazos tubulares Ø30** soldados a las barras que salen de los laterales de la **corona** (116×88×34 mm) soldada al poste. Ningún elemento metálico sobresale por la cara de apoyo ni entra en la espuma o el respaldo.
- **Pala en la parte superior y ajuste real de 9 posiciones.** Bastidor bajado a **820 mm**; el poste telescópico de aluminio 76×76×5 (230 mm, 9 taladros Ø12,8) desliza dentro de un **travesaño superior RHS 100×50×3** (400 mm) con alojamiento pasante de 80×80 mm (50 mm de guiado, 2 mm de holgura por cara). El bloqueo de altura es fijo (E09, en el frontal del travesaño): carcasa Ø42, pasador inox Ø12,6 con muelle y pomo naranja; en cada paso de 20 mm el pasador alinea con un taladro del poste. Rango −120 … +40 mm con recorrido libre verificado.
- **Pala acolchada con canal de descarga esternal** de 42 × 12 mm, forma trapezoidal 330 × 300/240 mm, 90 mm de espesor, espuma HR + piel PU y respaldo rígido de aluminio.
- **Cuerno de carga centrado en el plano del riel** (Ø49.8 × 366 mm) soldado a la placa frontal, con tope de goma, collar de retención rápido y pasador de seguridad. Carga simétrica, sin vuelco lateral y fuera del recorrido del usuario.
- **Guías lineales sobredimensionadas**: 2 ejes cromados Ø40×840 mm con 4 cojinetes LM40UU; cada eje se fija con collar y prisionero en el travesaño inferior y su extremo superior topa contra la cara trasera del travesaño superior (luz 840 mm); deflexión calculada de 0,19 mm con 150 kg de discos (FS dinámico del cojinete 4,2).
- **Tres pares de agarre**: barra pronada ancha de 1100 mm, empuñaduras semi-pronadas a ±20° y empuñaduras neutras verticales, con mangos huecos de inox 304 moleteado.
- **Resortes calculados**: 2 × Ø58,2 × Ø4,2 mm, 11 espiras activas, k ≈ 3,56 N/mm total, precarga ≈ 167 N (equilibra el peso del carrito en reposo); topes superiores de PU de 5 mm a 1 mm de los retenes en fin de carrera.
- **Verificación de colisiones (sin intersecciones)**: validación booleana en las 9 posiciones de pala × carro 0/180/360 mm, en 13 posiciones de carrito y en las 9 × 5 combinaciones carrito–pala: 0 intersecciones; el poste entra por una abertura de 84×84 mm en la pared superior del carrito en el ajuste más bajo. Holguras mínimas (malla de 0,2 mm): 18,4 mm brazo–travesaño superior, 13,1 mm barra lateral–asa, 6,0 mm corona–travesaño superior, 10,0 mm carrito–travesaño superior, 1,0 mm retenes–topes, 1,5 mm poste–caja, 2,0 mm poste–alojamiento por cara y 35 mm refuerzo diagonal–carrito en reposo. Detalle en `scripts/validation_result.json` y `scripts/clearances_result.json`.

## Uso del archivo FreeCAD

1. Abrir `TBarLinearRow_LR60.FCStd` con FreeCAD 26.3 o superior.
2. En la hoja **`Parametros`**:
   - `B20` / alias `Carro_Set_mm`: posición del carrito (0–360 mm). Las expresiones mueven `A20_Carrito_Movil` a lo largo del riel.
   - `B21` / alias `Pala_Set_mm`: desplazamiento de la pala (−120 … +40 mm en pasos de 20). Las expresiones mueven `A30_Pala_Altura` (poste + yugo + pala); el travesaño superior y el bloqueo E09 son fijos.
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
