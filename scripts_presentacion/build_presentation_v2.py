import os
import re
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement

BASE_DIR = os.path.dirname(__file__)
ASSETS   = os.path.join(BASE_DIR, "assets_v2")
OUT_PPTX = os.path.join(BASE_DIR, "Distribucion_Exponencial_y_Pareto_UTP_2026.pptx")

# Dark Keynote Palette (Obsidian + Electric Sky Cyan + Vivid Coral-Amber)
BG         = RGBColor(0x0A, 0x0E, 0x17)  # Primary slide canvas
SURFACE    = RGBColor(0x11, 0x18, 0x27)  # Flat subtle elevation
SURFACE_2  = RGBColor(0x16, 0x20, 0x33)  # Secondary subtle panel
HAIRLINE   = RGBColor(0x1E, 0x29, 0x3B)  # Architectural divider
BORDER     = RGBColor(0x26, 0x33, 0x4A)  # Subtle crisp border

TEXT       = RGBColor(0xF8, 0xFA, 0xFC)  # Pure crisp white
TEXT_SEC   = RGBColor(0xCB, 0xD5, 0xE1)  # Readable light slate
MUTED      = RGBColor(0x94, 0xA3, 0xB8)  # Muted captions / metadata
DIM        = RGBColor(0x64, 0x74, 0x8B)  # Footer / subtle accents

# Semantic Accents
EXP_HI     = RGBColor(0x38, 0xBD, 0xF8)  # Luminous cyan (Exponencial)
EXP_SOFT   = RGBColor(0xBA, 0xE6, 0xFD)  # Soft ice highlight
EXP_BG     = RGBColor(0x07, 0x1A, 0x26)  # Deep petrol teal (section bg / panel)
EXP_PANEL  = RGBColor(0x0B, 0x22, 0x34)  # Tinted teal flat panel
EXP_BORD   = RGBColor(0x14, 0x42, 0x5E)  # Subtle teal hairline

PAR_HI     = RGBColor(0xFB, 0x92, 0x3C)  # Luminous coral-amber (Pareto)
PAR_SOFT   = RGBColor(0xFE, 0xD7, 0xAA)  # Warm peach highlight
PAR_BG     = RGBColor(0x1F, 0x0E, 0x08)  # Deep burnt espresso (section bg)
PAR_PANEL  = RGBColor(0x28, 0x15, 0x0D)  # Tinted terracotta flat panel
PAR_BORD   = RGBColor(0x5A, 0x2B, 0x16)  # Subtle terracotta hairline

MINT_HI    = RGBColor(0x6E, 0xE7, 0xB7)  # Subtle mint highlight (median/safe)
RED_PANEL  = RGBColor(0x2A, 0x10, 0x14)
RED_BORD   = RGBColor(0x6E, 0x22, 0x2C)
RED_HI     = RGBColor(0xFC, 0xA5, 0xA5)

# Fonts (verified installed in C:\Windows\Fonts)
FONT_DISPLAY = "Montserrat"
FONT_BODY    = "Rubik"

TOTAL_SLIDES = 17
_RICH_RE = re.compile(r"(_\{[^}]+\}|\^\{[^}]+\})")


def kill_shadow(shape):
    """Strip all default PowerPoint/LibreOffice theme shadows for pure flat design."""
    shape.shadow.inherit = False
    sp = shape._element
    # Zero out theme effectRef inside p:style so LibreOffice does not draw default shadows
    for child in sp:
        if child.tag.endswith("style"):
            for sub in child:
                if sub.tag.endswith("effectRef"):
                    sub.set("idx", "0")
    # Also ensure empty a:effectLst inside spPr
    spPr = sp.spPr
    for child in list(spPr):
        if child.tag.endswith("effectLst"):
            spPr.remove(child)
    eff = OxmlElement("a:effectLst")
    spPr.append(eff)


def add_rich_runs(p, text, font_name=FONT_BODY, font_size=14.5, bold=False, italic=False, color=TEXT_SEC):
    parts = _RICH_RE.split(text)
    for part in parts:
        if not part:
            continue
        baseline = None
        content = part
        if part.startswith("_{") and part.endswith("}"):
            content = part[2:-1]
            baseline = "-25000"
        elif part.startswith("^{") and part.endswith("}"):
            content = part[2:-1]
            baseline = "30000"
        run = p.add_run()
        run.text = content
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
        if baseline is not None:
            run._r.get_or_add_rPr().set("baseline", baseline)


def set_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_rgb=None, border_rgb=None,
             border_pt=0.75, rounded=False, radius=0.05):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(stype, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    if fill_rgb is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_rgb
    else:
        sh.fill.background()
    if border_rgb is not None:
        sh.line.color.rgb = border_rgb
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    kill_shadow(sh)
    return sh


def add_line(slide, left, top, width, height=0.012, color=HAIRLINE):
    return add_rect(slide, left, top, width, height, fill_rgb=color, border_rgb=None)


def add_text(slide, left, top, width, height, text="", font_name=FONT_BODY,
             font_size=14.5, bold=False, italic=False, color=TEXT_SEC,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.24,
             margin_lr=0.02, margin_tb=0.02, para_space_after=4):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)
    if text:
        lines = text.split("\n")
        for idx, line in enumerate(lines):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
            if idx < len(lines) - 1:
                p.space_after = Pt(para_space_after)
            add_rich_runs(p, line, font_name=font_name, font_size=font_size,
                          bold=bold, italic=italic, color=color)
    return tb


def add_lead_bullets(slide, left, top, width, height, items, font_size=14.0,
                     dot_color=EXP_HI, text_color=TEXT_SEC, space_after=10, line_spacing=1.24):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing

        r_dot = p.add_run()
        r_dot.text = "●  "
        r_dot.font.name = FONT_BODY
        r_dot.font.size = Pt(8.5)
        r_dot.font.color.rgb = dot_color

        if isinstance(item, tuple):
            lead, body = item
            add_rich_runs(p, lead + " ", font_name=FONT_BODY, font_size=font_size, bold=True, color=TEXT)
            add_rich_runs(p, body, font_name=FONT_BODY, font_size=font_size, bold=False, color=text_color)
        else:
            add_rich_runs(p, item, font_name=FONT_BODY, font_size=font_size, bold=False, color=text_color)
    return tb


def add_img(slide, filename, left, top, max_w, max_h, align_x="center", align_y="center"):
    path = os.path.join(ASSETS, filename)
    with Image.open(path) as im:
        pw, ph = im.size
    aspect = pw / ph
    box_aspect = max_w / max_h
    if aspect >= box_aspect:
        w = max_w
        h = max_w / aspect
    else:
        h = max_h
        w = max_h * aspect

    if align_x == "center":
        x = left + (max_w - w) / 2
    elif align_x == "right":
        x = left + (max_w - w)
    else:
        x = left

    if align_y == "center":
        y = top + (max_h - h) / 2
    elif align_y == "bottom":
        y = top + (max_h - h)
    else:
        y = top

    return slide.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None, sz="6"):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag, col_hex in {"lnT": top, "lnB": bottom, "lnL": left, "lnR": right}.items():
        for child in list(tcPr):
            if child.tag.endswith(tag):
                tcPr.remove(child)
        ln = OxmlElement(f"a:{tag}")
        ln.set("w", str(int(sz) * 12700 // 8))
        if col_hex is None:
            ln.append(OxmlElement("a:noFill"))
        else:
            sf = OxmlElement("a:solidFill")
            c = OxmlElement("a:srgbClr")
            c.set("val", col_hex)
            sf.append(c)
            ln.append(sf)
        tcPr.append(ln)


def style_cell(cell, text, font_size=12.0, bold=False, color=TEXT_SEC,
               fill_rgb=BG, align=PP_ALIGN.LEFT, border_bottom="1E293B"):
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill_rgb
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.14)
    cell.margin_right = Inches(0.14)
    cell.margin_top = Inches(0.08)
    cell.margin_bottom = Inches(0.08)
    set_cell_borders(cell, bottom=border_bottom, sz="6")

    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.15
    add_rich_runs(p, text, font_name=FONT_BODY, font_size=font_size, bold=bold, color=color)


def add_chrome(slide, title, accent_rgb, slide_num, subtitle=None):
    """Minimal Swiss-Keynote slide header & subtle footer (no eyebrow spam, no heavy lines)."""
    set_bg(slide, BG)

    # Bold geometric headline
    add_text(
        slide, 0.72, 0.42, 11.8, 0.56,
        text=title, font_name=FONT_DISPLAY, font_size=25.5, bold=True, color=TEXT, line_spacing=1.1
    )
    if subtitle:
        add_text(
            slide, 0.72, 0.98, 11.8, 0.34,
            text=subtitle, font_name=FONT_BODY, font_size=13.5, color=MUTED
        )
        add_line(slide, 0.72, 1.38, 11.89, 0.012, color=HAIRLINE)
        add_line(slide, 0.72, 1.372, 0.75, 0.028, color=accent_rgb)
    else:
        add_line(slide, 0.72, 1.08, 11.89, 0.012, color=HAIRLINE)
        add_line(slide, 0.72, 1.072, 0.75, 0.028, color=accent_rgb)

    # Whisper-quiet footer
    add_text(
        slide, 0.72, 7.05, 8.0, 0.28,
        text="Estadística · UTP 2026",
        font_name=FONT_BODY, font_size=9.5, color=DIM
    )
    add_text(
        slide, 11.4, 7.05, 1.21, 0.28,
        text=f"{slide_num:02d} / {TOTAL_SLIDES:02d}",
        font_name=FONT_DISPLAY, font_size=9.5, bold=True, color=DIM, align=PP_ALIGN.RIGHT
    )


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text.strip()


# ===========================================================================
# HUMAN READING SCRIPT (also embedded in slide notes + exported to MD & PDF)
# ===========================================================================
SCRIPT = {}


def register_script(num, screen_cue, speaker, spoken_text):
    SCRIPT[num] = {
        "num": num,
        "cue": screen_cue,
        "speaker": speaker,
        "text": spoken_text.strip(),
    }


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # -----------------------------------------------------------------------
    # SLIDE 1 — PORTADA
    # -----------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, BG)

    # Full-bleed seamless right curve artwork
    add_img(s1, "cover.png", 6.45, 0.45, 6.45, 6.60)

    # Course tag pill (minimal, single accent use)
    add_rect(s1, 0.78, 1.02, 2.75, 0.38, fill_rgb=SURFACE, border_rgb=BORDER, border_pt=0.8, rounded=True, radius=0.5)
    add_text(s1, 0.78, 1.04, 2.75, 0.34, text="ESTADÍSTICA · UTP 2026",
             font_name=FONT_DISPLAY, font_size=10.0, bold=True, color=EXP_HI, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Massive clean display headline
    add_text(
        s1, 0.76, 1.72, 5.55, 2.35,
        text="Distribución\nExponencial\ny de Pareto",
        font_name=FONT_DISPLAY, font_size=40, bold=True, color=TEXT, line_spacing=1.08, para_space_after=0
    )

    add_text(
        s1, 0.78, 4.30, 5.30, 0.90,
        text="Modelos continuos de probabilidad:\ndel tiempo entre eventos a los valores extremos.",
        font_name=FONT_BODY, font_size=15.5, color=TEXT_SEC, line_spacing=1.32, para_space_after=2
    )

    add_line(s1, 0.78, 5.45, 4.40, 0.015, color=HAIRLINE)

    add_text(s1, 0.78, 5.68, 5.2, 0.28, text="Mariano Alejandro Orrego Zapata",
             font_name=FONT_BODY, font_size=16, bold=True, color=TEXT)
    add_text(s1, 0.78, 6.02, 5.2, 0.28, text="Felipe Ladino",
             font_name=FONT_BODY, font_size=16, bold=True, color=TEXT)

    register_script(
        1,
        "Portada: título, nombres (Mariano Alejandro Orrego Zapata y Felipe Ladino) y gráfica comparando la curva azul (Exponencial) con la naranja (Pareto).",
        "Mariano",
        """Buenas tardes a todos, profe y compañeros. Hoy con Felipe les vamos a exponer dos distribuciones continuas de probabilidad que se usan muchísimo en estadística aplicada: la distribución Exponencial y la distribución de Pareto.

Antes de entrar en fórmulas, miren un segundo la gráfica de la derecha porque ahí ya está la idea principal de toda la charla. Las dos curvas son positivas y caen hacia la derecha, pero fíjense en la cola: la azul, que es la Exponencial, baja rápido y se pega casi a cero muy pronto; en cambio la naranja, que es la de Pareto, cae mucho más despacio. Eso quiere decir que en Pareto los valores muy grandes o extremos siguen teniendo una probabilidad importante, mientras que en la Exponencial casi no ocurren."""
    )
    set_notes(s1, SCRIPT[1]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 2 — MAPA DE LA EXPOSICIÓN (Asymmetric Editorial Split — NO BOXES!)
    # -----------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, BG)

    # Left big editorial column
    add_text(s2, 0.78, 1.35, 4.35, 1.80, text="Qué vamos\na ver hoy",
             font_name=FONT_DISPLAY, font_size=38, bold=True, color=TEXT, line_spacing=1.08, para_space_after=0)
    add_text(s2, 0.78, 3.35, 4.20, 1.50,
             text="Dos modelos continuos que responden preguntas opuestas: cuánto esperar entre eventos normales y cómo medir fenómenos dominados por extremos.",
             font_name=FONT_BODY, font_size=15.0, color=MUTED, line_spacing=1.35)

    # Bottom subtle color key
    add_rect(s2, 0.78, 5.38, 0.26, 0.08, fill_rgb=EXP_HI)
    add_text(s2, 1.15, 5.27, 3.5, 0.30, text="Azul: Distribución Exponencial", font_name=FONT_BODY, font_size=12.5, color=EXP_SOFT)
    add_rect(s2, 0.78, 5.76, 0.26, 0.08, fill_rgb=PAR_HI)
    add_text(s2, 1.15, 5.65, 3.5, 0.30, text="Naranja: Distribución de Pareto", font_name=FONT_BODY, font_size=12.5, color=PAR_SOFT)

    # Right clean architectural hairline list (zero boxes!)
    rows_agenda = [
        ("01", EXP_HI, "Distribución Exponencial",
         "Definición clara, relación con Poisson, funciones, falta de memoria y ejercicio paso a paso."),
        ("02", PAR_HI, "Distribución de Pareto",
         "Definición, ley de potencia, curva de Lorenz 80/20, divergencia de momentos y ejercicio paso a paso."),
        ("03", TEXT, "Puente matemático y colas",
         "Transformación exacta Y = x_{m} · e^{X}, estimación MLE y contraste numérico de eventos extremos."),
        ("04", MUTED, "Comparación y aplicaciones",
         "Cuándo usar cada distribución en ingeniería, economía y gestión del riesgo."),
    ]
    ry = 1.15
    for num, col, head, desc in rows_agenda:
        add_line(s2, 5.55, ry, 7.05, 0.012, color=HAIRLINE)
        add_text(s2, 5.55, ry + 0.18, 0.85, 0.55, text=num, font_name=FONT_DISPLAY, font_size=24, bold=True, color=col)
        add_text(s2, 6.50, ry + 0.18, 6.05, 0.36, text=head, font_name=FONT_DISPLAY, font_size=16.5, bold=True, color=TEXT)
        add_text(s2, 6.50, ry + 0.58, 6.05, 0.65, text=desc, font_name=FONT_BODY, font_size=13.5, color=TEXT_SEC, line_spacing=1.25)
        ry += 1.40
    add_line(s2, 5.55, ry, 7.05, 0.012, color=HAIRLINE)

    add_text(s2, 0.78, 7.05, 8.0, 0.28, text="Estadística · UTP 2026", font_name=FONT_BODY, font_size=9.5, color=DIM)
    add_text(s2, 11.4, 7.05, 1.21, 0.28, text=f"02 / {TOTAL_SLIDES:02d}", font_name=FONT_DISPLAY, font_size=9.5, bold=True, color=DIM, align=PP_ALIGN.RIGHT)

    register_script(
        2,
        "Mapa en 4 puntos: Exponencial, Pareto, puente matemático entre ambas, y comparación con aplicaciones.",
        "Mariano",
        """La exposición está organizada en cuatro partes bien concretas. Primero arranco yo explicando qué es la distribución Exponencial, sus fórmulas, su propiedad más famosa que es la falta de memoria, y resolvemos un ejercicio completo paso a paso.

Después sigue Felipe con la distribución de Pareto: de dónde sale, qué significa eso de la cola pesada y la regla 80/20, por qué a veces ni siquiera tiene varianza finita, y otro ejercicio resuelto paso a paso.

Al final conectamos las dos distribuciones con una transformación matemática exacta, comparamos qué pasa en los extremos cuando ambas tienen la misma media, y cerramos con sus aplicaciones reales."""
    )
    set_notes(s2, SCRIPT[2]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 3 — SEPARADOR PARTE 1 (Color-drenched Deep Petrol Teal)
    # -----------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_bg(s3, EXP_BG)

    add_img(s3, "sec_exp.png", 6.75, 0.90, 6.20, 5.70)

    add_text(s3, 0.85, 1.35, 3.0, 1.40, text="01", font_name=FONT_DISPLAY, font_size=84, bold=True, color=RGBColor(0x0E, 0x3D, 0x57))
    add_text(s3, 0.85, 2.85, 6.5, 1.65, text="Distribución\nExponencial",
             font_name=FONT_DISPLAY, font_size=46, bold=True, color=TEXT, line_spacing=1.06, para_space_after=0)
    add_line(s3, 0.85, 4.72, 1.60, 0.045, color=EXP_HI)
    add_text(s3, 0.85, 5.02, 5.8, 1.00,
             text="Cómo modelar el tiempo de espera entre eventos aleatorios que ocurren a una tasa constante.",
             font_name=FONT_BODY, font_size=16.5, color=EXP_SOFT, line_spacing=1.32)

    register_script(
        3,
        "Portadilla de la Parte 1: Distribución Exponencial.",
        "Mariano",
        """Arranquemos entonces con la primera parte: la distribución Exponencial."""
    )
    set_notes(s3, SCRIPT[3]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 4 — DEFINICIÓN CLARA DE LA DISTRIBUCIÓN EXPONENCIAL
    # -----------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, "¿Qué es la distribución Exponencial?", EXP_HI, 4)

    # Left: Formal + clear definition (open architectural surface, NO side-stripe!)
    add_rect(s4, 0.72, 1.38, 6.15, 2.82, fill_rgb=EXP_PANEL, border_rgb=EXP_BORD, border_pt=0.9, rounded=True, radius=0.04)
    add_text(s4, 1.00, 1.56, 5.60, 0.34, text="Definición", font_name=FONT_DISPLAY, font_size=14.0, bold=True, color=EXP_HI)
    add_text(
        s4, 1.00, 1.98, 5.60, 2.08,
        text="Es una distribución de probabilidad continua que modela el tiempo (o la distancia) que transcurre hasta que ocurre un evento aleatorio, o el lapso entre dos eventos consecutivos de un proceso de Poisson.\nSe simboliza X ~ Exp(λ), solo toma valores x ≥ 0 y depende de un único parámetro λ > 0.",
        font_name=FONT_BODY, font_size=14.6, color=TEXT, line_spacing=1.34, para_space_after=10
    )

    # Right: 3 clean open explanatory items separated by hairlines (NO boxes!)
    items_def = [
        ("¿Qué representa λ?", "Es la tasa promedio de ocurrencia por unidad de tiempo (por ejemplo, 3 llamadas por hora)."),
        ("Condición clave", "Los eventos ocurren de forma independiente y con una tasa constante, sin desgastarse ni acumularse."),
        ("Vínculo directo con Poisson", "Si N(t) ~ Poisson(λt) cuenta cuántos eventos ocurren en [0, t], el tiempo entre eventos es X ~ Exp(λ)."),
    ]
    iy = 1.38
    for idx, (head, desc) in enumerate(items_def):
        if idx > 0:
            add_line(s4, 7.25, iy - 0.08, 5.36, 0.012, color=HAIRLINE)
        add_text(s4, 7.25, iy + 0.02, 5.36, 0.30, text=head, font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=EXP_HI)
        add_text(s4, 7.25, iy + 0.34, 5.36, 0.58, text=desc, font_name=FONT_BODY, font_size=13.2, color=TEXT_SEC, line_spacing=1.22)
        iy += 0.96

    # Bottom full-width seamless timeline visual
    add_line(s4, 0.72, 4.44, 11.89, 0.012, color=HAIRLINE)
    add_text(s4, 0.72, 4.54, 11.89, 0.30, text="Del conteo discreto (Poisson) al tiempo continuo entre eventos (Exponencial)",
             font_name=FONT_DISPLAY, font_size=12.5, bold=True, color=MUTED)
    add_img(s4, "poisson_timeline.png", 0.72, 4.86, 11.89, 2.05)

    register_script(
        4,
        "Definición completa de la distribución Exponencial, significado de λ, vínculo con Poisson y línea de tiempo abajo.",
        "Mariano",
        """¿Qué es exactamente la distribución Exponencial? Es una distribución de probabilidad continua que nos sirve para modelar tiempos de espera: o cuánto falta hasta que pase un evento, o cuánto tiempo pasa entre un evento y el siguiente.

Solo trabaja con valores mayores o iguales a cero, porque obviamente un tiempo no puede ser negativo, y todo depende de un solo parámetro: lambda (λ), que es la tasa promedio de eventos por unidad de tiempo. Por ejemplo, si a una cafetería llegan en promedio 6 clientes por hora, esa es nuestra tasa λ.

Miren la línea de tiempo de abajo para que quede súper claro cómo se conecta con Poisson, que ya vimos en clase: mientras Poisson es discreta y cuenta cuántos eventos pasaron en un intervalo, la Exponencial es continua y mide cada huequito de tiempo X₁, X₂, X₃ entre evento y evento. Son básicamente dos caras del mismo proceso."""
    )
    set_notes(s4, SCRIPT[4]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 5 — EXPONENCIAL: FUNCIONES Y GRÁFICAS
    # -----------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, "Funciones matemáticas y efecto de λ", EXP_HI, 5)

    # Left: 4 clean open rows separated by hairlines (NO boxy cards!)
    fn_rows = [
        ("Densidad · f(x)", "eq_exp_pdf.png", "Alcanza su pico en x = 0 con altura λ y baja de forma monótona."),
        ("Acumulada · F(x)", "eq_exp_cdf.png", "Probabilidad de que el evento ocurra antes o en el instante x."),
        ("Supervivencia · S(x)", "eq_exp_surv.png", "Probabilidad de que el tiempo de espera supere el valor x."),
        ("Tasa de riesgo · h(x)", "eq_exp_haz.png", "Siempre constante: el riesgo instantáneo no cambia con el tiempo."),
    ]
    fy = 1.32
    for idx, (lab, eq, desc) in enumerate(fn_rows):
        if idx > 0:
            add_line(s5, 0.72, fy - 0.08, 5.45, 0.012, color=HAIRLINE)
        add_text(s5, 0.72, fy, 5.45, 0.28, text=lab, font_name=FONT_DISPLAY, font_size=12.5, bold=True, color=TEXT)
        add_img(s5, eq, 0.72, fy + 0.30, 5.20, 0.52, align_x="left")
        add_text(s5, 0.72, fy + 0.86, 5.45, 0.38, text=desc, font_name=FONT_BODY, font_size=12.2, color=MUTED, line_spacing=1.18)
        fy += 1.40

    # Right: Seamless dark 2-panel PDF/CDF chart
    add_img(s5, "exp_pdf_cdf.png", 6.40, 1.25, 6.22, 5.65)

    register_script(
        5,
        "A la izquierda las cuatro funciones (PDF, CDF, Supervivencia y Riesgo h(x) = λ). A la derecha las gráficas de densidad y acumulada para λ = 0.5, 1 y 2.",
        "Mariano",
        """Aquí tenemos las cuatro funciones con las que uno trabaja en la práctica.

La primera es la densidad, f(x) = λ por e a la menos λx. Si miran la gráfica superior derecha, entre más grande es λ, más alta arranca la curva en cero y más rápido cae. Tiene todo el sentido: si los eventos ocurren con más frecuencia, lo más normal es esperar muy poquito entre uno y otro.

La segunda es la acumulada, F(x) = 1 menos e a la menos λx, que nos da directamente la probabilidad de esperar a lo sumo x. Un dato curioso que se ve en la gráfica de abajo con la línea punteada: sin importar cuánto valga λ, la probabilidad de que el tiempo sea menor que la media siempre es 63.2%.

La tercera es la función de supervivencia, S(x) = e a la menos λx, que nos ahorra pasos cuando nos piden la probabilidad de esperar más de x. Y la cuarta es la tasa de riesgo, h(x) = f(x)/S(x), que siempre da λ constante. Eso significa que el sistema no envejece ni se desgasta."""
    )
    set_notes(s5, SCRIPT[5]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 6 — MOMENTOS Y FALTA DE MEMORIA
    # -----------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "Momentos clave y falta de memoria", EXP_HI, 6)

    # Top open metric strip separated by vertical hairlines (NO boxes!)
    metrics = [
        ("Media", "eq_exp_mean.png", "Igual a la desviación (σ = μ)"),
        ("Varianza", "eq_exp_var.png", "Coeficiente de variación = 1"),
        ("Mediana", "eq_exp_med.png", "≈ 0.693 / λ (menor a la media)"),
        ("Forma", "eq_exp_skew.png", "Asimetría y curtosis fijas"),
    ]
    mw = 2.97
    for i, (lab, eq, sub) in enumerate(metrics):
        mx = 0.72 + i * mw
        if i > 0:
            add_line(s6, mx, 1.38, 0.012, 1.48, color=HAIRLINE)
        add_text(s6, mx + 0.14, 1.35, mw - 0.28, 0.28, text=lab, font_name=FONT_DISPLAY, font_size=12.0, bold=True, color=EXP_HI, align=PP_ALIGN.CENTER)
        add_img(s6, eq, mx + 0.16, 1.68, mw - 0.32, 0.66)
        add_text(s6, mx + 0.12, 2.42, mw - 0.24, 0.42, text=sub, font_name=FONT_BODY, font_size=11.8, color=MUTED, align=PP_ALIGN.CENTER)

    add_line(s6, 0.72, 3.04, 11.89, 0.012, color=HAIRLINE)

    # Bottom left: Memoryless explanation
    add_text(s6, 0.72, 3.24, 5.65, 0.36, text="Propiedad de falta de memoria",
             font_name=FONT_DISPLAY, font_size=16.5, bold=True, color=TEXT)
    add_rect(s6, 0.72, 3.70, 5.65, 0.90, fill_rgb=EXP_PANEL, border_rgb=EXP_BORD, border_pt=0.9, rounded=True, radius=0.06)
    add_img(s6, "eq_exp_mem.png", 0.84, 3.78, 5.42, 0.74)

    add_lead_bullets(s6, 0.72, 4.78, 5.65, 2.15, [
        ("Única en continuas:", "ninguna otra distribución continua cumple exactamente esta igualdad."),
        ("Qué significa:", "si ya esperaste un tiempo s sin que ocurra el evento, la probabilidad de esperar t más es la misma que si acabaras de empezar."),
        ("Dónde no aplica:", "no sirve si una pieza mecánica se desgasta con el uso."),
    ], font_size=13.2, dot_color=EXP_HI, space_after=8)

    # Bottom right: Memoryless dark visual
    add_img(s6, "exp_memoryless.png", 6.58, 3.16, 6.04, 3.72)

    register_script(
        6,
        "Arriba los cuatro momentos (media, varianza, mediana, asimetría y curtosis). Abajo la fórmula de falta de memoria y su demostración visual.",
        "Mariano",
        """Arriba resumimos las medidas principales de la Exponencial. La media es 1 sobre λ, y fíjense en un detalle particular: la desviación estándar también vale 1 sobre λ, o sea que siempre coincide con la media. Además la mediana siempre está por debajo de la media porque la cola derecha jala el promedio hacia arriba.

Ahora, abajo está la propiedad más importante de todas: la falta de memoria. Matemáticamente dice que la probabilidad de esperar más de s + t, sabiendo que ya esperamos s, es exactamente igual a la probabilidad de esperar más de t desde cero. Al hacer el cociente, el término e a la menos λs se cancela.

En la gráfica de la derecha se ve súper claro: si cortamos la curva azul en s y reescalamos la cola que queda para que vuelva a sumar 1, nos aparece la curva punteada naranja, que es idéntica a la curva original arrancando desde cero. En palabras sencillas, al proceso no le importa cuánto tiempo llevas esperando. Y es la única distribución continua que hace esto."""
    )
    set_notes(s6, SCRIPT[6]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 7 — EJERCICIO EXPONENCIAL PASO A PASO (PARTE 1)
    # -----------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, "Ejercicio resuelto · Distribución Exponencial (1/2)", EXP_HI, 7)

    # Clean flat problem box (top full-width)
    add_rect(s7, 0.72, 1.26, 11.89, 0.88, fill_rgb=SURFACE, border_rgb=BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(
        s7, 0.96, 1.34, 11.42, 0.72,
        text="Problema:  A soporte técnico llegan llamadas según un proceso de Poisson con media μ = 10 minutos.\nCalcule:  (a) P(X ≤ 5 min)    (b) P(X > 15 min)    (c) P(X > 15 | X > 10)    (d) Mediana del tiempo de espera.",
        font_name=FONT_BODY, font_size=13.5, color=TEXT, line_spacing=1.28, valign=MSO_ANCHOR.MIDDLE, para_space_after=4
    )

    # Left: Steps 1, 2, 3 spaciously stacked with crisp step badges
    ex1_steps = [
        ("PASO 1", EXP_HI, "Identificar el parámetro λ", "eq_ex1_p1.png",
         "Si la media es 10 min entre llamadas, llegan en promedio 0.1 llamadas por minuto."),
        ("PASO 2", EXP_HI, "Probabilidad de esperar 5 minutos o menos", "eq_ex1_p2.png",
         "Usamos la CDF F(x): hay un 39.35% de probabilidad de recibir llamada en ≤ 5 min."),
        ("PASO 3", PAR_HI, "Probabilidad de esperar más de 15 minutos", "eq_ex1_p3.png",
         "Usamos la supervivencia S(x): en el 22.31% de los casos la espera supera 15 min."),
    ]
    sy = 2.40
    for tag, col, title, eq, note in ex1_steps:
        if sy > 2.5:
            add_line(s7, 0.72, sy - 0.12, 6.00, 0.012, color=HAIRLINE)
        add_text(s7, 0.72, sy, 1.15, 0.28, text=tag, font_name=FONT_DISPLAY, font_size=10.5, bold=True, color=col)
        add_text(s7, 1.88, sy - 0.02, 4.85, 0.30, text=title, font_name=FONT_DISPLAY, font_size=13.2, bold=True, color=TEXT)
        add_img(s7, eq, 0.72, sy + 0.34, 5.95, 0.46, align_x="left")
        add_text(s7, 0.72, sy + 0.86, 5.95, 0.40, text=note, font_name=FONT_BODY, font_size=12.0, color=MUTED, line_spacing=1.18)
        sy += 1.50

    # Right: Shaded dark PDF chart
    add_img(s7, "exp_ex1.png", 6.90, 2.34, 5.72, 4.54)

    register_script(
        7,
        "Ejercicio práctico de soporte técnico (μ = 10 min): pasos 1, 2 y 3 resueltos a la izquierda y gráfica con áreas sombreadas a la derecha.",
        "Mariano",
        """Aterricemos esto con un ejercicio completo paso a paso. Supongamos que a una mesa de soporte técnico llegan llamadas con un tiempo promedio entre llegadas de 10 minutos, y nos piden cuatro cálculos.

En el paso 1 sacamos el parámetro λ. Como la media μ es 1 sobre λ y vale 10 minutos, despejamos y nos da λ = 0.1 llamadas por minuto. Ojo que este paso es clave: si meten el 10 directo en la fórmula en lugar de 0.1, todo el ejercicio queda mal.

En el paso 2 nos piden la probabilidad de esperar 5 minutos o menos. Ahí aplicamos la acumulada: 1 menos e elevado a menos 0.1 por 5, o sea 1 menos e a la menos 0.5, que nos da 0.3935, es decir 39.35%. Es el área azul que ven a la izquierda en la gráfica.

En el paso 3 nos piden esperar más de 15 minutos. Aplicamos directo supervivencia: e a la menos 0.1 por 15, igual a e a la menos 1.5, que da 22.31%. Ese es el pedazo naranja en la cola derecha."""
    )
    set_notes(s7, SCRIPT[7]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 8 — EJERCICIO EXPONENCIAL PASO A PASO (PARTE 2)
    # -----------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "Ejercicio resuelto · Distribución Exponencial (2/2)", EXP_HI, 8,
               subtitle="Continuación: probabilidad condicional (falta de memoria) y mediana")

    # Left Paso 4 (full development + shortcut)
    add_text(s8, 0.72, 1.60, 1.15, 0.28, text="PASO 4", font_name=FONT_DISPLAY, font_size=10.5, bold=True, color=PAR_HI)
    add_text(s8, 1.88, 1.58, 4.90, 0.32, text="Esperar > 15 min dado que ya pasaron 10 min",
             font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=TEXT)

    add_text(s8, 0.72, 2.00, 6.00, 0.26, text="Desarrollo por definición de probabilidad condicional:",
             font_name=FONT_BODY, font_size=12.2, color=MUTED)
    add_img(s8, "eq_ex1_p4a.png", 0.72, 2.30, 5.95, 0.56, align_x="left")

    add_rect(s8, 0.72, 2.98, 5.95, 0.66, fill_rgb=EXP_PANEL, border_rgb=EXP_BORD, border_pt=0.8, rounded=True, radius=0.06)
    add_img(s8, "eq_ex1_p4b.png", 0.86, 3.07, 5.68, 0.48, align_x="left")

    add_text(s8, 0.72, 3.74, 5.95, 0.56,
             text="Resultado: 60.65%. Haber esperado 10 minutos sin llamadas no hace que la siguiente sea más inminente.",
             font_name=FONT_BODY, font_size=12.8, color=TEXT_SEC, line_spacing=1.22)

    add_line(s8, 0.72, 4.46, 5.95, 0.012, color=HAIRLINE)

    # Left Paso 5 (Median vs Mean)
    add_text(s8, 0.72, 4.66, 1.15, 0.28, text="PASO 5", font_name=FONT_DISPLAY, font_size=10.5, bold=True, color=MINT_HI)
    add_text(s8, 1.88, 4.64, 4.90, 0.32, text="Calcular la mediana y compararla con la media",
             font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=TEXT)
    add_img(s8, "eq_ex1_p5.png", 0.72, 5.06, 5.60, 0.54, align_x="left")
    add_text(s8, 0.72, 5.72, 5.95, 0.96,
             text="La mitad de las llamadas llegan antes de 6.93 minutos, aunque el promedio sea 10 minutos. Esa brecha refleja la asimetría hacia la derecha.",
             font_name=FONT_BODY, font_size=12.8, color=TEXT_SEC, line_spacing=1.26)

    # Right chart
    add_img(s8, "exp_ex2.png", 6.90, 1.62, 5.72, 5.10)

    register_script(
        8,
        "Pasos 4 y 5 del ejercicio de soporte técnico: falta de memoria (60.65%) y mediana (6.93 min vs media de 10 min) con gráfica a la derecha.",
        "Mariano",
        """Seguimos con el paso 4, que es el típico inciso de parcial: si ya pasaron 10 minutos sin ninguna llamada, ¿cuál es la probabilidad de esperar más de 15 minutos en total?

Si lo hacemos por la definición de probabilidad condicional, dividimos P(X > 15) sobre P(X > 10), o sea e a la menos 1.5 sobre e a la menos 1, que nos deja e a la menos 0.5, aproximadamente 60.65%. Pero con la propiedad de falta de memoria ni siquiera teníamos que dividir: si ya pasaron 10 minutos y queremos superar los 15, simplemente faltan 5 minutos más, así que es directo P(X > 5). En la gráfica se ve cómo la curva punteada naranja arranca de nuevo en 10.

Y en el paso 5 sacamos la mediana igualando la acumulada a 0.5: nos da ln(2) sobre 0.1, o sea 6.93 minutos. Eso quiere decir que la mitad de las llamadas llegan antes de 7 minutos, aunque el promedio sea 10, porque de vez en cuando hay esperas largas que suben el promedio. Con esto le doy paso a Felipe para que nos explique la distribución de Pareto."""
    )
    set_notes(s8, SCRIPT[8]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 9 — SEPARADOR PARTE 2 (Color-drenched Deep Terracotta-Obsidian)
    # -----------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_bg(s9, PAR_BG)

    add_img(s9, "sec_par.png", 6.75, 0.90, 6.20, 5.70)

    add_text(s9, 0.85, 1.35, 3.0, 1.40, text="02", font_name=FONT_DISPLAY, font_size=84, bold=True, color=RGBColor(0x52, 0x22, 0x10))
    add_text(s9, 0.85, 2.85, 6.5, 1.65, text="Distribución\nde Pareto",
             font_name=FONT_DISPLAY, font_size=46, bold=True, color=TEXT, line_spacing=1.06, para_space_after=0)
    add_line(s9, 0.85, 4.72, 1.60, 0.045, color=PAR_HI)
    add_text(s9, 0.85, 5.02, 5.8, 1.00,
             text="Leyes de potencia, concentración extrema y fenómenos donde una minoría concentra casi todo.",
             font_name=FONT_BODY, font_size=16.5, color=PAR_SOFT, line_spacing=1.32)

    register_script(
        9,
        "Portadilla de la Parte 2: Distribución de Pareto.",
        "Felipe",
        """Gracias Mariano. Ahora pasamos a la segunda parte de la exposición: la distribución de Pareto, que nos cambia por completo la lógica porque aquí entramos al mundo de las colas pesadas y los valores extremos."""
    )
    set_notes(s9, SCRIPT[9]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 10 — DEFINICIÓN CLARA DE LA DISTRIBUCIÓN DE PARETO
    # -----------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, "¿Qué es la distribución de Pareto?", PAR_HI, 10)

    # Top left: Substantive formal + intuitive definition
    add_rect(s10, 0.72, 1.34, 5.85, 2.84, fill_rgb=PAR_PANEL, border_rgb=PAR_BORD, border_pt=0.9, rounded=True, radius=0.04)
    add_text(s10, 1.00, 1.52, 5.30, 0.34, text="Definición", font_name=FONT_DISPLAY, font_size=14.0, bold=True, color=PAR_HI)
    add_text(
        s10, 1.00, 1.92, 5.30, 2.12,
        text="Es una distribución continua de ley de potencia que modela magnitudes positivas a partir de un umbral mínimo x_{m} > 0, donde una fracción pequeña de casos concentra la mayor parte del total.\nPropuesta por Vilfredo Pareto (1896) al estudiar la distribución del ingreso en Italia.",
        font_name=FONT_BODY, font_size=14.2, color=TEXT, line_spacing=1.32, para_space_after=8
    )

    # Bottom left: Two clean parameter columns (open typographic design!)
    add_line(s10, 0.72, 4.38, 5.85, 0.012, color=HAIRLINE)

    add_text(s10, 0.72, 4.56, 2.75, 0.44, text="x_{m} > 0", font_name=FONT_DISPLAY, font_size=24, bold=True, color=PAR_HI)
    add_text(s10, 0.72, 5.04, 2.75, 0.28, text="Parámetro de escala", font_name=FONT_DISPLAY, font_size=12.5, bold=True, color=TEXT)
    add_text(s10, 0.72, 5.36, 2.75, 1.40,
             text="Valor mínimo posible de X (umbral o deducible). Para cualquier x < x_{m}, la probabilidad es exactamente cero.",
             font_name=FONT_BODY, font_size=12.8, color=TEXT_SEC, line_spacing=1.24)

    add_line(s10, 3.64, 4.56, 0.012, 2.15, color=HAIRLINE)

    add_text(s10, 3.84, 4.56, 2.75, 0.44, text="α > 0", font_name=FONT_DISPLAY, font_size=24, bold=True, color=PAR_SOFT)
    add_text(s10, 3.84, 5.04, 2.75, 0.28, text="Índice de forma", font_name=FONT_DISPLAY, font_size=12.5, bold=True, color=TEXT)
    add_text(s10, 3.84, 5.36, 2.75, 1.40,
             text="Controla qué tan pesada es la cola. Entre más pequeño es α, mayor es la desigualdad y más frecuentes los extremos.",
             font_name=FONT_BODY, font_size=12.8, color=TEXT_SEC, line_spacing=1.24)

    # Right: Seamless dark Lorenz curve
    add_img(s10, "pareto_lorenz.png", 6.75, 1.32, 5.86, 5.48)

    register_script(
        10,
        "Definición clara de la distribución de Pareto, sus dos parámetros (x_m y α) y a la derecha la curva de Lorenz mostrando la regla 80/20.",
        "Felipe",
        """¿Qué es la distribución de Pareto? Es una distribución continua de tipo ley de potencia que modela cantidades positivas por encima de un valor mínimo x_m, en fenómenos donde unos pocos casos concentran la gran mayoría del total.

Nació en 1896 cuando el economista italiano Vilfredo Pareto analizó la distribución de la riqueza en Italia y notó que alrededor del 80% de las tierras estaban en manos del 20% de la población.

A diferencia de la Exponencial, Pareto tiene dos parámetros: x_m, que fija el piso o mínimo desde donde arrancan los datos, y alfa (α), que es el parámetro de forma. Ojo con cómo se lee α: entre más pequeño sea α, más pesada es la cola y más desigual es el sistema.

Miren la curva de Lorenz a la derecha: la línea punteada sería igualdad perfecta. A medida que bajamos α de 3 a 1.5 y luego a 1.161, la curva se hunde más hacia la esquina inferior derecha. Exactamente en α = 1.161 pasa por el punto (80%, 20%), es decir, el 80% inferior acumula solo el 20% del total, mientras que el 20% superior concentra el 80%."""
    )
    set_notes(s10, SCRIPT[10]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 11 — PARETO: FUNCIONES Y ESCALA LOG-LOG
    # -----------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, "Funciones matemáticas y escala log-log", PAR_HI, 11)

    p_rows = [
        ("Densidad · f(x)", "eq_par_pdf.png", "Arranca en x = x_{m} con altura α / x_{m} y decae como potencia x^{−(α+1)}."),
        ("Acumulada · F(x)", "eq_par_cdf.png", "Definida para todo x ≥ x_{m}; vale cero por debajo del umbral."),
        ("Supervivencia · S(x)", "eq_par_surv.png", "En escala log-log traza una recta exacta de pendiente −α."),
        ("Tasa de riesgo · h(x)", "eq_par_haz.png", "Decrece con x: cuanto más grande ya es el valor, menor su tasa instantánea."),
    ]
    fy = 1.32
    for idx, (lab, eq, desc) in enumerate(p_rows):
        if idx > 0:
            add_line(s11, 0.72, fy - 0.08, 5.48, 0.012, color=HAIRLINE)
        add_text(s11, 0.72, fy, 5.48, 0.28, text=lab, font_name=FONT_DISPLAY, font_size=12.5, bold=True, color=TEXT)
        add_img(s11, eq, 0.72, fy + 0.30, 5.38, 0.52, align_x="left")
        add_text(s11, 0.72, fy + 0.86, 5.48, 0.38, text=desc, font_name=FONT_BODY, font_size=12.2, color=MUTED, line_spacing=1.18)
        fy += 1.40

    add_img(s11, "pareto_pdf_loglog.png", 6.42, 1.25, 6.20, 5.65)

    register_script(
        11,
        "A la izquierda las cuatro funciones de Pareto (densidad, acumulada, supervivencia log-log y riesgo decreciente). A la derecha densidad y gráfica log-log.",
        "Felipe",
        """Veamos ahora las funciones matemáticas de Pareto y comparémoslas con las de la Exponencial.

La densidad es α por x_m a la α sobre x elevado a α + 1. Como la variable x está en el denominador elevada a una potencia, la caída es mucho más lenta que una exponencial negativa.

La acumulada es 1 menos (x_m sobre x) a la α, y la supervivencia es simplemente (x_m sobre x) a la α. Y miren lo útil que es esto en análisis de datos: si sacamos logaritmo natural a ambos lados de la supervivencia, nos queda una ecuación lineal con pendiente menos α. Por eso, en la gráfica de abajo a la derecha, cuando pasamos los ejes a escala log-log, las tres curvas de Pareto se vuelven líneas rectas perfectas. Si uno grafica datos reales en escala log-log y salen en línea recta, es la señal clásica de que siguen una ley de Pareto.

Por último, noten que la función de riesgo h(x) = α / x ya no es constante, sino decreciente. Mientras más alto ha llegado un valor, menos rápido decae su probabilidad relativa."""
    )
    set_notes(s11, SCRIPT[11]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 12 — MOMENTOS Y DIVERGENCIA SEGÚN ALFA
    # -----------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, "Momentos y cuándo dejan de existir", PAR_HI, 12)

    # Top open 3-column formula strip (NO boxes!)
    pm_cols = [
        ("Media · E[X]", "eq_par_mean.png", "Solo es finita si α > 1.\nSi α ≤ 1, diverge a infinito."),
        ("Varianza · Var(X)", "eq_par_var.png", "Solo es finita si α > 2.\nSi α ≤ 2, es infinita."),
        ("Mediana · Me", "eq_par_med.png", "Siempre existe para todo α > 0.\nRobusta ante extremos."),
    ]
    cw3 = 3.96
    for i, (lab, eq, desc) in enumerate(pm_cols):
        cx = 0.72 + i * cw3
        if i > 0:
            add_line(s12, cx, 1.38, 0.012, 1.88, color=HAIRLINE)
        add_text(s12, cx + 0.16, 1.34, cw3 - 0.32, 0.28, text=lab, font_name=FONT_DISPLAY, font_size=12.5, bold=True, color=PAR_HI, align=PP_ALIGN.CENTER)
        add_img(s12, eq, cx + 0.16, 1.68, cw3 - 0.32, 0.78)
        add_text(s12, cx + 0.16, 2.54, cw3 - 0.32, 0.68, text=desc, font_name=FONT_BODY, font_size=12.0, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.22, para_space_after=2)

    add_line(s12, 0.72, 3.44, 11.89, 0.012, color=HAIRLINE)
    add_text(s12, 0.72, 3.60, 11.89, 0.32, text="Tres regímenes de comportamiento según el valor de α",
             font_name=FONT_DISPLAY, font_size=14.0, bold=True, color=TEXT)

    # Bottom 3 flat dark tinted regime panels (zero drop shadows, crisp borders)
    regs = [
        ("0 < α ≤ 1", "Sin media ni varianza", RED_PANEL, RED_BORD, RED_HI, [
            "Tanto E[X] como Var(X) divergen a ∞.",
            "El promedio muestral no se estabiliza aunque agregues más datos.",
            "Un solo caso extremo domina la suma total.",
        ]),
        ("1 < α ≤ 2", "Media finita, varianza infinita", PAR_PANEL, PAR_BORD, PAR_HI, [
            "La media existe, pero la varianza sigue siendo ∞.",
            "Aquí cae la regla 80/20 (α ≈ 1.161) y muchos datos de riqueza.",
            "El teorema central del límite clásico deja de aplicar.",
        ]),
        ("α > 2", "Media y varianza finitas", EXP_PANEL, EXP_BORD, EXP_HI, [
            "Existen media y varianza finitas y bien comportadas.",
            "La asimetría solo existe si α > 3 y la curtosis si α > 4.",
            "Regla general: el momento E[X^{k}] existe solo si α > k.",
        ]),
    ]
    rw = 3.78
    rgap = 0.275
    for i, (rng, sub, fillc, bordc, acc, pts) in enumerate(regs):
        rx = 0.72 + i * (rw + rgap)
        add_rect(s12, rx, 4.04, rw, 2.82, fill_rgb=fillc, border_rgb=bordc, border_pt=0.95, rounded=True, radius=0.04)
        add_text(s12, rx + 0.22, 4.18, rw - 0.44, 0.38, text=rng, font_name=FONT_DISPLAY, font_size=19, bold=True, color=acc)
        add_text(s12, rx + 0.22, 4.58, rw - 0.44, 0.28, text=sub, font_name=FONT_BODY, font_size=12.2, bold=True, color=TEXT)
        add_lead_bullets(s12, rx + 0.20, 4.96, rw - 0.40, 1.80, pts, font_size=12.0, dot_color=acc, text_color=TEXT_SEC, space_after=6, line_spacing=1.18)

    register_script(
        12,
        "Fórmulas de media, varianza y mediana de Pareto arriba, y abajo los tres regímenes de α (0 < α ≤ 1, 1 < α ≤ 2, α > 2).",
        "Felipe",
        """Esta diapositiva muestra algo que sorprende mucho cuando uno viene de estudiar la Normal o la Exponencial: en Pareto los momentos no siempre existen.

En general, el momento de orden k solo es finito si α es mayor que k. Eso divide el comportamiento en tres zonas clarísimas:

Primera zona, cuando α está entre 0 y 1: ni siquiera existe la media. Si ustedes sacan promedios de una muestra cada vez más grande, el promedio sigue saltando hacia arriba cada vez que aparece un dato extremo y nunca converge.

Segunda zona, entre 1 y 2: aquí ya existe la media, pero la varianza es infinita. Ojo que justo en este rango cae el principio 80/20 con α = 1.161. Eso implica que calcular desviaciones estándar clásicas sobre esos datos es engañoso.

Y tercera zona, cuando α es mayor que 2: ahí ya tenemos media y varianza finitas. Por eso en la práctica, cuando trabajamos con datos de cola pesada, la mediana, que siempre existe para cualquier α positivo, suele ser mucho más confiable que el promedio."""
    )
    set_notes(s12, SCRIPT[12]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 13 — EJERCICIO PARETO PASO A PASO (PARTE 1)
    # -----------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    add_chrome(s13, "Ejercicio resuelto · Distribución de Pareto (1/2)", PAR_HI, 13)

    add_rect(s13, 0.72, 1.28, 11.89, 0.88, fill_rgb=SURFACE, border_rgb=BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(
        s13, 0.96, 1.36, 11.42, 0.72,
        text="Problema (Seguros):  Los siniestros graves que superan un deducible de x_{m} = 10 millones siguen Pareto(x_{m} = 10, α = 2.5).\nCalcule:  (a) Severidad esperada y desviación estándar    (b) P(X > 20 millones)    (c) Percentil 95 (x_{0.95}).",
        font_name=FONT_BODY, font_size=13.5, color=TEXT, line_spacing=1.28, valign=MSO_ANCHOR.MIDDLE, para_space_after=2
    )

    ex2_steps = [
        ("PASO 1", EXP_HI, "Verificar existencia y calcular la media E[X]", "eq_ex2_p1.png",
         "Como α = 2.5 > 2, existen tanto la media como la varianza. El siniestro promedio cuesta 16.67 M."),
        ("PASO 2", TEXT, "Calcular la desviación estándar σ", "eq_ex2_p2.png",
         "La dispersión es muy alta (14.91 M), casi del mismo orden que la propia media."),
        ("PASO 3", PAR_HI, "Probabilidad de superar 20 millones", "eq_ex2_p3.png",
         "Aplicando S(x) = (x_{m}/x)^{α}: el 17.68% de los siniestros graves duplican el deducible."),
    ]
    sy = 2.40
    for tag, col, title, eq, note in ex2_steps:
        if sy > 2.5:
            add_line(s13, 0.72, sy - 0.12, 6.00, 0.012, color=HAIRLINE)
        add_text(s13, 0.72, sy, 1.15, 0.28, text=tag, font_name=FONT_DISPLAY, font_size=10.5, bold=True, color=col)
        add_text(s13, 1.88, sy - 0.02, 4.85, 0.30, text=title, font_name=FONT_DISPLAY, font_size=13.0, bold=True, color=TEXT)
        add_img(s13, eq, 0.72, sy + 0.32, 5.95, 0.50, align_x="left")
        add_text(s13, 0.72, sy + 0.88, 5.95, 0.40, text=note, font_name=FONT_BODY, font_size=12.0, color=MUTED, line_spacing=1.18)
        sy += 1.50

    add_img(s13, "pareto_ex1.png", 6.90, 2.34, 5.72, 4.54)

    register_script(
        13,
        "Ejercicio práctico de seguros (x_m = 10 millones, α = 2.5): pasos 1, 2 y 3 con densidad sombreada a la derecha.",
        "Felipe",
        """Ahora resolvamos un ejercicio de Pareto paso a paso, tomado de un caso real de seguros. Imaginemos que una aseguradora solo cubre siniestros graves por encima de un deducible de 10 millones, y el monto de esos reclamos sigue una Pareto con x_m = 10 y α = 2.5.

Paso 1: antes de sacar fórmulas a ciegas, verificamos el valor de α. Como 2.5 es mayor que 2, sí existen la media y la varianza. Reemplazamos en la fórmula de la media: 2.5 por 10 dividido 2.5 menos 1, es decir 25 sobre 1.5, que nos da 16.67 millones en promedio.

Paso 2: sacamos la desviación estándar reemplazando en la varianza. Nos da raíz de 222.22, aproximadamente 14.91 millones. Miren que la variabilidad es casi tan grande como la media.

Paso 3: queremos saber qué probabilidad hay de que un siniestro supere los 20 millones. Usamos la función de supervivencia: (10 sobre 20) elevado a 2.5, o sea 0.5 a la 2.5, que nos da 0.1768. Es decir, el 17.68% de los reclamos graves superan los 20 millones, que es toda el área naranja de la gráfica."""
    )
    set_notes(s13, SCRIPT[13]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 14 — EJERCICIO PARETO PASO A PASO (PARTE 2)
    # -----------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    add_chrome(s14, "Ejercicio resuelto · Distribución de Pareto (2/2)", PAR_HI, 14,
               subtitle="Continuación: cálculo de cuantiles extremos (percentil 95) y deducción del 80/20")

    # Left Paso 4: Step-by-step quantile inversion
    add_text(s14, 0.72, 1.58, 1.15, 0.28, text="PASO 4", font_name=FONT_DISPLAY, font_size=10.5, bold=True, color=EXP_HI)
    add_text(s14, 1.88, 1.56, 4.95, 0.32, text="Hallar el percentil 95 (top 5% más grave)",
             font_name=FONT_DISPLAY, font_size=13.2, bold=True, color=TEXT)

    add_text(s14, 0.72, 1.98, 5.95, 0.26, text="Igualamos la acumulada F(x_{0.95}) = 0.95 y despejamos x_{0.95}:",
             font_name=FONT_BODY, font_size=12.4, color=MUTED)
    add_img(s14, "eq_ex2_p4a.png", 0.72, 2.30, 5.95, 0.52, align_x="left")
    add_img(s14, "eq_ex2_p4b.png", 0.72, 2.94, 5.85, 0.48, align_x="left")
    add_text(s14, 0.72, 3.52, 5.95, 0.62,
             text="Conclusión: el 95% de los siniestros son menores a 33.14 M, pero la aseguradora debe reservar capital para el 5% que supera ese monto.",
             font_name=FONT_BODY, font_size=12.6, color=TEXT_SEC, line_spacing=1.24)

    add_line(s14, 0.72, 4.30, 5.95, 0.012, color=HAIRLINE)

    # Left Paso 5: Exact 80/20 rule derivation
    add_text(s14, 0.72, 4.50, 1.15, 0.28, text="PASO 5", font_name=FONT_DISPLAY, font_size=10.5, bold=True, color=PAR_HI)
    add_text(s14, 1.88, 4.48, 4.90, 0.32, text="¿De dónde sale exactamente la regla 80/20?",
             font_name=FONT_DISPLAY, font_size=13.2, bold=True, color=TEXT)
    add_rect(s14, 0.72, 4.92, 5.95, 0.78, fill_rgb=PAR_PANEL, border_rgb=PAR_BORD, border_pt=0.85, rounded=True, radius=0.06)
    add_img(s14, "eq_ex2_8020.png", 0.84, 5.02, 5.72, 0.58, align_x="left")
    add_text(s14, 0.72, 5.82, 5.95, 0.88,
             text="La fracción superior p concentra W(p) = p^{1 − 1/α} del total. El famoso 80/20 no ocurre para cualquier Pareto, sino específicamente cuando α ≈ 1.161.",
             font_name=FONT_BODY, font_size=12.5, color=TEXT_SEC, line_spacing=1.24)

    # Right: CDF + Quantile chart
    add_img(s14, "pareto_ex2.png", 6.90, 1.62, 5.72, 5.10)

    register_script(
        14,
        "Pasos 4 y 5 del ejercicio de Pareto: despeje completo del percentil 95 (33.14 M), deducción exacta de la regla 80/20 (α ≈ 1.161) y gráfica de la función acumulada a la derecha.",
        "Felipe",
        """Terminamos el ejercicio con el paso 4: ¿cuál es el percentil 95? En seguros esto se conoce como el Valor en Riesgo, porque te dice qué monto cubre el 95% de los reclamos y deja solo el 5% más extremo por fuera.

Para hallarlo, igualamos la acumulada a 0.95. Eso equivale a decir que (10 sobre x) elevado a 2.5 es igual a 0.05. Despejando x, nos queda 10 por 0.05 elevado a menos 1 sobre 2.5, es decir 10 por 20 a la 0.4, que da 33.14 millones. En la gráfica acumulada de la derecha ven los dos puntos clave: la mediana está en apenas 13.2 millones, pero el percentil 95 ya salta hasta 33.14 millones.

Y como cierre en el paso 5 les dejamos la demostración rápida de la regla 80/20: en una Pareto con α > 1, el top p de la población concentra p elevado a 1 menos 1/α del total. Si reemplazamos p = 0.20 y queremos que eso dé 0.80, al despejar con logaritmos sale exactamente α = ln(5)/ln(4) ≈ 1.161. Así que el 80/20 no es un número mágico, es un caso particular de la fórmula."""
    )
    set_notes(s14, SCRIPT[14]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 15 — PUENTE MATEMÁTICO EXACTO
    # -----------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    add_chrome(s15, "Puente matemático exacto: de Exponencial a Pareto", EXP_HI, 15)

    # Full-width glowing theorem showcase (no ugly shadows)
    add_rect(s15, 0.72, 1.28, 11.89, 1.02, fill_rgb=SURFACE_2, border_rgb=BORDER, border_pt=0.95, rounded=True, radius=0.05)
    add_img(s15, "eq_trans_hero.png", 1.10, 1.42, 11.10, 0.74)

    # Left: Proof + MLE consequence (clean hairline separation)
    add_text(s15, 0.72, 2.56, 5.65, 0.30, text="Demostración en una línea (vía CDF)",
             font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=TEXT)
    add_img(s15, "eq_trans_proof.png", 0.72, 2.94, 5.65, 0.62, align_x="left")
    add_text(s15, 0.72, 3.66, 5.65, 0.72,
             text="Si Y ~ Pareto(x_{m}, α), entonces tomar logaritmo natural devuelve una Exponencial exacta: X = ln(Y / x_{m}) ~ Exp(α).",
             font_name=FONT_BODY, font_size=13.0, color=TEXT_SEC, line_spacing=1.26)

    add_line(s15, 0.72, 4.54, 5.65, 0.012, color=HAIRLINE)

    add_text(s15, 0.72, 4.72, 5.65, 0.30, text="Aplicación directa: estimador de máxima verosimilitud",
             font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=EXP_HI)
    add_img(s15, "eq_trans_mle.png", 0.72, 5.10, 5.55, 0.70, align_x="left")
    add_text(s15, 0.72, 5.92, 5.65, 0.85,
             text="Estimar α en datos de Pareto equivale a estimar λ en una Exponencial sobre ln(y_{i} / x_{m}). También permite simular Pareto fácilmente.",
             font_name=FONT_BODY, font_size=12.8, color=MUTED, line_spacing=1.24)

    # Right: Side-by-side stretching plot
    add_text(s15, 6.65, 2.56, 5.95, 0.30, text="Efecto visual: exponenciar estira la cola ligera en cola pesada",
             font_name=FONT_DISPLAY, font_size=12.5, bold=True, color=MUTED)
    add_img(s15, "exp_to_pareto.png", 6.55, 2.96, 6.08, 3.82)

    register_script(
        15,
        "Teorema de equivalencia X ~ Exp(α) ⇔ Y = x_m·e^X ~ Pareto(x_m, α), demostración por CDF, estimador MLE y gráficas lado a lado.",
        "Mariano",
        """Aquí viene probablemente la conexión más elegante de todo el tema, y es por qué estas dos distribuciones se suelen estudiar juntas: matemáticamente son transformaciones exactas la una de la otra.

Si tomamos una variable X con distribución Exponencial de parámetro α, y la metemos dentro de una exponencial real multiplicada por x_m, es decir Y = x_m por e elevado a X, el resultado Y sigue exactamente una distribución de Pareto. Y al revés: si tienes datos de Pareto y les sacas logaritmo natural, los vuelves una Exponencial.

La demostración sale en una sola línea despejando la acumulada, como ven a la izquierda. Y lo mejor es su uso práctico: por ejemplo, para estimar α a partir de datos reales por máxima verosimilitud, no hace falta complicarse; simplemente sacamos los logaritmos de los datos y calculamos el inverso del promedio, igual que en la Exponencial.

En las gráficas de la derecha ven qué pasa geométricamente: la misma probabilidad del 13.53% que en la Exponencial está desde 1 en adelante, al aplicar e^X se estira desde e ≈ 2.72 hacia una cola muchísimo más larga."""
    )
    set_notes(s15, SCRIPT[15]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 16 — COLAS LIGERAS VS. COLAS PESADAS (MISMA MEDIA μ = 2)
    # -----------------------------------------------------------------------
    s16 = prs.slides.add_slide(blank)
    add_chrome(s16, "Colas ligeras frente a colas pesadas", PAR_HI, 16,
               subtitle="Comparación cuantitativa de Exp(λ = 0.5) y Pareto(x_{m} = 1, α = 2), ambas con la misma media μ = 2")

    # Left: Seamless 2-panel dark survival comparison
    add_img(s16, "tail_comparison.png", 0.65, 1.52, 6.55, 5.38)

    # Right top: Clean dark comparison table
    add_text(s16, 7.42, 1.56, 5.20, 0.32, text="Probabilidad de superar el umbral x",
             font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=TEXT)

    t_sh = s16.shapes.add_table(5, 4, Inches(7.42), Inches(1.98), Inches(5.20), Inches(2.60))
    tbl = t_sh.table
    tbl.columns[0].width = Inches(0.92)
    tbl.columns[1].width = Inches(1.40)
    tbl.columns[2].width = Inches(1.36)
    tbl.columns[3].width = Inches(1.52)

    for c, h in enumerate(["Umbral", "Exponencial", "Pareto", "Razón Par/Exp"]):
        style_cell(tbl.cell(0, c), h, font_size=11.0, bold=True, color=TEXT,
                   fill_rgb=SURFACE_2, align=PP_ALIGN.CENTER, border_bottom="334155")

    t_rows = [
        ("x = 5",  "8.21%",          "4.00%",   "0.49×"),
        ("x = 10", "0.67%",          "1.00%",   "1.48×"),
        ("x = 20", "0.0045%",        "0.25%",   "55× mayor"),
        ("x = 40", "2.1 × 10^{−7}%", "0.0625%", "303 000×"),
    ]
    for r_i, row in enumerate(t_rows, start=1):
        bg_r = BG if r_i % 2 == 1 else SURFACE
        for c_i, val in enumerate(row):
            hi = (r_i >= 3 and c_i == 3)
            col = PAR_HI if hi else (EXP_HI if c_i == 1 else (PAR_SOFT if c_i == 2 else TEXT))
            style_cell(tbl.cell(r_i, c_i), val, font_size=11.5, bold=(c_i == 0 or hi),
                       color=col, fill_rgb=PAR_PANEL if hi else bg_r, align=PP_ALIGN.CENTER)

    # Right bottom: Big visual takeaway callout (no side stripe, clean flat dark terracotta)
    add_rect(s16, 7.42, 4.82, 5.20, 2.02, fill_rgb=PAR_PANEL, border_rgb=PAR_BORD, border_pt=0.95, rounded=True, radius=0.05)
    add_text(s16, 7.68, 4.98, 4.70, 0.32, text="Misma media no significa mismo riesgo",
             font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=PAR_HI)
    add_text(
        s16, 7.68, 5.38, 4.70, 1.32,
        text="Si modelas un fenómeno de cola pesada usando una Exponencial solo porque coincide en el promedio, subestimas los eventos críticos por decenas o cientos de miles de veces.",
        font_name=FONT_BODY, font_size=13.2, color=TEXT, line_spacing=1.30
    )

    register_script(
        16,
        "Gráficas semi-log y log-log comparando Exp(0.5) y Pareto(1, 2) con igual media μ = 2, y tabla derecha con multiplicadores 55× y 303 000×.",
        "Felipe",
        """Para que se vea el impacto real de confundir un modelo con otro, pusimos a competir una Exponencial y una Pareto ajustadas para tener exactamente la misma media: μ = 2.

Si miran la tabla de la derecha, en valores pequeños como x = 5 incluso la Exponencial tiene un poquito más de probabilidad por encima. Pero a partir del cruce en x ≈ 8.6 la historia cambia por completo.

En x = 20, un evento extremo bajo Pareto es 55 veces más probable que bajo Exponencial. Y si nos vamos a x = 40, en la Exponencial es prácticamente imposible (2 por 10 a la menos 7 por ciento), mientras que en Pareto sigue siendo más de 300 mil veces más probable.

En las gráficas de la izquierda se entiende de golpe el porqué: en escala semi-log la Exponencial baja en línea recta hacia abajo, mientras que en escala log-log la que baja en línea recta es Pareto y la Exponencial se desploma. El mensaje práctico es claro: que dos distribuciones tengan el mismo promedio no quiere decir que tengan el mismo riesgo en los extremos."""
    )
    set_notes(s16, SCRIPT[16]["text"])

    # -----------------------------------------------------------------------
    # SLIDE 17 — SÍNTESIS COMPARATIVA, APLICACIONES Y CIERRE
    # -----------------------------------------------------------------------
    s17 = prs.slides.add_slide(blank)
    add_chrome(s17, "Cuadro comparativo y aplicaciones reales", TEXT, 17)

    # Top sleek flat dark comparison table
    t2_sh = s17.shapes.add_table(6, 3, Inches(0.72), Inches(1.26), Inches(11.89), Inches(2.96))
    t2 = t2_sh.table
    t2.columns[0].width = Inches(2.45)
    t2.columns[1].width = Inches(4.72)
    t2.columns[2].width = Inches(4.72)

    style_cell(t2.cell(0, 0), "Criterio", font_size=11.5, bold=True, color=TEXT, fill_rgb=SURFACE_2, border_bottom="334155")
    style_cell(t2.cell(0, 1), "Exponencial · Exp(λ)", font_size=11.5, bold=True, color=EXP_HI, fill_rgb=EXP_PANEL, border_bottom="14425E")
    style_cell(t2.cell(0, 2), "Pareto · Pareto(x_{m}, α)", font_size=11.5, bold=True, color=PAR_HI, fill_rgb=PAR_PANEL, border_bottom="5A2B16")

    c_rows = [
        ("Soporte y parámetros", "x ≥ 0 · tasa λ > 0", "x ≥ x_{m} · umbral x_{m} > 0 y forma α > 0"),
        ("Caída de la cola", "e^{−λx} (cola ligera, cae rápido)", "(x_{m} / x)^{α} (cola pesada, ley de potencia)"),
        ("Riesgo h(x) y memoria", "h(x) = λ constante · sin memoria", "h(x) = α / x decreciente · invarianza de escala"),
        ("Momentos finitos", "Existen todos para cualquier λ > 0", "E[X^{k}] existe únicamente si α > k"),
        ("Prueba gráfica", "Recta en gráfico semi-log de ln S(x) vs. x", "Recta en gráfico log-log de ln S(x) vs. ln x"),
    ]
    for r_i, (crit, ve, vp) in enumerate(c_rows, start=1):
        bg_r = BG if r_i % 2 == 1 else SURFACE
        style_cell(t2.cell(r_i, 0), crit, font_size=11.2, bold=True, color=TEXT, fill_rgb=bg_r)
        style_cell(t2.cell(r_i, 1), ve, font_size=11.2, color=TEXT_SEC, fill_rgb=bg_r)
        style_cell(t2.cell(r_i, 2), vp, font_size=11.2, color=TEXT_SEC, fill_rgb=bg_r)

    # Middle dual open application columns (no heavy boxes!)
    add_text(s17, 0.72, 4.42, 5.75, 0.30, text="Dónde se aplica la Exponencial", font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=EXP_HI)
    add_lead_bullets(s17, 0.72, 4.78, 5.75, 1.45, [
        ("Teoría de colas:", "tiempos entre llamadas, clientes o paquetes de red."),
        ("Confiabilidad:", "vida útil de componentes electrónicos sin desgaste."),
        ("Física:", "tiempo entre desintegraciones radiactivas."),
    ], font_size=12.0, dot_color=EXP_HI, space_after=5)

    add_line(s17, 6.66, 4.44, 0.012, 1.72, color=HAIRLINE)

    add_text(s17, 6.90, 4.42, 5.72, 0.30, text="Dónde se aplica Pareto", font_name=FONT_DISPLAY, font_size=13.5, bold=True, color=PAR_HI)
    add_lead_bullets(s17, 6.90, 4.78, 5.72, 1.45, [
        ("Economía y finanzas:", "distribución de ingresos, riqueza y pérdidas extremas."),
        ("Seguros y riesgos:", "siniestros catastróficos, incendios y reaseguros."),
        ("Sistemas y datos:", "tráfico web, tamaño de archivos y tamaño de ciudades."),
    ], font_size=12.0, dot_color=PAR_HI, space_after=5)

    # Compact footer bibliography & credits line
    add_line(s17, 0.72, 6.32, 11.89, 0.012, color=HAIRLINE)
    add_text(
        s17, 0.72, 6.40, 8.20, 0.56,
        text="Referencias: Devore (2016), Probabilidad y estadística para ingeniería y ciencias · Walpole et al. (2012) · Ross (2014), Introduction to Probability Models · Arnold (2015), Pareto Distributions.",
        font_name=FONT_BODY, font_size=9.5, color=DIM, line_spacing=1.22
    )
    add_text(
        s17, 9.10, 6.44, 3.51, 0.45,
        text="Mariano Alejandro Orrego Zapata\nFelipe Ladino",
        font_name=FONT_DISPLAY, font_size=10.0, bold=True, color=TEXT_SEC, align=PP_ALIGN.RIGHT, line_spacing=1.22, para_space_after=1
    )

    register_script(
        17,
        "Tabla comparativa final (5 criterios), aplicaciones reales de ambas distribuciones, referencias bibliográficas y cierre.",
        "Mariano / Felipe",
        """Para cerrar, aquí dejamos el resumen cara a cara de las dos distribuciones.

Si lo resumimos en una regla práctica para cualquier problema de ingeniería o estadística: usen la Exponencial cuando estén midiendo tiempos entre eventos independientes a tasa constante, sin memoria y sin extremos desproporcionados, como en teoría de colas, atención al cliente o fallas aleatorias de electrónica. Y usen Pareto cuando el fenómeno esté dominado por desigualdad o valores extremos que siguen una ley de potencia, como en seguros, finanzas, tráfico de internet o distribución de ingresos.

Y si tienen un conjunto de datos reales y dudan entre las dos, recuerden la prueba rápida de la última fila: grafiquen la supervivencia en escala semi-log y en escala log-log; la que se alinee en una recta les dice de inmediato qué modelo corresponde.

Ahí abajo quedan las referencias bibliográficas que usamos. Muchas gracias a todos por la atención, y si tienen alguna pregunta o duda con los ejercicios, con mucho gusto la resolvemos."""
    )
    set_notes(s17, SCRIPT[17]["text"])

    prs.save(OUT_PPTX)
    print(f"Saved redesigned dark-keynote presentation: {OUT_PPTX} ({len(prs.slides)} slides)")

    # Export complete human reading script (.md + printable .pdf via pymupdf)
    export_reading_script()


def export_reading_script():
    md_path = os.path.join(BASE_DIR, "Guion_Lectura_Exposicion.md")
    lines = [
        "# Guion de lectura · Exposición Distribución Exponencial y de Pareto",
        "",
        "**Materia:** Estadística · UTP 2026  ",
        "**Expositores:** Mariano Alejandro Orrego Zapata y Felipe Ladino  ",
        "**Reparto sugerido:** Diapositivas 1 a 8 (Mariano) · Diapositivas 9 a 17 (Felipe) *(pueden ajustarlo como prefieran; todas las diapositivas están listas para leerse en voz alta de corrido).* ",
        "",
        "---",
        "",
    ]
    for i in range(1, TOTAL_SLIDES + 1):
        sc = SCRIPT[i]
        lines.append(f"## Diapositiva {i:02d} ({sc['speaker']})")
        lines.append(f"**Qué se ve en pantalla:** {sc['cue']}")
        lines.append("")
        lines.append("**Lo que dices:**")
        lines.append("")
        lines.append(sc["text"])
        lines.append("")
        lines.append("---")
        lines.append("")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved reading script: {md_path}")

    # Also build a clean, easy-to-read PDF version for phone/laptop while presenting
    import html
    import pymupdf
    pdf_path = os.path.join(BASE_DIR, "Guion_Lectura_Exposicion.pdf")
    blocks = []
    for i in range(1, TOTAL_SLIDES + 1):
        sc = SCRIPT[i]
        paras = "".join(f"<p>{html.escape(p.strip())}</p>" for p in sc["text"].split("\n\n") if p.strip())
        accent = "#0284C7" if i <= 8 else ("#C2410C" if i <= 14 else "#0F172A")
        blocks.append(f"""
        <div class="card">
          <div class="hdr" style="border-left: 4px solid {accent};">
            <span class="num" style="color:{accent};">Diapositiva {i:02d}</span>
            <span class="spk">· {html.escape(sc['speaker'])}</span>
          </div>
          <div class="cue"><b>En pantalla:</b> {html.escape(sc['cue'])}</div>
          <div class="body">{paras}</div>
        </div>
        """)
    full_html = f"""<!DOCTYPE html>
    <html><head><meta charset="utf-8"><style>
      body {{ font-family: sans-serif; color: #1E293B; font-size: 9.8pt; line-height: 1.44; }}
      h1 {{ font-size: 16pt; color: #0F172A; margin: 0 0 3pt 0; }}
      .meta {{ font-size: 9.0pt; color: #475569; margin-bottom: 11pt; padding-bottom: 6pt; border-bottom: 1px solid #CBD5E1; }}
      .card {{ margin-bottom: 9pt; padding-bottom: 6pt; border-bottom: 0.6pt solid #E2E8F0; }}
      .hdr {{ padding-left: 8pt; margin-bottom: 3pt; break-after: avoid; page-break-after: avoid; }}
      .num {{ font-weight: bold; font-size: 11pt; }}
      .spk {{ color: #64748B; font-size: 9.5pt; }}
      .cue {{ font-size: 8.8pt; color: #475569; background: #F8FAFC; padding: 3.5pt 6pt; margin: 3pt 0 5pt 0; break-after: avoid; }}
      .body p {{ margin: 0 0 4.8pt 0; text-align: left; }}
    </style></head><body>
      <h1>Guion de lectura · Distribución Exponencial y de Pareto</h1>
      <div class="meta"><b>Estadística · UTP 2026</b> · Mariano Alejandro Orrego Zapata y Felipe Ladino · Reparto sugerido: Diapositivas 1–8 (Mariano), 9–17 (Felipe).</div>
      {''.join(blocks)}
    </body></html>"""

    story = pymupdf.Story(html=full_html)
    writer = pymupdf.DocumentWriter(pdf_path)
    mediabox = pymupdf.paper_rect("letter")
    where = mediabox + (38, 36, -38, -36)
    more = 1
    while more:
        dev = writer.begin_page(mediabox)
        more, _ = story.place(where)
        story.draw(dev)
        writer.end_page()
    writer.close()
    print(f"Saved PDF reading script: {pdf_path}")


if __name__ == "__main__":
    build()
