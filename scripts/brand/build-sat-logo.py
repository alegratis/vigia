"""
Genera la identidad tipográfica del SAT (Sistema de Alertas Tempranas de GeoSevilla):

- public/brand/sat-wordmark-{light,dark}.svg   solo "SAT."
- public/brand/sat-logo-{light,dark}.svg       "SAT." + divisor + "Sistema de Alertas / Tempranas"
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
PAPER = "#f4f6f0"

WORDMARK_TRACKING = -0.02  # em
LABEL_TRACKING = 0.14  # em
CAP_HEIGHT = 28.0  # altura de las mayúsculas de "SAT." en unidades del logotipo
LABEL_SIZE = 10.0
LABEL_GAP = 5.5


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

    # Descripción en dos líneas, centrada verticalmente respecto de las mayúsculas del wordmark.
    plex_upm = plex["head"].unitsPerEm
    plex_cap = plex["OS/2"].sCapHeight
    label_scale = LABEL_SIZE / plex_upm
    label_cap = plex_cap * label_scale
    block = label_cap * 2 + LABEL_GAP
    top = (height - block) / 2
    line1_base = top + label_cap
    line2_base = line1_base + LABEL_GAP + label_cap

    l1, w1 = shape(plex, plex_data, "SISTEMA DE ALERTAS", LABEL_TRACKING)
    l2, w2 = shape(plex, plex_data, "TEMPRANAS", LABEL_TRACKING)

    divider_x = round(wordmark_width + 13, 2)
    label_x = divider_x + 13
    label1_d = outline(plex, l1, label_scale, label_x, line1_base)
    label2_d = outline(plex, l2, label_scale, label_x, line2_base)
    lockup_width = round(label_x + max(w1, w2) * label_scale, 2)

    return {
        "height": height,
        "wordmark_width": wordmark_width,
        "lockup_width": lockup_width,
        "divider_x": divider_x,
        "letters": letters_d,
        "dot": dot_d,
        "label1": label1_d,
        "label2": label2_d,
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
        f'<path fill="{MUTED[mode]}" d="{m["label1"]}{m["label2"]}"/></svg>\n'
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
        f'  label: "{m["label1"]}{m["label2"]}",\n'
        "} as const\n"
    )
    write("lib/brand/sat-logo-paths.ts", ts)
    print(f"wordmark {m['wordmark_width']} x {m['height']} | lockup {m['lockup_width']} x {m['height']}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
