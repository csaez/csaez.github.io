"""Link preview images (og:image): typographic cards in the site's palette.

Each page gets a 1200x630 PNG next to its index.html, set like a journal
page: a head (the site's mark and the name, on a hairline rule), the page
title set large, and a foot that mirrors the head (a rule and a short
folio: date and reading time on notes). Feeds show the card at around 500px
wide, so nothing on it is smaller than the folio.

The mark (two corner brackets framing an orange dot) is drawn by ``mark``,
which also renders the favicons; ``python og.py`` rewrites them in static/.

LinkedIn and Mastodon cache previews: re-scrape a page after changing its
card (e.g. LinkedIn Post Inspector).
"""

from itertools import combinations
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
FONTS = ROOT / "static" / "fonts"
SIZE = (1200, 630)
MARGIN = 88
# The mark is as tall as the name's capitals, so the two read as one
# nameplate; the head rule runs along their baseline.
MARK_SIZE = 44
FOLIO_SIZE = 40
# Head and foot rules to the title block, at the least.
RULE_GAP = 44
MAX_SIZE = 176
# A title looks balanced on the card when it reaches across most of the
# width and its shortest line isn't a stub next to the longest. Of the line
# counts that manage both, the one with the largest type wins.
MIN_REACH = 0.8
MIN_BALANCE = 0.6
LEADING = 1.05
# Approximate cap height and descender depth of Instrument Serif, per size.
CAP = 0.7
DESCENT = 0.25

# The mark's proportions, as fractions of its side.
MARK_STROKE = 0.17
MARK_ARM = 0.5
MARK_DOT = 0.22
# The PNG favicons sit on a rounded tile, with the mark inset by this fraction.
TILE_PAD = 0.18
TILE_RADIUS = 0.2

BG = "#1e2030"
INK = "#c8d3f5"
MUTED = "#828bb8"
RULE = "#444a73"
SERIF = "instrument-serif-latin-400-normal"
ACCENT = "#ff966c"

Words = list[tuple[str, bool]]
Fonts = dict[bool, ImageFont.FreeTypeFont]


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONTS / f"{name}.woff2", size)


def _fonts(size: int) -> Fonts:
    return {
        False: _font(SERIF, size),
        True: _font("instrument-serif-latin-400-italic", size),
    }


def _words(title: str) -> Words:
    """Split a title into (word, accent) pairs; ``*...*`` marks the accent."""
    out = []
    for i, part in enumerate(title.split("*")):
        out += [(w, i % 2 == 1) for w in part.split()]
    return out


def _line_width(line: Words, fonts: Fonts) -> float:
    space = fonts[False].getlength(" ")
    return sum(fonts[a].getlength(w) for w, a in line) + space * (len(line) - 1)


def _split(words: Words, n: int, fonts: Fonts) -> list[Words]:
    """The split into ``n`` lines whose longest line is shortest."""
    splits = (
        [words[i:j] for i, j in zip((0, *cuts), (*cuts, len(words)))]
        for cuts in combinations(range(1, len(words)), n - 1)
    )
    return min(splits, key=lambda ls: max(_line_width(line, fonts) for line in ls))


def _height(size: int, lines: int) -> float:
    """Cap height of the first line to the baseline of the last."""
    return size * CAP + round(size * LEADING) * (lines - 1)


def _layout(title: str, width: float, height: float) -> tuple[int, list[Words]]:
    """Line count and size for the title: see MIN_REACH and MIN_BALANCE."""
    words = _words(title)
    ref = 100
    fonts = _fonts(ref)
    options = []
    for n in range(1, min(3, len(words)) + 1):
        lines = _split(words, n, fonts)
        widths = [_line_width(line, fonts) for line in lines]
        size = min(
            MAX_SIZE,
            int(ref * width / max(widths)),
            int(height / (CAP + LEADING * (n - 1) + DESCENT)),
        )
        balanced = size * max(widths) / ref >= MIN_REACH * width and min(
            widths
        ) >= MIN_BALANCE * max(widths)
        options.append((balanced, size, lines))
    _, size, lines = max(options, key=lambda o: (o[0], o[1]))
    return size, lines


def mark(size: int, tile: bool = False) -> Image.Image:
    """The site's mark: top-left and bottom-right corner brackets framing an
    orange dot, as an RGBA image ``size`` pixels square.

    :param tile: set the mark on a rounded dark tile, as the favicons do.
    """
    scale = 8  # draw large and downsample, for smooth edges
    n = size * scale
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    x0, side = 0.0, float(n)
    if tile:
        draw.rounded_rectangle([0, 0, n - 1, n - 1], round(n * TILE_RADIUS), fill=BG)
        x0, side = n * TILE_PAD, n * (1 - 2 * TILE_PAD)
    x1 = x0 + side
    t, a = side * MARK_STROKE, side * MARK_ARM
    for box in (
        (x0, x0, x0 + a, x0 + t),
        (x0, x0, x0 + t, x0 + a),
        (x1 - a, x1 - t, x1, x1),
        (x1 - t, x1 - a, x1, x1),
    ):
        draw.rectangle([round(v) for v in box], fill=INK)
    c, r = n / 2, side * MARK_DOT / 2
    draw.ellipse([c - r, c - r, c + r, c + r], fill=ACCENT)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def _cap_matched(height: int) -> ImageFont.FreeTypeFont:
    """The serif at the size whose capitals are ``height`` pixels tall."""
    size = height
    while -_font(SERIF, size).getbbox("H", anchor="ls")[1] < height:
        size += 1
    return _font(SERIF, size)


def card(path: Path, title: str, folio: str, name: str) -> None:
    """Render a preview card to ``path``.

    :param title: the title; ``*...*`` sets a run in the accent italic.
    :param folio: short muted line in the foot (date, reading time); may be
        empty.
    :param name: the name beside the mark in the head.
    """
    img = Image.new("RGB", SIZE, BG)
    draw = ImageDraw.Draw(img)
    w, h = SIZE

    m = mark(MARK_SIZE)
    img.paste(m, (MARGIN, MARGIN), m)
    head = MARGIN + MARK_SIZE
    plate = _cap_matched(MARK_SIZE)
    x = MARGIN + MARK_SIZE + round(MARK_SIZE * 0.4)
    draw.text((x, head), name, font=plate, fill=INK, anchor="ls")
    x += plate.getlength(name) + 22
    draw.line([(x, head), (w - MARGIN, head)], fill=RULE, width=2)

    foot = h - MARGIN
    end = w - MARGIN
    if folio:
        draw.text(
            (end, foot), folio, font=_font(SERIF, FOLIO_SIZE), fill=MUTED, anchor="rs"
        )
        end -= _font(SERIF, FOLIO_SIZE).getlength(folio) + 22
    draw.line([(MARGIN, foot), (end, foot)], fill=RULE, width=2)

    top, bottom = head + RULE_GAP, foot - RULE_GAP
    size, lines = _layout(title, w - 2 * MARGIN, bottom - top)
    fonts = _fonts(size)
    lead = round(size * LEADING)
    # Centre on the letters, counting only a little of the descenders: they
    # are rare, and counting them in full lifts most titles off centre.
    block = _height(size, len(lines)) + size * DESCENT * 0.4
    baseline = top + (bottom - top - block) / 2 + size * CAP
    space = fonts[False].getlength(" ")
    for line in lines:
        x = MARGIN
        for word, accent in line:
            draw.text(
                (x, baseline),
                word,
                font=fonts[accent],
                fill=ACCENT if accent else INK,
                anchor="ls",
            )
            x += fonts[accent].getlength(word) + space
        baseline += lead

    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)


def favicon_svg() -> str:
    """The bare mark as SVG, filling the icon: the brackets follow the
    browser's colour scheme (light ink on dark tabs, the site's dark on
    light ones), the dot stays orange."""
    n = 64
    t, a = n * MARK_STROKE, n * MARK_ARM

    def rect(x: float, y: float, rw: float, rh: float) -> str:
        return f'<rect x="{x:g}" y="{y:g}" width="{rw:g}" height="{rh:g}"/>'

    bars = "".join(
        (
            rect(0, 0, a, t),
            rect(0, 0, t, a),
            rect(n - a, n - t, a, t),
            rect(n - t, n - a, t, a),
        )
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}">\n'
        f"<style>g{{fill:{BG}}}"
        f"@media (prefers-color-scheme:dark){{g{{fill:{INK}}}}}</style>\n"
        f"<g>{bars}</g>\n"
        f'<circle cx="{n / 2:g}" cy="{n / 2:g}" r="{n * MARK_DOT / 2:g}" '
        f'fill="{ACCENT}"/>\n'
        "</svg>\n"
    )


if __name__ == "__main__":
    static = ROOT / "static"
    (static / "favicon.svg").write_text(favicon_svg(), encoding="utf-8")
    # Browsers without SVG favicons (Safari) get the mark on its dark tile,
    # which reads on light and dark tabs alike.
    mark(32, tile=True).save(static / "favicon.png", optimize=True)
    # iOS rounds the corners itself and shows transparency as black, so the
    # touch icon is the full square.
    touch = Image.new("RGBA", (180, 180), BG)
    m = mark(round(180 * (1 - 2 * TILE_PAD)))
    touch.alpha_composite(m, (round(180 * TILE_PAD),) * 2)
    touch.convert("RGB").save(static / "apple-touch-icon.png", optimize=True)
    print("wrote static/favicon.svg, favicon.png, apple-touch-icon.png")
