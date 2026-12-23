# D8XX Belt Squat Machine — reconstrucción fiel en FreeCAD

Modelo 3D de la **D8XX Belt Squat Machine (Gym Factory)** reconstruido a partir de la foto suministrada y del plano técnico de la versión de perfil **120 × 80 × 3 mm**.

- **Envolvente (pose de catálogo):** 1210 × 1580 × 1175 mm.
- **Perfil estructural principal:** RHS 120 × 80 × 3 mm; mástil RHS 50 × 40 × 3 mm.
- **Palanca en horquilla:** **dos brazos paralelos RHS 120 × 40 × 3** (x = ±30…70 mm) con **hueco central de 60 mm** por el que pasa el mástil de 40 mm sin atravesar ningún brazo.
  - Eje trasero Ø30 atravesando poste, cubo del brazo, cubo del brazo opuesto y poste.
  - **Pin B Ø20** en (668, 601): une el mástil con ambos brazos a través de sus cubos, con arandelas de bronce de 10 mm a cada lado del mástil.
  - **Yugo de punta** que une ambos brazos mediante bloque central, puentes superior/inferior y placas laterales; el peine inox de 8 mm se aloja en una ranura central y se fija con dos pernos M10.
  - **Portadiscos independientes:** cada manguito inox Ø50 se suelda mediante brida Ø108 a la cara exterior de su brazo (estación u = 500 mm, sin cruzar el hueco central). Span total 1170 mm.
- **Peine inox de 8 mm con 4 ganchos en G** (paso 60 mm).
- **Mástil central acodado** con asidero en T de 850 mm, mangos marfil Ø37 y tapones negros.
- **Pedestal trasero** de doble poste (RHS 120 × 80 × 3, separados 164 mm entre caras interiores), placas de anclaje de 12 mm con 4 pernos, patas transversales, cartelas diagonales y soporte inferior del balancín.
- **Plataformas:** 2 × 500 × 560 mm, cota superior 256 mm (goma 258 mm), zócalo perimetral RHS 80 × 50 × 3, caja superior de 100 mm sobre 4 patas, tapa inox de 3 mm y 15 bandas de goma por plataforma (3 columnas × 5 filas).
- **Mecanismo de 4 barras:** A (62, 540) pivote trasero; B (668, 601) pin mástil–horquilla; D (761, 137) pin inferior del mástil; E (900, 260) pivote fijo del balancín. Pose de catálogo = posición baja (θ = 5,75°); posición alta = +10°.

## Archivos

- **`D8XX_Belt_Squat_Original.FCStd`** — modelo FreeCAD 26.3, 79 piezas en 5 conjuntos + hoja de parámetros.
- **`D8XX_Belt_Squat_Original.step`** — exportación STEP en pose de catálogo.
- **`renders/comparativa_referencia_vs_modelo.png`** — comparación lado a lado con la foto original.
- **`renders/hero_foto.png`** — vista desde el ángulo de la foto.
- **`renders/detalle_horquilla.png`**, **`detalle_horquilla_desde_arriba.png`**, **`detalle_horquilla_alta.png`** — la horquilla de dos brazos, el mástil pasando por el hueco, el pin B y las bridas de portadiscos.
- **`renders/pose_alta.png`**, `lateral_reposo.png`, `lateral_alta.png`, `frontal.png`, `planta.png` y demás `detalle_*.png`.
- **`construir_d8xx_original.py`** y **`render_d8xx.py`** — generación del modelo y cálculo de poses.
- **`gym-machine-D8XX-belt-squat-front-view-1024x1024.webp`** y **`references/`** — foto y plano técnico de referencia.

## Grupos móviles en FreeCAD

- `03_Palanca_Portadiscos_y_Peine` (origen en A)
- `04_Mastil_Central_y_Asidero_T` (origen en B; incluye el pin B)
- `05_Balancin_Inferior` (origen en E)

La pose guardada en el FCStd es la pose de catálogo (posición baja). La posición alta se obtiene ejecutando `render_d8xx.py` dentro de FreeCAD o aplicando `solve_pose(10)`.


## Manual de construcción

- **`Manual_Construccion_D8XX.pdf`** — manual de construcción paso a paso (31 páginas): seguridad, ficha técnica, listas de corte, fabricación de subconjuntos, montaje en 6 etapas, plantillas acotadas, prueba de carga y mantenimiento.
- **`manual/Manual_Construccion_D8XX.tex`** — fuente LaTeX del manual (secciones en `manual/secciones/`, preámbulo en `manual/preambulo.tex`).
- **`manual/render_manual.py`** y **`manual/figuras/`** — script e ilustraciones generadas desde FreeCAD (piezas, conjuntos y etapas de montaje).

Para compilar el manual:

```bash
cd manual
tectonic -X compile Manual_Construccion_D8XX.tex
```

## Reproducir

```python
exec(open('/Users/fiopans1/gym_machines/belt_squat/construir_d8xx_original.py').read())
```

```python
import runpy
runpy.run_path('/Users/fiopans1/gym_machines/belt_squat/render_d8xx.py', run_name='__main__')
```

> Diseño conceptual de reconstrucción. No sustituye los planos de taller ni la revisión estructural previa a fabricación. Cinturón, cadena, mosquetones y discos no incluidos.
