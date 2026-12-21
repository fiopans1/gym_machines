# -*- coding: utf-8 -*-
"""Build the Spanish design report (HTML) for the LR-60."""
import os, json, html

PROJECT = "/Users/fiopans1/gym_machines/t_linear_row"
D = json.load(open(os.path.join(PROJECT, "scripts", "model_data.json")))
P = D["params"]
CALC = P["calc"]
ERGO = json.load(open(os.path.join(PROJECT, "scripts", "ergonomia_resultados.json")))
ROWS = ERGO["rows"]
VAL_PATH = os.path.join(PROJECT, "scripts", "validation_result.json")
VAL = json.load(open(VAL_PATH)) if os.path.exists(VAL_PATH) else {}
CLR_PATH = os.path.join(PROJECT, "scripts", "clearances_result.json")
CLR = json.load(open(CLR_PATH)) if os.path.exists(CLR_PATH) else {}
NOBJ = VAL.get("n_objects", 343)
NFEAT = VAL.get("n_features", 169)

def eur(x, n=1):
    s = f"{x:,.{n}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

def clr(key, default="—"):
    v = CLR.get(key)
    if v is None:
        return default
    return eur(v, 1).rstrip("0").rstrip(",") if abs(v - round(v)) > 1e-9 else str(int(round(v)))

# ergonomics table
ergo_tr = []
for r in ROWS:
    pos = int(round((r["chosen_shift_mm"] + 120) / 20)) + 1
    cls = ' class="hl"' if r["H"] == 175 else ""
    ergo_tr.append(
        f"<tr{cls}><td>{r['H']}</td><td>{eur(r['ideal_shift_mm'],1)}</td><td>{r['chosen_shift_mm']:+d}</td><td>{pos}</td>"
        f"<td>{eur(r['bottom_dist_mm'],0)}</td><td>{eur(r['bottom_reach_pct'],1)} %</td><td>{eur(r['top_dist_mm'],0)}</td>"
        f"<td>{eur(r['arm_path_angle_deg'],1)}°</td></tr>")
ergo_table = "\n".join(ergo_tr)

modules = P["module_mass_kg"]
mod_names = {
    "A21 · Cuerpo del carrito": "A21 · Carrito: caja hueca de aluminio 6061-T6 (6 mm), placa frontal de 8 mm con 6 tornillos M10 y 4 cojinetes LM40UU",
    "A22 · Sistema de asas (3 pares)": "A22 · Asas: estructura soldada de tubos (2 postes Ø32, barra Ø32×1100, 2 arcos Ø30, 2 ramas Ø28 y 4 almas) + 6 empuñaduras inox moleteadas Ø33",
    "A23 · Cuerno de carga central": "A23 · Cuerno central Ø49.8 × 366 mm: brida con cubo soldada, tubo con remate, tope de goma, collar de retención con pomo y pasador de seguridad",
    "A31 · Poste telescópico de altura": "A31 · Poste telescópico de aluminio 76×76×5 con 9 taladros Ø12,8",
    "A32 · Yugo lateral de pala (corona, brazos y 2 barras laterales)": "A32 · Yugo lateral: corona 116×88×34, 2 brazos tubulares Ø30 soldados a las barras y 2 barras laterales 340×74×10 con 8 tornillos M8 (sin barra central)",
    "A33 · Pala acolchada": "A33 · Pala de espuma HR + piel PU con canal esternal y respaldo de aluminio 6061-T6 de 8 mm",
    "E01 · Chasis inclinado 100×50×3": "E01 · Chasis inclinado: 2 largueros RHS 100×50×3 y travesaño superior RHS 100×50×3 (400 mm, alojamiento pasante 80×80 para el poste)",
    "E02 · Base, patas y anclajes": "E02 · 2 pletinas de anclaje continuas de 550 mm (trasera 184×550×6 y delantera 120×550×8), 2 bases de goma, 2 patas 60×60×3 (94 mm) y 8 pernos M12",
    "E03 · Vigas base laterales y cartelas": "E03 · 2 vigas base laterales RHS 100×50×3 (sin viga central ni travesaño trasero) y 2 refuerzos diagonales RHS 50×50×3",
    "E04 · Guías lineales Ø40": "E04 · 2 ejes cromados Ø40×840, travesaño inferior de guías RHS 80×50×3 y 2 collares con prisioneros",
    "E05 · Resortes y topes": "E05 · 2 resortes helicoidales, 2 arandelas asiento y 2 topes superiores de poliuretano (5 mm)",
    "E06 · Soporte de la bancada": "E06 · Bancada de tubo RHS: 2 travesaños RHS 50×30×3 bajo la placa plana y travesaño de apoyo de la rampa RHS 100×30×3 soldados a las vigas base, 3 largueros RHS 50×30×3 bajo la rampa y travesaño frontal RHS 50×30×3",
    "E07 · Reposapiés (placas antideslizantes)": "E07 · Reposapiés: 2 placas de aluminio 5052-H32 de 5 mm de una pieza (plana 736×435 y rampa 736×368), 8 bandas de goma y 12 tornillos M8",
    "E09 · Mástil fijo: bloqueo de altura": "E09 · Bloqueo de altura fijo en el frontal del travesaño superior: carcasa Ø42, pasador Ø12,6, muelle y pomo naranja",
}
mod_rows = []
for k, label in mod_names.items():
    if k in modules:
        mod_rows.append(f"<tr><td>{label}</td><td class='num'>{eur(modules[k],2)}</td></tr>")
mod_rows.append(f"<tr class='total'><td><b>Masa total estimada del modelo CAD (sin disco demo)</b></td><td class='num'><b>{eur(P['machine_mass_kg'],1)}</b></td></tr>")
mod_rows.append(f"<tr><td>Disco bumper demo 20 kg (A24, opcional, oculto por defecto)</td><td class='num'>{eur(P['demo_plate_mass_kg'],2)}</td></tr>")
mod_table = "\n".join(mod_rows)

CSS = """
@page { size: A4; margin: 0; }
body { font-family: 'Ubuntu', 'DejaVu Sans', Arial, sans-serif; color:#0f172a; font-size: 10pt; line-height: 1.45; margin:0; }
h1 { font-size: 26pt; color:#0f172a; margin: 0 0 4pt 0; letter-spacing:-0.4pt; }
h2 { font-size: 15pt; color:#0f172a; border-left: 6px solid #ea580c; padding-left: 9pt; margin: 20pt 0 8pt 0; page-break-after: avoid; }
h3 { font-size: 11.5pt; color:#0f172a; margin: 13pt 0 5pt 0; page-break-after: avoid; }
p { margin: 4pt 0 6pt 0; text-align: justify; }
ul, ol { margin: 4pt 0 7pt 16pt; padding: 0; }
li { margin-bottom: 2.5pt; }
.cover { padding: 34pt 30pt 18pt 30pt; background: #ffffff; }
.cover .kicker { color:#ea580c; font-weight:700; letter-spacing: 1.6pt; font-size: 9pt; text-transform: uppercase; }
.cover .sub { font-size: 12pt; color:#475569; margin: 2pt 0 14pt 0; }
.cover .meta { color:#64748b; font-size: 9pt; margin-top: 4pt; }
.cover img { width: 100%; border-radius: 6pt; margin-top: 8pt; }
.band { background:#0f172a; color:white; padding: 13pt 16pt; border-radius: 6pt; margin: 12pt 0; }
.band .big { font-size: 18pt; font-weight: 700; color: white; }
.band .small { color:#cbd5e1; font-size: 9pt; }
.pagebreak { page-break-before: always; }
table { width: 100%; border-collapse: collapse; margin: 6pt 0 10pt 0; font-size: 9pt; }
th { background:#0f172a; color: white; text-align:left; padding: 5pt 6pt; font-weight:600; }
td { padding: 4.5pt 6pt; border-bottom: 1px solid #e2e8f0; vertical-align: top; }
tr:nth-child(even) td { background:#f8fafc; }
tr.hl td { background:#ffedd5 !important; font-weight:700; }
tr.total td { background:#fff7ed !important; border-top: 2px solid #ea580c; }
td.num, th.num { text-align:right; }
.kpis { display: flex; gap: 8pt; margin: 8pt 0; }
.kpi { flex: 1; border: 1px solid #e2e8f0; border-radius: 6pt; padding: 8pt 9pt; background: #f8fafc; }
.kpi .v { font-size: 15pt; font-weight: 700; color:#0f172a; }
.kpi .l { font-size: 8pt; color:#64748b; text-transform: uppercase; letter-spacing: .4pt; }
.two { display:flex; gap: 12pt; }
.two > div { flex: 1; }
.note { background:#fff7ed; border-left: 4px solid #ea580c; padding: 7pt 10pt; margin: 8pt 0; font-size: 9pt; color:#334155; border-radius: 0 5pt 5pt 0; }
.ok { color:#15803d; font-weight:700; }
img.full { width: 100%; border-radius: 5pt; margin: 5pt 0 10pt 0; }
.caption { font-size: 8.5pt; color:#64748b; margin: -6pt 0 12pt 0; text-align:center; }
.footer-note { font-size: 8pt; color:#94a3b8; margin-top: 12pt; }
.small { font-size: 8.8pt; }
code { background:#f1f5f9; border:1px solid #e2e8f0; border-radius: 3pt; padding: 1pt 3pt; font-family: 'Ubuntu Mono','DejaVu Sans Mono',monospace; font-size: 8.8pt; }
.kpit { border-collapse: separate; border-spacing: 6pt 0; margin: 8pt 0 4pt 0; }
.kpit td.kpi { background: #f8fafc !important; border: 1px solid #e2e8f0; border-radius: 6pt; padding: 7pt 8pt; vertical-align: top; width: 25%; }
.kpit .v { font-size: 12.5pt; font-weight: 700; color:#0f172a; line-height:1.15; }
.kpit .l { font-size: 7.2pt; color:#64748b; text-transform: uppercase; letter-spacing: .3pt; margin-top: 3pt; }
table.twocol { border-collapse: collapse; margin: 0; }
table.twocol td { background: #ffffff !important; border-bottom: none !important; }
table.twocol h3 { margin-top: 6pt; }
table.twocol ul { margin-left: 13pt; }

"""

cover = f"""
<div class="cover">
  <div class="kicker">Memoria de diseño · FreeCAD 26.3 · v1.0</div>
  <h1>LR-60 · T-Bar Linear Row</h1>
  <div class="sub">Máquina de remo lineal con apoyo pectoral, carga por discos y asas múltiples<br/>Diseño biomecánico y mecánico basado en la envolvente oficial Gym Factory L7YX</div>
  <div class="meta">Archivo nativo: <b>TBarLinearRow_LR60.FCStd</b> · Fecha: 21 de diciembre de 2026 · Unidades: milímetros</div>
  <img src="img/LR60_Hero_Limpio.png" />
  <table class="kpit">
    <tr>
      <td class="kpi"><div class="v">1654 × 1100 × 1241 mm</div><div class="l">Envolvente CAD = oficial</div></td>
      <td class="kpi"><div class="v">100 × 50 × 3 mm</div><div class="l">Perfil principal RHS S355</div></td>
      <td class="kpi"><div class="v">250 kg</div><div class="l">Carga nominal de referencia</div></td>
      <td class="kpi"><div class="v">150–200 cm</div><div class="l">Estatura cubierta · 9 posiciones</div></td>
    </tr>
  </table>
</div>
<div class="pagebreak"></div>
"""

sec1 = f"""
<h2>1 · Resumen ejecutivo</h2>
<p>El <b>LR-60</b> es una réplica mejorada de la máquina <b>Gym Factory L7YX Linear T-Bar Row</b>. Se ha tomado su envolvente oficial publicada (1654 × 1100 × 1241 mm; perfil 100×50×3 mm; 550 mm de huella; 250 kg de carga nominal) y se ha reconstruido en FreeCAD como un <b>conjunto paramétrico de {NOBJ} objetos ({NFEAT} piezas sólidas)</b> organizado en módulos, con spreadsheet de parámetros y expresiones que mueven el carrito y la pala.</p>
<p>El diseño no copia literalmente la máquina: mantiene su arquitectura y sus cotas, pero corrige los puntos débiles detectados en la referencia y en las reseñas de usuarios:</p>
<ul>
<li><b>Pala correctamente situada y soportada por un yugo lateral.</b> El bastidor se ha bajado a 820 mm de altura; el poste telescópico emerge por el alojamiento de 80×80 mm practicado en el travesaño superior RHS 100×50×3 y la pala se monta <b>encima</b> del marco, con la cara de apoyo enfrentada al usuario. La parte trasera (respaldo rígido y corona del yugo) y la delantera (acolchado) se unen mediante <b>dos barras laterales, una por cada lado</b> (340×74×10 mm, 4 tornillos M8 por lado); se ha eliminado la barra central que atravesaba la espuma y asomaba por la cara de apoyo. La altura total mostrada sigue siendo <b>1241 mm</b>.</li>
<li><b>Cuerno de carga centrado en el plano del riel</b> (eje normal al riel, Ø49.8 mm), no un cuerno lateral asimétrico. Los discos quedan delante del carrito, fuera del recorrido del usuario y de las asas, sin momentos de vuelco laterales.</li>
<li><b>Diseño simplificado para fabricar en casa:</b> el conjunto se ha reducido a <b>{NFEAT} piezas</b> (frente a 159 de la versión inicial). El reposapiés son <b>dos placas de una pieza</b> (plana 736×435 y rampa 736×368, sin división central ni pedal), los anclajes son dos pletinas continuas de 550 mm, el subchasis de la bancada son <b>dos travesaños RHS 50×30×3 y un travesaño de apoyo de la rampa RHS 100×30×3 soldados a las vigas base</b>, más <b>tres largueros RHS 50×30×3 y un travesaño frontal RHS 50×30×3</b> que forman el bastidor de la rampa (sin cartelas de chapa), los refuerzos laterales son <b>dos tubos diagonales RHS 50×50×3</b> (sin cartelas caladas) y se elimina el travesaño trasero inferior; el travesaño superior es <b>un único tubo RHS 100×50×3 con alojamiento pasante 80×80</b> (sin nodo mecanizado, sin camisa aparte ni taladros de eje), las asas son una estructura soldada más 6 empuñaduras, el cuerno va soldado a la placa frontal y se han eliminado bisagra de rampa, patines, tapas, molduras, rótulos, arandelas y tornillería decorativa.</li>
<li><b>Guías sobredimensionadas</b>: dos ejes cromados Ø40 mm con cuatro cojinetes lineales sellados LM40UU, en lugar de varillas más finas. Deflexión máxima calculada de {eur(CALC['shaft_defl_150kg_mm'],2)} mm con 150 kg de discos.</li>
<li><b>Ajuste de pala de 9 posiciones</b> (−120 … +40 mm en pasos de 20 mm) mediante pasador Ø12,6 en el travesaño superior y 9 taladros en el poste; cubre usuarios de 150 a 200 cm con un alcance de brazo del 98,4–101,1 %, con recorrido libre verificado en todas las posiciones.</li>
<li><b>Pala acolchada con canal esternal</b> (42 × 12 mm) para descargar el esternón y repartir la presión en los pectorales, con respaldo rígido de aluminio y espuma HR de 55 kg/m³.</li>
<li><b>Tres pares de agarre</b>: barra pronada ancha de 1100 mm, empuñaduras semi-pronadas a ±20° y empuñaduras neutras verticales, todas con mangos huecos de acero inoxidable moleteado.</li>
<li><b>Resortes de retorno calculados</b>: dos resortes helicoidales Ø58.2 × Ø4.2 mm que absorben la energía de retorno y equilibran el peso del carrito en la posición de reposo (precarga ≈ 167 N).</li>
<li><b>Verificación de colisiones</b>: el modelo sólido se validó por intersección booleana en las 9 posiciones de pala × 3 posiciones de carro (0/180/360 mm) y en el barrido completo del carrito (13 posiciones), con <b>cero intersecciones</b> entre piezas móviles y fijas y sin interferencias internas en el conjunto de pala.</li>
</ul>
<div class="note"><b>Nota sobre la masa:</b> la masa calculada del modelo CAD es <b>{eur(P['machine_mass_kg'],1)} kg</b> (sin el disco demo de {eur(P['demo_plate_mass_kg'],1)} kg), frente a los 88 kg que declara el fabricante oficial. La diferencia (+{eur(P['machine_mass_kg']-88.0,1)} kg) es coherente con el sobredimensionado consciente: dos ejes Ø40 macizos (16,6 kg), dos vigas base laterales, pletinas de anclaje continuas de 550 mm, refuerzos y bancada de tubo RHS de 3 mm (sin cartelas de chapa) y placas de reposapiés de 5 mm. La envolvente, el perfil principal y la capacidad nominal sí coinciden con la ficha oficial.</div>
"""

sec2 = """
<h2>2 · Referencia oficial y comparación de cotas</h2>
<p>La referencia principal es la ficha oficial de Gym Factory: <span class="small">https://gymfactory.eu/product/l7yx-t-bar-linear-row/</span> (modelo <b>L7YX</b>, 1577 € + IVA, perfil 100×50×3 mm, carga máxima 250 kg, peso 88 kg, dimensiones del modelo 3D mostrado 165,4 × 110 × 124,1 cm; altura de bancada 510 mm y huella 550 mm según el plano técnico del fabricante). También se ha contrastado con la foto de producto del enunciado (variante MegaMass de la misma arquitectura).</p>
<table>
<tr><th>Parámetro</th><th>L7YX oficial</th><th>LR-60 (modelo CAD)</th><th>Estado</th></tr>
<tr><td>Longitud total (posición mostrada)</td><td>1654 mm (165,0–165,4 cm)</td><td><b>1654,0 mm</b> (de punta de cuerno a borde de rampa)</td><td class="ok">Exacta</td></tr>
<tr><td>Anchura total (asas)</td><td>1100 mm (110 cm)</td><td><b>1100,0 mm</b> (topes de la barra pronada, Y = ±550)</td><td class="ok">Exacta</td></tr>
<tr><td>Altura total (posición mostrada)</td><td>1241 mm (124,1 cm)</td><td><b>1241,1 mm</b> (parte superior de la pala, ajuste 0 mm)</td><td class="ok">Exacta</td></tr>
<tr><td>Anchura de huella / anclajes</td><td>550 mm</td><td><b>550 mm</b> (2 pletinas continuas, Y = ±275)</td><td class="ok">Exacta</td></tr>
<tr><td>Perfil principal</td><td>100 × 50 × 3 mm</td><td>RHS 100 × 50 × 3 mm S355 (largueros, travesaños y vigas base laterales)</td><td class="ok">Exacto</td></tr>
<tr><td>Carga máxima nominal</td><td>250 kg</td><td>250 kg (referencia; ver cálculos de cojinetes y ejes)</td><td class="ok">Objetivo</td></tr>
<tr><td>Peso</td><td>88 kg (fabricante)</td><td><b>{mass} kg</b> calculados en CAD (+ disco demo {demo} kg)</td><td>Mayor por sobredimensionado</td></tr>
<tr><td>Ajuste de altura de pala</td><td>Altura ajustable</td><td><b>9 posiciones × 20 mm</b> (−120 … +40 mm), pasador Ø12,6 y pomo naranja</td><td class="ok">Mejora</td></tr>
<tr><td>Agarres</td><td>Múltiples posiciones, inox moleteado</td><td>3 pares: prono ancho 1100 mm, semi-prono ±20°, neutro vertical; mangos inox moleteados</td><td class="ok">Mejora</td></tr>
<tr><td>Discos</td><td>Olímpicos de 50 mm</td><td>Cuerno Ø49.8 mm; 5 discos Ø450×51 mm (100 kg) o 6 de competición de 25 kg (150 kg)</td><td class="ok">Compatible</td></tr>
<tr><td>Bancada</td><td>Rampa inclinada; altura 510 mm</td><td>Reposapiés de 736 mm en 2 placas de una pieza; rampa a 45° hasta 510 mm; aluminio anodizado bronce con bandas antideslizantes</td><td class="ok">Réplica mejorada</td></tr>
</table>
<div class="note">La envolvente se ha medido sobre la geometría real del modelo (<code>optimalBoundingBox</code> de todos los sólidos, excluyendo el disco demo A24): X ∈ [−195,8; 1458,2] mm, Y ∈ [−550; +550] mm, Z ∈ [0; 1241,15] mm.</div>
"""

sec3 = f"""
<h2>3 · Diseño biomecánico inteligente</h2>
<h3>3.1 · Ángulo del riel, plano de la pala y línea de tiro</h3>
<p>El riel se inclina <b>60° respecto a la horizontal</b>. La pala tiene una normal a <b>49°</b> de +X, de modo que la superficie de apoyo queda casi perpendicular al recorrido del carro y el eje del torso queda a <b>≈41° sobre la horizontal</b>. Esta geometría hace que la línea de tiro sea prácticamente perpendicular al torso, igual que en un remo sentado con cable horizontal pero adaptada a la estación de pie con apoyo pectoral.</p>
<ul>
<li><b>Factor de resistencia:</b> la componente útil de cada disco es <b>sin 60° = 0,866</b> (86,6 % de su peso). Es un valor alto para una máquina de remo y permite usar discos moderados con buena sensación de carga.</li>
<li><b>Carga normal sobre las guías:</b> <b>cos 60° = 0,50</b> del peso, la mitad que en un riel horizontal. Menos carga radial equivale a menos fricción, menos desgaste de cojinetes y más vida útil.</li>
<li><b>Alineación brazo–riel:</b> en el punto de máximo estiramiento (175 cm, pala −40 mm), el brazo extendido se desvía solo <b>6,3°</b> de la dirección del riel. El tirador no «tira hacia arriba» ni «hacia abajo»: tira a lo largo de la línea natural del brazo.</li>
</ul>
<h3>3.2 · Recorrido lineal y cinemática</h3>
<p>La carrera es de <b>360 mm</b> sobre guías paralelas. El carrito parte a 320 mm del cruce del riel con el suelo (centro del carrito a 420 mm en el modelo final, con el tirador ancho a 570 mm) y llega hasta 930 mm. Con la pala en la posición 5 (−40 mm), un usuario de 175 cm pasa de un alcance de <b>673 mm</b> (100,6 % de su alcance funcional) a <b>318 mm</b> de separación hombro–tirador, suficiente para llevar los codos atrás sin que el mango choque con la pala.</p>
<table class="twocol"><tr>
<td style="width:50%; background:#ffffff; border-bottom:none; padding:0 10pt 0 0;">
    <h3>3.3 · Pala y apoyo pectoral</h3>
    <ul>
      <li>Dimensiones: <b>330 mm</b> de alto, <b>300 mm</b> de ancho abajo y <b>240 mm</b> arriba (forma trapezoidal), <b>90 mm</b> de espesor total, con radios de esquina de 38 mm y frente redondeado.</li>
      <li><b>Canal de descarga esternal:</b> 42 mm de ancho × 12 mm de profundidad × 272 mm de largo. El esternón queda descargado y la presión se reparte en los dos relieves pectorales, evitando el punto de dolor típico de las palas planas.</li>
      <li>Espuma HR de 55 kg/m³ + piel PU negra; respaldo rígido de aluminio 6061-T6 de 8 mm a ancho completo, unido al acolchado y al yugo mediante <b>dos barras laterales de aluminio de 340×74×10 mm</b> (una por lateral, 4 tornillos M8 por lado). No existe ninguna barra central: el frente de la pala es continuo y solo muestra la espuma y el canal esternal.</li>
      <li><b>Ubicación:</b> la cara de apoyo está centrada a 475 mm en X y 1139 mm en Z; el borde superior de la pala define la altura total de <b>1241 mm</b>. La pala se apoya <b>encima</b> del bastidor (cota superior del marco: 820 mm): el poste sale del travesaño superior RHS 100×50×3, la corona del yugo se suelda a su extremo y dos brazos tubulares Ø30 llevan el apoyo a las barras laterales, con el bloqueo de altura en el frontal del travesaño.</li>
    </ul>
</td>
<td style="width:50%; background:#ffffff; border-bottom:none; padding:0 0 0 10pt;">
    <h3>3.4 · Asas y variantes de agarre</h3>
    <ul>
      <li><b>Prono ancho (barra de 1100 mm):</b> mangos moleteados centrados a ±434 mm. Codos abiertos 45–60°: énfasis en dorsal ancho, redondo mayor, trapecio medio y deltoides posterior.</li>
      <li><b>Semi-prono ±20°:</b> empuñaduras centradas a ±385 mm, longitud 150 mm. Postura intermedia que reduce la tensión en el manguito rotador y facilita el agarre con muñeca neutra.</li>
      <li><b>Neutro vertical:</b> empuñaduras a ±245 mm, paralelas al riel. Codos cerrados: mayor recorrido de dorsal y redondo mayor.</li>
      <li>Estructura de tubos de acero soldados (postes Ø32, barra Ø32, arcos Ø30, ramas Ø28) con mangos huecos de inox Ø33 mm en tres bandas moleteadas.</li>
    </ul>
</td>
</tr></table>
<h3>3.5 · Bancada, rampa y estabilidad del usuario</h3>
<p>El reposapiés tiene <b>736 mm</b> de ancho y son <b>dos placas de aluminio 5052-H32 de 5 mm</b> (anodizado bronce): una plana de 736×435 mm (cota 250 mm) y otra inclinada a 45° de 736×368 mm que asciende hasta <b>510 mm</b> y actúa como tope de talones y respaldo de seguridad, evitando que el usuario se desplace hacia atrás al tirar. Cada placa es una <b>pieza única de ancho completo</b>, sin división central ni hueco, y descansa sobre <b>dos travesaños RHS 50×30×3 y un travesaño de apoyo de la rampa RHS 100×30×3</b> soldados directamente sobre las dos vigas base laterales; la rampa se apoya en <b>tres largueros RHS 50×30×3</b> (dos en los bordes y uno central) que nacen en el travesaño de apoyo con asiento plano y se unen en un <b>travesaño frontal RHS 50×30×3</b>, sin cartelas de chapa. La zona plana permite colocar los pies a la anchura de la cadera; cuatro bandas de goma EPDM antideslizante por placa y 6 tornillos M8 por placa completan el conjunto.</p>
<h3>3.6 · Carga central y seguridad</h3>
<p>El cuerno de carga va soldado por su brida (160×160×14 mm con cubo de refuerzo) a la placa frontal del carrito y se extiende <b>366 mm</b> en dirección normal al riel (hacia delante y arriba, 30° sobre la horizontal), con Ø49.8 mm y 285 mm de longitud útil. Los discos se apilan contra el tope de goma de raíz y se bloquean con un collar de retención rápido anodizado naranja, un tornillo M8 y un pasador de seguridad Ø10. Esta disposición evita los pares de vuelco laterales del cuerno único lateral de la variante de la foto y deja libre el plano de paso del usuario.</p>
<img class="full" src="../planos/LR60_04_Esquema_Biomecanico.png" />
<div class="caption">Figura 1 · Esquema biomecánico y mapa de ajuste antropométrico de la pala (9 posiciones × 20 mm).</div>
"""

sec4 = f"""
<h2>4 · Antropometría y ajuste de la pala</h2>
<p>Se ha construido un modelo antropométrico en el plano sagital: estatura H; longitud cadera–hombro 0,29 H; brazo funcional (hombro–centro del mango) 0,365 H + 30 mm de protracción escapular; contacto pectoral en el centro de la pala con 0,11·H/1,75 de desplazamiento al hombro y 0,035·H/1,75 de espesor torácico. Para cada estatura se resuelve la posición de pala que sitúa el brazo casi extendido (100 % del alcance funcional) al inicio del recorrido y se elige la posición discreta más cercana de las 9 disponibles.</p>
<table>
<tr><th>Estatura (cm)</th><th>Desplaz. ideal (mm)</th><th>Posición elegida (mm)</th><th>Nº de posición</th><th>Dist. hombro–mango inicio (mm)</th><th>% alcance funcional</th><th>Dist. hombro–mango final (mm)</th><th>Ángulo brazo–riel</th></tr>
{ergo_table}
</table>
<div class="note"><b>Lectura práctica:</b> usuarios de 150–155 cm usan la posición 1 (−120 mm); 160 → 2; 165 → 3; 170 → 4; <b>175 cm → 5 (−40 mm)</b>; 180–185 → 6; 190 cm → 7 (ajuste 0 mm, altura mostrada 1241 mm); 195 → 8; 200 → 9 (+40 mm). El rango de altura de la pala es de 1137 a 1276 mm sobre el suelo. Todos los usuarios quedan dentro del 98,4–101,1 % de su alcance funcional al inicio.</div>
<h3>4.1 · Resortes, carga inicial y sensación de resistencia</h3>
<p>La masa móvil (carrito + asas + cuerno, sin discos) es de <b>{eur(P['moving_mass_kg'],1)} kg</b>, que a 60° supone una resistencia equivalente de <b>{eur(P['initial_resistance_kg_eq'],1)} kg-eq</b> (sin fricción). Los dos resortes helicoidales (D medio 54 mm, alambre Ø4.2 mm, 11 espiras activas, G = 79,3 GPa) tienen una constante k ≈ 1,78 N/mm cada uno, <b>k total ≈ 3,56 N/mm</b>. Montados con longitud libre ≈ 252 mm entre sus asientos (longitud instalada 205 mm), precargan ≈ <b>167 N</b>, prácticamente el peso del carrito a lo largo del riel (19,53 × 9,81 × sin 60° = 165,9 N). Al inicio del tirón el usuario casi solo mueve los discos; al salir de los resortes aparece la masa móvil completa. Los topes superiores de poliuretano de 92 Shore A (5 mm, anillo Ø62) amortiguan el final del recorrido contra la cara trasera del travesaño superior.</p>
<h3>4.2 · Selección de materiales y acabados</h3>
<table>
<tr><th>Elemento</th><th>Material / especificación</th><th>Acabado</th></tr>
<tr><td>Largueros, travesaño superior, vigas base laterales</td><td>Acero S355, RHS 100×50×3 mm</td><td>Granallado + epoxi/poliéster negro texturizado</td></tr>
<tr><td>Refuerzos diagonales y bancada</td><td>Acero S355: tubo RHS 50×50×3 (refuerzos) y RHS 50×30×3 / RHS 100×30×3 (bancada y rampa), todo de 3 mm de pared</td><td>Mismo epoxi negro</td></tr>
<tr><td>Ejes de guía</td><td>42CrMo4 bonificado, Ø40 mm, templado por inducción 58–62 HRC</td><td>Cromo duro ≥ 20 µm, Ra ≤ 0,2 µm</td></tr>
<tr><td>Cojinetes</td><td>4 × LM40UU sellados (40×60×80 mm), C = 2160 N, C0 = 4020 N</td><td>Grasa de litio EP2, retenes de fieltro</td></tr>
<tr><td>Carrito</td><td>Aluminio 6061-T6: caja hueca de 6 mm de pared + placa frontal de 8 mm</td><td>Anodizado grafito</td></tr>
<tr><td>Yugo lateral de pala</td><td>Corona de aluminio 6061-T6; brazos tubulares Ø30×3 soldados; barras laterales 340×74×10 mm con rebaje mecanizado</td><td>Anodizado grafito / natural</td></tr>
<tr><td>Poste telescópico y guía</td><td>Poste aluminio 6061-T6 76×76×5 mm con 9 taladros (desliza engrasado en el alojamiento de 80×80 del travesaño superior RHS 100×50×3); pasador Ø12,6 inox</td><td>Anodizado natural / epoxi negro / pomo naranja</td></tr>
<tr><td>Asas y cuerno</td><td>Tubos de acero soldados (Ø32, Ø30 y Ø28) y acero cromado; mangos huecos inox Ø33 mm moleteados</td><td>Epoxi negro / cepillado / cromo</td></tr>
<tr><td>Placas de bancada</td><td>Aluminio 5052-H32 de 5 mm</td><td>Anodizado bronce titanio + bandas EPDM</td></tr>
<tr><td>Pala</td><td>Espuma HR 55 kg/m³, piel PU negra, respaldo aluminio 6061-T6 8 mm</td><td>Costura reforzada, canal esternal</td></tr>
<tr><td>Tornillería</td><td>Acero 8.8/10.9 óxido negro y A4-70 en zonas vistas</td><td>Fijación con frenatrones o Loctite 243</td></tr>
</table>
"""

sec5 = f"""
<h2>5 · Arquitectura mecánica, cálculos y verificaciones</h2>
<h3>5.1 · Cadena de carga y guiado lineal</h3>
<p>Los discos se apoyan en el cuerno central, soldado por su brida de 160×160×14 mm a la placa frontal del carrito (placa de 8 mm con 6 tornillos M10 a la caja). El carrito es una caja de aluminio 6061-T6 de 200 × 130 × 330 mm con paredes de 6 mm, que aloja cuatro cojinetes LM40UU (dos por eje, separados 100 mm entre centros). Los ejes Ø40 mm (840 mm) se fijan con collar y prisionero en el travesaño inferior (s = 50 mm) y su extremo superior topa simplemente contra la cara trasera del travesaño superior (s = 890 mm); la luz entre apoyos es de <b>840 mm</b>. El carrito (caja hueca) lleva taladros de paso Ø42,5 en sus paredes extremas y una abertura central de 84×84 mm en la pared superior, por la que el poste de la pala puede entrar en la cámara hueca cuando coinciden el ajuste más bajo de pala y el final de carrera. El recorrido total es de 360 mm y el carrito queda siempre dentro de la zona guiada.</p>
<table>
<tr><th>Comprobación</th><th>Hipótesis / fórmula</th><th>Resultado</th><th>Valoración</th></tr>
<tr><td>Componente útil por disco</td><td>F<sub>∥</sub> = m·g·sin 60°</td><td>0,866 · m·g (86,6 % del peso)</td><td class="ok">Alta eficiencia</td></tr>
<tr><td>Carga normal por cojinete (150 kg discos)</td><td>N = (m<sub>discos</sub> + m<sub>móvil</sub>)·g·cos 60° / 4</td><td>{eur(CALC['normal_per_bearing_150kg_N'],0)} N estáticos</td><td class="ok">C = 2160 N; C0 = 4020 N</td></tr>
<tr><td>FS dinámico del cojinete (150 kg, 2,5 g)</td><td>C / (2,5 · N)</td><td>{eur(CALC['bearing_dyn_SF_150kg_2p5g'],1)}</td><td class="ok">Holgado</td></tr>
<tr><td>FS estático del cojinete (150 kg)</td><td>C0 / N</td><td>{eur(CALC['bearing_static_SF_150kg'],1)}</td><td class="ok">Muy holgado</td></tr>
<tr><td>Carga normal por cojinete (250 kg totales)</td><td>250·g·0,5/4</td><td>{eur(CALC['normal_per_bearing_250kg_N'],0)} N</td><td class="ok">Referencia</td></tr>
<tr><td>FS dinámico del cojinete (250 kg, 2,5 g)</td><td>C / (2,5 · N)</td><td>{eur(CALC['bearing_dyn_SF_250kg_2p5g'],2)}</td><td class="ok">Aceptable</td></tr>
<tr><td>FS estático del cojinete (250 kg)</td><td>C0 / N</td><td>{eur(CALC['bearing_static_SF_250kg'],1)}</td><td class="ok">Elevado</td></tr>
<tr><td>Deflexión máxima del eje (150 kg discos)</td><td>δ = F<sub>eje</sub>·L³ / (48·E·I), L = 840 mm, I = π·40⁴/64, E = 210 GPa</td><td>{eur(CALC['shaft_defl_150kg_mm'],2)} mm</td><td class="ok">Precisión lineal adecuada</td></tr>
<tr><td>Deflexión máxima del eje (250 kg totales)</td><td>Misma fórmula</td><td>{eur(CALC['shaft_defl_250kg_mm'],2)} mm</td><td class="ok">Aceptable para carga nominal</td></tr>
<tr><td>Masa móvil</td><td>Carrito + asas + cuerno (CAD)</td><td>{eur(P['moving_mass_kg'],1)} kg</td><td>—</td></tr>
<tr><td>Resistencia inicial equivalente</td><td>m<sub>móvil</sub> · sin 60°</td><td>{eur(P['initial_resistance_kg_eq'],1)} kg-eq</td><td>Más fricción (2–3 %)</td></tr>
<tr><td>Resortes</td><td>k = G·d⁴/(8·D³·N<sub>a</sub>); 2 unidades en paralelo</td><td>k ≈ 1,78 N/mm c/u (3,56 N/mm total); precarga ≈ 167 N</td><td class="ok">Equilibra el carrito</td></tr>
</table>
<h3>5.2 · Rigidez del bastidor y de la bancada</h3>
<ul>
<li><b>Chasis en escalera:</b> dos largueros RHS 100×50×3 mm separados 450 mm entre centros (ancho exterior 500 mm), unidos por un <b>único travesaño superior RHS 100×50×3 mm</b> de 400 mm (s = 890…940 mm, el mismo perfil que los largueros) y por el travesaño inferior de guías RHS 80×50×3 mm (s = 50 mm). El travesaño superior se corta a plano en la cota 820 mm, enrasado con los largueros, y lleva un <b>alojamiento pasante de 80×80 mm</b> que atraviesa sus dos paredes de 3 mm (50 mm de longitud de guiado para el poste de 76×76) y el taladro Ø13 del pasador de altura en la pared frontal. La rigidez a flexión en el plano del riel la aporta el canto de 100 mm orientado según la normal al riel.</li>
<li><b>Dos refuerzos diagonales RHS 50×50×3</b>, uno por lado en el plano de cada marco lateral, ingleteados contra la cara frontal del larguero del chasis y apoyados sobre la viga base lateral: sustituyen a las cartelas caladas y arriostran el ángulo larguero–viga (a 35 mm de la caja del carrito en reposo). Se elimina el travesaño trasero inferior entre largueros: el arriostramiento lateral lo dan los dos refuerzos y la pletina trasera continua de anclaje.</li>
<li><b>Dos vigas base laterales RHS 100×50×3 mm</b>, una por cada lado en el mismo plano vertical que los largueros del chasis (y = ±225 mm), de 1,15 m cada una (extremos abiertos o con tapón de plástico). Su extremo trasero se ingletea contra la cara frontal de los largueros y el delantero apoya sobre las patas delanteras 60×60×3 mm (94 mm de altura). La unión entre la parte delantera (patas y rampa) y la trasera (chasis) se reparte entre los dos laterales. El apoyo en el suelo son <b>dos pletinas continuas de 550 mm</b>: trasera de 184×550×6 mm bajo ambos largueros y delantera de 120×550×8 mm bajo ambas patas, cada una con su base de goma (170×530 y 105×530 mm) y 4 pernos de anclaje M12 (8 en total). Huella total de anclaje 550 mm de ancho.</li>
<li><b>Bancada:</b> <b>dos travesaños RHS 50×30×3 mm de 736 mm</b> bajo la placa plana y un <b>travesaño de apoyo de la rampa RHS 100×30×3 mm de 736 mm</b>, los tres soldados directamente sobre las dos vigas base laterales y con las bocas extremas cerradas por tapas de 3 mm. El travesaño de apoyo de la rampa queda centrado bajo el borde delantero de la placa plana y sobre las patas delanteras, y recibe los <b>tres largueros RHS 50×30×3 mm</b> de la rampa (dos en los bordes de la placa y uno central), cortados a plano para asentar sobre él; los largueros suben a 45° pegados a la cara inferior de la placa y se unen en un <b>travesaño frontal RHS 50×30×3 mm</b> de 736 mm. No hay cartelas de chapa ni zancas de 2 mm. El reposapiés son <b>dos placas de aluminio de 5 mm de una pieza</b> (plana 736×435 y rampa 736×368, sin bisagra ni tapas traseras), con 4 bandas de goma por placa y 6 tornillos M8 por placa; la rampa apoya directamente (contacto soldado/atornillado) sobre los tres largueros y el travesaño frontal.</li>
<li><b>Simplificación para fabricación en casa:</b> el número de piezas del modelo baja de 159 a {NFEAT} (más de 100 suprimidas; las simétricas idénticas restantes se agrupan como «×2/×4/×8»), sin perder funcionalidad ni rigidez: la viga base central y su placa de asiento, la bisagra de rampa, las tapas traseras de rampa, los largueros y patines del subchasis, el pedal central, la placa de unión del cuerno (ahora soldado), las tapas laterales, ventanas y molduras del carrito, las bridas, topes y anillos de las asas, la arandela y el muelle decorativo del pomo, los patines del poste, las patas de anclaje de los brazos del yugo, el fondo del canal esternal, las cartelas caladas (ahora tubos diagonales RHS 50×50×3), el travesaño trasero inferior, el nodo central mecanizado y la camisa guía (ahora un único travesaño superior RHS 100×50×3), los taladros de eje del travesaño superior, las cartelas de chapa y las zancas RHS 30×28×2 de la rampa (ahora largueros RHS 50×30×3), los travesaños RHS 30×30×2 (ahora RHS 50×30×3 y RHS 100×30×3), los collares ocultos de retención de ejes y toda la rotulación y tornillería decorativa. Las piezas simétricas idénticas (largueros de rampa, topes, arandelas, empuñaduras, tornillos) se agrupan en el modelo como un único objeto «×2 / ×3 / ×4 / ×8».</li>
</ul>
<h3>5.3 · Verificación de colisiones y recorridos</h3>
<p>Se comprobaron las intersecciones volumétricas (operaciones booleanas comunes sobre los sólidos, umbral 5 mm³) con el script <code>scripts/validate_lr60.py</code>: (a) pares internos de la pala (poste, yugo y acolchado) en la posición nominal: <b>0 intersecciones</b>; (b) conjunto de pala (A30) frente a estructura fija (A00) en las 9 posiciones de pala × carro 0/180/360 mm: <b>0 intersecciones</b>; (c) carrito (A20) frente a estructura fija en 13 posiciones de carrera (0…360 mm cada 30 mm): <b>0 intersecciones</b> (los ejes pasan por taladros Ø42,5 de la caja y los retenes Ø33 quedan a 10 mm del travesaño superior en el fin de carrera); (d) carrito frente a pala en las 9 posiciones de pala × carro 0/90/180/270/360 mm: <b>0 intersecciones</b>. Los topes superiores de PU (s = 885…890 mm) quedan a 1 mm de los retenes del carrito en el fin de carrera y los resortes quedan a 2 mm por debajo del retén inferior en reposo.</p>
<p><b>Holguras mínimas en los extremos</b> (pala −120 mm, carro 360 mm; medidas sobre malla fina de 0,2 mm): barra lateral–asa {clr('car360 pad(-120) bar-arch')} mm; corona–travesaño superior {clr('pad(-120) crown-crossbar')} mm; brazo–travesaño superior {clr('pad(-120) arm-crossbar')} mm; poste en el alojamiento {clr('post-crossbar')} mm por cara; respaldo–travesaño superior {clr('pad(-120) backplate-crossbar')} mm; poste–caja del carrito {clr('car360 pad(-120) carriage-post')} mm; carrito–travesaño superior {clr('car360 carriage-crossbar')} mm; retenes–topes superiores {clr('car360 carriage-bumper')} mm; refuerzo diagonal–carrito {clr('car0 carriage-brace')} mm en reposo. En la posición nominal, la corona del yugo queda a {clr('crown-backplate')} mm del respaldo y las barras laterales a 0,4 mm del lateral del acolchado (unión atornillada solidaria).</p>
<h3>5.4 · Soporte de la pala: yugo lateral y bloqueo de altura</h3>
<p>El respaldo de la pala ya no se une al acolchado con una barra central: la unión se realiza con <b>dos barras laterales</b> de aluminio 6061-T6 de 340×74×10 mm (una a cada lado) que abrazan el canto del acolchado y del respaldo y se atornillan a este último con 4 tornillos M8 por lado; un rebaje mecanizado de 4 mm aligera cada barra. La cadena de carga es: acolchado → respaldo de 8 mm → barras laterales → brazos tubulares Ø30×3 mm soldados directamente a las barras → corona de 116×88×34 mm soldada al poste → poste 76×76×5 mm → travesaño superior RHS 100×50×3 → largueros. Los brazos salen de los laterales de la corona, rodean por fuera las esquinas inferiores de la pala (a {clr('pad(-120) arm-crossbar')} mm del travesaño superior en la posición más baja) y entran ingleteados y soldados en las barras laterales; en la inspección booleana los brazos quedan a {clr('arm-foam')} mm del acolchado y a {clr('arm-backplate')} mm del respaldo en todo el recorrido.</p>
<p>El poste (230 mm, aluminio 76×76×5) desliza engrasado dentro del alojamiento pasante de 80×80 mm del travesaño superior RHS 100×50×3 (2 mm de holgura por cara), siempre con 50 mm de guiado (el poste barre por completo las dos paredes del travesaño en las 9 posiciones). El bloqueo de altura es fijo y solidario al travesaño superior: carcasa Ø42×26 mm en su cara frontal, pasador inox Ø12,6 con muelle y pomo naranja Ø46; al desplazar la pala 20 mm el pasador coincide con el taladro siguiente (9 posiciones, de −120 a +40 mm). En la posición más baja la corona queda a {clr('pad(-120) crown-crossbar')} mm del travesaño y el brazo a {clr('pad(-120) arm-crossbar')} mm; en la más alta no hay ningún elemento fijo por encima del bastidor.</p>
<div class="note"><b>Puntos de atención en el uso:</b> (1) bloquear siempre el collar del cuerno antes de soltar las asas; (2) extraer el pasador de altura antes de mover la pala y comprobar que el pasador ha entrado completamente; (3) no superar los 5 discos bumper de 20 kg ni los 6 discos de competición de 25 kg; (4) revisar el apriete de los tornillos de retenes y el nivel de grasa de los LM40UU cada 6 meses en uso comercial.</div>
"""

sec6 = f"""
<h2>6 · Vistas, planos y detalles</h2>
<img class="full" src="img/LR60_Hero_Cargado.png" />
<div class="caption">Figura 2 · Configuración cargada con el disco demo de 20 kg (A24 visible).</div>
<img class="full" src="img/LR60_Vista_Usuario.png" />
<div class="caption">Figura 3 · Vista desde el lado del usuario: la pala queda en la parte superior del poste, con el canal esternal visible y la bancada en primer plano.</div>
<div class="pagebreak"></div>
<h3>6.1 · Planos cotizados</h3>
<img class="full" src="../planos/LR60_01_Alzado_Lateral_Cotizado.png" />
<div class="caption">Plano 1 · Alzado lateral cotizado (1654 × 1241 mm; rampa 510 mm; riel 60°; pala 49°; carrera 360 mm).</div>
<img class="full" src="../planos/LR60_02_Alzado_Frontal_Cotizado.png" />
<div class="caption">Plano 2 · Alzado frontal cotizado (1100 mm entre topes de asas; 550 mm de huella; 736 mm de plataforma).</div>
<div class="pagebreak"></div>
<img class="full" src="../planos/LR60_03_Planta_Cotizada.png" />
<div class="caption">Plano 3 · Vista en planta cotizada (1654 × 1100 mm; cuerno centrado; bancada de 736 mm).</div>
<img class="full" src="img/LR60_Detalle_Carrito_Asas_Cuerno.png" />
<div class="caption">Figura 4 · Detalle del carrito, los tres pares de agarre y el cuerno de carga central.</div>
<div class="pagebreak"></div>
<img class="full" src="img/LR60_Cinematica_y_Ajustes.png" />
<div class="caption">Figura 5 · Cinemática: reposo, punto medio, final de carrera y posiciones extremas de la pala; todas las combinaciones verificadas son libres de colisión.</div>
<img class="full" src="img/LR60_Detalle_Pala_Mastil.png" />
<div class="caption">Figura 6 · Detalle de la pala acolchada y el mástil telescópico.</div>
"""

sec7 = f"""
<h2>7 · Lista de materiales y masa estimada</h2>
<table>
<tr><th>Módulo / conjunto</th><th class="num">Masa CAD (kg)</th></tr>
{mod_table}
</table>
<p class="small">Masa calculada a partir de los volúmenes sólidos del modelo y las densidades de cada material (acero 7,85 g/cm³; inox 7,90; aluminio 2,70; caucho 1,15; PU 1,20; UHMW 0,94; espuma+piel 160 kg/m³ efectivos). Es una estimación de diseño; el peso real variará con el grosor de soldaduras, redondeos, tornillería no modelada y recubrimientos.</p>
<h3>7.1 · Estructura del archivo FreeCAD</h3>
<p>El archivo <code>TBarLinearRow_LR60.FCStd</code> (FreeCAD 26.3) contiene el árbol <code>LR60_Linear_Row</code> con los conjuntos <b>A00_Estructura</b> (módulos E01–E09; E09 es el bloqueo de altura fijo), <b>A20_Carrito_Movil</b> (A21–A24) y <b>A30_Pala_Altura</b> (A31 poste, A32 yugo lateral con corona/brazos/barras, A33 pala acolchada). Cada pieza es un objeto <code>Part::Feature</code> con color y material asignados. Los orígenes auxiliares están ocultos para una visualización limpia.</p>
<ul>
<li><b>Ajuste de carrera:</b> cambiar la celda <code>Parametros.Carro_Set_mm</code> (0–360) o <code>B20</code>. Las expresiones mueven <code>A20_Carrito_Movil</code> a lo largo de +U (0,5·d en X; 0,866·d en Z).</li>
<li><b>Ajuste de altura de pala:</b> cambiar <code>Parametros.Pala_Set_mm</code> (−120 … +40, pasos de 20) o <code>B21</code>. Las expresiones desplazan <code>A30_Pala_Altura</code> (poste + yugo + pala) a lo largo de +U; el bloqueo E09 y el travesaño superior permanecen fijos y el pasador alinea con un taladro del poste en cada paso.</li>
<li><b>Disco demo:</b> activar/ocultar el conjunto <code>A24_Peso_Demo</code> (y sus hijos) para mostrar la máquina descargada o cargada. Por defecto está oculto.</li>
<li><b>Reparametrización:</b> el script <code>scripts/build_l7yx.py</code> contiene el diccionario <code>P</code> con todos los parámetros de diseño; ejecutarlo con <code>freecadcmd</code> regenera el modelo completo (~12 s); <code>scripts/validate_lr60.py</code> repite la validación de colisiones.</li>
</ul>
<h3>7.2 · Archivos entregados</h3>
<table>
<tr><th>Archivo</th><th>Descripción</th></tr>
<tr><td><code>TBarLinearRow_LR60.FCStd</code></td><td>Modelo nativo FreeCAD 26.3, coloreado, con spreadsheet, expresiones y disco demo oculto.</td></tr>
<tr><td><code>entrega/LR60_Linear_Row.FCStd</code></td><td>Copia del modelo nativo en la carpeta de entrega.</td></tr>
<tr><td><code>entrega/LR60_Linear_Row_ENSAMBLE.step</code></td><td>Exportación STEP del conjunto principal (sin disco demo) con 54 sólidos/compuestos.</td></tr>
<tr><td><code>entrega/LR60_Disco_Demo_20kg.step</code></td><td>Exportación STEP del disco bumper demo de 20 kg.</td></tr>
<tr><td><code>entrega/Memoria_LR60.pdf / .html</code></td><td>Esta memoria de diseño.</td></tr>
<tr><td><code>planos/LR60_01…03_*.png</code> y <code>planos/LR60_Planos_y_Biomecanica.pdf</code></td><td>Planos cotizados (lateral, frontal, planta) y hoja de biomecánica.</td></tr>
<tr><td><code>entrega/img/LR60_*.png / .gif</code></td><td>Renders de presentación, detalles, comparativa de poses y animación del recorrido de 360 mm.</td></tr>
<tr><td><code>scripts/</code></td><td>Scripts de generación (build_l7yx.py, l7yx_helpers.py), validación antropométrica, exportación y postproceso; <code>model_data.json</code> y <code>ergonomia_resultados.json</code> con datos de cálculo.</td></tr>
</table>
"""

sec8 = """
<h2>8 · Limitaciones y siguientes pasos</h2>
<ul>
<li>Este documento es una <b>memoria de diseño conceptual y de ingeniería básica</b>; no sustituye los cálculos oficiales de homologación, el cálculo de soldaduras según Eurocódigo 3, el análisis modal ni los ensayos de fatiga de un prototipo (500.000 ciclos) antes de su venta.</li>
<li>El modelo CAD es una representación sólida de diseño: los cojinetes LM40UU van representados por sus retenes y collares exteriores; las uniones soldadas se modelan como sólidos en contacto sin cordones de soldadura individuales.</li>
<li>Antes de fabricar: definir tolerancias generales ISO 2768-mK, tolerancias de mecanizado de los alojamientos de cojinete H7 y de los ejes h6, plan de soldadura y secuencia de montaje, y validar el acceso a los anclajes al suelo.</li>
<li>Para producción en serie se recomienda comprobar el par de apriete del pasador de altura bajo carga y añadir un seguro secundario (arandela de retención o segundo pasador) en el poste telescópico.</li>
</ul>
<div class="footer-note">LR-60 · Memoria de diseño · Documento generado a partir de los datos reales del modelo FreeCAD (<code>model_data.json</code>) y del modelo antropométrico (<code>ergonomia_resultados.json</code>). Las cotas oficiales de referencia pertenecen a Gym Factory L7YX (https://gymfactory.eu/product/l7yx-t-bar-linear-row/).</div>
"""

body = cover + sec1 + sec2.format(mass=eur(P["machine_mass_kg"], 1), demo=eur(P["demo_plate_mass_kg"], 1)) + sec3 + sec4 + sec5 + sec6 + sec7 + sec8
html_doc = f"<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><title>LR-60 · Memoria de diseño</title><style>{CSS}</style></head><body>{body}</body></html>"
out_html = os.path.join(PROJECT, "entrega", "Memoria_LR60.html")
open(out_html, "w", encoding="utf-8").write(html_doc)
print("wrote", out_html, len(html_doc), "bytes")
