"""
Genera la identidad tipográfica del SAT (Sistema de Alertas Tempranas de GeoSevilla):

- public/brand/sat-wordmark-{light,dark}.svg   solo "SAT."
- public/brand/sat-logo-{light,dark}.svg       "SAT." + divisor + "SISTEMA DE ALERTAS TEMPRANAS" + "geosevilla" en dos tonos
- public/icon.svg, public/icon-32x32.png, public/apple-icon.png, public/icons/*.png
- lib/brand/sat-logo-paths.ts                  los mismos trazados, para el componente <SatLogo />

Las letras se convierten a trazados (no dependen de ninguna fuente instalada). "SAT" va en
Bricolage Grotesque ExtraBold, la tipografía de marca de GeoSevilla; la descripción, en IBM Plex
Sans SemiBold; el punto final, en el dorado de GeoSevilla, es la firma de la marca.

Uso (desde la raíz del proyecto):
  pip install fonttools brotli uharfbuzz resvg_py
  python scripts/brand/build-sat-logo.py /ruta/BricolageGrotesque[opsz,wdth,wght].ttf /ruta/IBMPlexSans[wdth,wght].ttf
"""

import io
import sys
from pathlib import Path

import resvg_py
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parents[2]

# Colores de GeoSevilla (www.geosevilla.org): tinta, papel, verde y dorado.
INK = {"light": "#16231a", "dark": "#d5dfd2"}
MUTED = {"light": "#526055", "dark": "#98a99b"}
RULE = {"light": "#cfd8c6", "dark": "#29392e"}
GOLD = "#d9a21b"
GREEN = "#2e6b3f"
LEAF = {"light": "#2e6b3f", "dark": "#8cc59b"}  # "sevilla" en verde hoja, como en geosevilla.org
PAPER = "#f4f6f0"

WORDMARK_TRACKING = -0.02  # em
LABEL_TRACKING = 0.14  # em
GEO_TRACKING = -0.01  # em
CAP_HEIGHT = 28.0  # altura de las mayúsculas de "SAT." en unidades del logotipo
LABEL_SIZE = 10.0
GEO_GAP = 8.0  # espacio entre el descriptor y la parte alta de "geosevilla"


def load(path, location):
    font = TTFont(path)
    font = instancer.instantiateVariableFont(font, location)
    buffer = io.BytesIO()
    font.save(buffer)
    return font, buffer.getvalue()


def shape(font, data, text, tracking_em):
    """Devuelve [(nombre de glifo, x en unidades de fuente)] con kerning y tracking, y el ancho total."""
    face = hb.Face(data)
    hb_font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf, {"kern": True, "liga": False})
    order = font.getGlyphOrder()
    upm = font["head"].unitsPerEm
    x = 0.0
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((order[info.codepoint], x + pos.x_offset))
        x += pos.x_advance + tracking_em * upm
    return out, x - tracking_em * upm


def outline(font, placements, scale, origin_x, baseline_y):
    """Trazado SVG (cadena `d`) de los glifos, en coordenadas del logotipo (y hacia abajo)."""
    glyph_set = font.getGlyphSet()
    parts = []
    for name, x in placements:
        pen = SVGPathPen(glyph_set, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        transform = (scale, 0, 0, -scale, origin_x + x * scale, baseline_y)
        glyph_set[name].draw(TransformPen(pen, transform))
        parts.append(pen.getCommands())
    return "".join(parts)


def glyph_bounds(font, name):
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set[name].draw(pen)
    return pen.bounds


def build(bricolage_path, plex_path):
    brico, brico_data = load(bricolage_path, {"wght": 800, "opsz": 96, "wdth": 100})
    plex, plex_data = load(plex_path, {"wght": 600, "wdth": 100})
    # "geosevilla" va en semibold y con óptica de texto pequeño, como en el encabezado de geosevilla.org.
    geo_font, geo_data = load(bricolage_path, {"wght": 700, "opsz": 18, "wdth": 100})

    upm = brico["head"].unitsPerEm
    cap = brico["OS/2"].sCapHeight
    scale = CAP_HEIGHT / cap

    height = 40.0
    baseline = (height + CAP_HEIGHT) / 2

    # "SAT" y el punto final por separado, para colorear el punto.
    letters, letters_width = shape(brico, brico_data, "SAT", WORDMARK_TRACKING)
    dot_glyph, _ = shape(brico, brico_data, ".", 0)
    last_name, last_x = letters[-1]
    last_advance = brico["hmtx"][last_name][0]
    dot_x = last_x + last_advance + WORDMARK_TRACKING * upm
    dot = [(dot_glyph[0][0], dot_x)]
    dot_bounds = glyph_bounds(brico, dot_glyph[0][0])
    dot_right = dot_x + dot_bounds[2]

    # El primer glifo empieza en su margen izquierdo: se compensa para que el logotipo arranque en x=0.
    left_bearing = glyph_bounds(brico, letters[0][0])[0]
    origin = -left_bearing * scale

    letters_d = outline(brico, letters, scale, origin, baseline)
    dot_d = outline(brico, dot, scale, origin, baseline)
    wordmark_width = round(origin + dot_right * scale, 2)

    # Línea 1: descriptor en IBM Plex Sans, con su parte alta alineada a la de las mayúsculas de "SAT.".
    plex_upm = plex["head"].unitsPerEm
    plex_cap = plex["OS/2"].sCapHeight
    label_scale = LABEL_SIZE / plex_upm
    label_cap = plex_cap * label_scale
    line1_base = (baseline - CAP_HEIGHT) + label_cap

    divider_x = round(wordmark_width + 13, 2)
    label_x = divider_x + 13
    l1, w1 = shape(plex, plex_data, "SISTEMA DE ALERTAS TEMPRANAS", LABEL_TRACKING)
    label_d = outline(plex, l1, label_scale, label_x, line1_base)

    # Línea 2: "geosevilla" en dos tonos (como la marca de GeoSevilla), con la base sobre la de "SAT.".
    cmap = geo_font.getBestCmap()
    ascender = glyph_bounds(geo_font, cmap[ord("l")])[3]
    geo_scale = (baseline - line1_base - GEO_GAP) / ascender
    placements, _ = shape(geo_font, geo_data, "geosevilla", GEO_TRACKING)
    geo_origin = label_x - glyph_bounds(geo_font, placements[0][0])[0] * geo_scale
    geo_d = outline(geo_font, placements[:3], geo_scale, geo_origin, baseline)
    sevilla_d = outline(geo_font, placements[3:], geo_scale, geo_origin, baseline)
    last_name, last_x = placements[-1]
    geo_right = geo_origin + (last_x + glyph_bounds(geo_font, last_name)[2]) * geo_scale

    lockup_width = round(max(label_x + w1 * label_scale, geo_right), 2)

    # Zona clicable de "geosevilla" (con un margen para que sea fácil de tocar), sin pisar el descriptor.
    box_top = round(line1_base + GEO_GAP - 4, 2)
    geo_box = {
        "x": round(label_x - 3, 2),
        "y": box_top,
        "width": round(geo_right - label_x + 6, 2),
        "height": round(height - box_top, 2),
    }

    return {
        "height": height,
        "wordmark_width": wordmark_width,
        "lockup_width": lockup_width,
        "divider_x": divider_x,
        "letters": letters_d,
        "dot": dot_d,
        "label": label_d,
        "geo": geo_d,
        "sevilla": sevilla_d,
        "geo_box": geo_box,
        "baseline": baseline,
    }


def wordmark_svg(m, mode):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {m["wordmark_width"]} {m["height"]}" '
        f'width="{m["wordmark_width"]}" height="{m["height"]}" role="img" aria-label="SAT, Sistema de Alertas Tempranas de GeoSevilla">'
        f'<path fill="{INK[mode]}" d="{m["letters"]}"/><path fill="{GOLD}" d="{m["dot"]}"/></svg>\n'
    )


def lockup_svg(m, mode):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {m["lockup_width"]} {m["height"]}" '
        f'width="{m["lockup_width"]}" height="{m["height"]}" role="img" aria-label="SAT, Sistema de Alertas Tempranas de GeoSevilla">'
        f'<path fill="{INK[mode]}" d="{m["letters"]}"/><path fill="{GOLD}" d="{m["dot"]}"/>'
        f'<rect x="{m["divider_x"]}" y="4" width="1" height="32" fill="{RULE[mode]}"/>'
        f'<path fill="{MUTED[mode]}" d="{m["label"]}"/>'
        f'<path fill="{INK[mode]}" d="{m["geo"]}"/><path fill="{LEAF[mode]}" d="{m["sevilla"]}"/></svg>\n'
    )


def icon_svg(m, size=512, maskable=False, rounded=True):
    """Cuadrado verde con "SAT." en papel y punto dorado. En la versión maskable el contenido queda en la zona segura."""
    fill_ratio = 0.52 if maskable else 0.72
    scale = size * fill_ratio / m["wordmark_width"]
    width = m["wordmark_width"] * scale
    x = (size - width) / 2
    y = (size - m["height"] * scale) / 2
    radius = round(size * 0.22) if rounded and not maskable else 0
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
        f'<rect width="{size}" height="{size}" rx="{radius}" fill="{GREEN}"/>'
        f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.4f})">'
        f'<path fill="{PAPER}" d="{m["letters"]}"/><path fill="{GOLD}" d="{m["dot"]}"/></g></svg>\n'
    )


def png(svg, size):
    return bytes(resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size))


def write(path, data):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode, **({} if isinstance(data, bytes) else {"encoding": "utf-8"})) as f:
        f.write(data)
    print("escrito", path.relative_to(ROOT))


def main(bricolage_path, plex_path):
    m = build(bricolage_path, plex_path)
    for mode in ("light", "dark"):
        write(f"public/brand/sat-wordmark-{mode}.svg", wordmark_svg(m, mode))
        write(f"public/brand/sat-logo-{mode}.svg", lockup_svg(m, mode))

    rounded = icon_svg(m, 512)
    maskable = icon_svg(m, 512, maskable=True)
    write("public/icon.svg", rounded)
    write("public/icon-32x32.png", png(rounded, 32))
    write("public/apple-icon.png", png(icon_svg(m, 512, rounded=False), 180))
    write("public/icons/icon-192.png", png(rounded, 192))
    write("public/icons/icon-512.png", png(rounded, 512))
    write("public/icons/icon-maskable-192.png", png(maskable, 192))
    write("public/icons/icon-maskable-512.png", png(maskable, 512))

    ts = (
        "/** Generado por scripts/brand/build-sat-logo.py. No editar a mano. */\n\n"
        "export const SAT_LOGO = {\n"
        f"  height: {m['height']},\n"
        f"  wordmarkWidth: {m['wordmark_width']},\n"
        f"  lockupWidth: {m['lockup_width']},\n"
        f"  dividerX: {m['divider_x']},\n"
        f'  letters: "{m["letters"]}",\n'
        f'  dot: "{m["dot"]}",\n'
        f'  label: "{m["label"]}",\n'
        f'  geo: "{m["geo"]}",\n'
        f'  sevilla: "{m["sevilla"]}",\n'
        f'  geoBox: {{ x: {m["geo_box"]["x"]}, y: {m["geo_box"]["y"]}, width: {m["geo_box"]["width"]}, height: {m["geo_box"]["height"]} }},\n'
        "} as const\n"
    )
    write("lib/brand/sat-logo-paths.ts", ts)
    print(f"wordmark {m['wordmark_width']} x {m['height']} | lockup {m['lockup_width']} x {m['height']}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
