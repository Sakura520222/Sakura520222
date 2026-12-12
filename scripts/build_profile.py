"""Rebuild the README image with Python and Pillow: python scripts/build_profile.py."""

from base64 import b64decode, b64encode
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from PIL import Image


ASSETS = Path(__file__).resolve().parents[1] / "assets"
WIDTH = 800
INSET = 30
CONTENT_WIDTH = WIDTH - INSET * 2
GAP = 15
SVG_NAMESPACE = "http://www.w3.org/2000/svg"


GALLERY = (
    (
        "Sakura Tamaki", "はつゆきさくら", "snow",
        (
            ("tamaki-sakura-classroom",),
            ("tamaki-sakura-snowmen", "tamaki-sakura-graduation"),
            ("tamaki-sakura-strawberry", "tamaki-sakura-pajamas"),
            ("tamaki-sakura-christmas", "tamaki-sakura-karaoke"),
            ("tamaki-sakura-stage", "tamaki-sakura-summer"),
            ("tamaki-sakura-bunny",),
        ),
    ),
    (
        "Yoshino Tomotake", "Senren＊Banka", "blossom",
        (
            ("tomotake-yoshino-01", "tomotake-yoshino-05"),
            ("tomotake-yoshino-03", "tomotake-yoshino-06"),
            ("tomotake-yoshino-04", "tomotake-yoshino-07"),
            ("tomotake-yoshino-02", "tomotake-yoshino-08"),
        ),
    ),
    (
        "Murasame", "Senren＊Banka", "leaf",
        (
            ("murasame-03",),
            ("murasame-01", "murasame-02"),
        ),
    ),
)


STYLE = """
  svg {
    --ink: #332742;
    --muted: #574960;
    --lavender: #6e5488;
    --rose: #9a526d;
    --sage: #476b5e;
    --paper: #f8f4fa;
    --spring: #f3f8f3;
    --hero-start: #f8dfec;
    --hero-end: #e5e9fa;
    --cover-mat: #fff9fd;
    --card: #fffdfd;
    --line: #dfd4e4;
    --image-edge: #000;
    --flake: #fff;
    --petal: #d977a2;
    font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", "Hiragino Sans", sans-serif;
  }
  text { fill: var(--ink); }
  .title, .character {
    font-family: "Songti SC", "Noto Serif CJK SC", SimSun, serif;
    font-weight: 700;
  }
  .title { font-size: 59px; letter-spacing: 4px; }
  .motto { font-size: 26px; letter-spacing: 3px; fill: var(--muted); }
  .character { font-size: 42px; letter-spacing: 1px; }
  .work { font-size: 25px; fill: var(--accent); }
  .snow { --accent: var(--lavender); }
  .blossom { --accent: var(--rose); }
  .leaf { --accent: var(--sage); }
  .accent { color: var(--accent); fill: currentColor; }
  .card, .mat { stroke: var(--line); }
  .card { fill: var(--card); }
  .mat { fill: var(--cover-mat); }
  .image-edge { fill: none; stroke: var(--image-edge); stroke-opacity: .1; }
  .flake { fill: var(--flake); opacity: .82; animation: drift-snow var(--time) linear var(--delay) infinite; }
  .petal { color: var(--petal); opacity: .58; animation: drift-petal var(--time) ease-in-out var(--delay) infinite; }
  .wave { animation: roll-wave 12s cubic-bezier(.33,.28,.67,.72) infinite; }
  .wave-back { animation-duration: 18s; animation-direction: reverse; opacity: .46; }
  /* Each half-cycle advances half a wavelength. */
  @keyframes roll-wave {
    50% { transform: translateX(-240px); }
    100% { transform: translateX(-480px); }
  }
  @keyframes drift-snow {
    0% { opacity: 0; transform: translate(-5px, -13px); }
    20%, 73% { opacity: .86; }
    100% { opacity: 0; transform: translate(21px, 49px); }
  }
  @keyframes drift-petal {
    0% { opacity: 0; transform: translate(-9px, -12px) rotate(-18deg); }
    26%, 71% { opacity: .67; }
    100% { opacity: 0; transform: translate(26px, 34px) rotate(58deg); }
  }
  @media (prefers-color-scheme: dark) {
    .wave-back { opacity: .18; }
    svg {
      --ink: #f5eafa;
      --muted: #e1d1e6;
      --lavender: #d0b8ed;
      --rose: #eda5be;
      --sage: #a9d5b9;
      --paper: #1f1829;
      --spring: #1a2825;
      --hero-start: #432640;
      --hero-end: #262c48;
      --cover-mat: #332a43;
      --card: #2a2234;
      --line: #4f3e5b;
      --image-edge: #fff;
      --flake: #e0dbff;
      --petal: #efa0c4;
    }
  }
  @media (prefers-reduced-motion: reduce) {
    .wave, .flake, .petal { animation: none; }
  }
"""


DEFINITIONS = """
  <linearGradient id="paper" x2="0" y2="1" gradientUnits="objectBoundingBox">
    <stop stop-color="var(--paper)"/>
    <stop offset="1" stop-color="var(--spring)"/>
  </linearGradient>
  <linearGradient id="hero" x1="0" y1="1" x2="1" y2="0">
    <stop stop-color="var(--hero-start)"/>
    <stop offset="1" stop-color="var(--hero-end)"/>
  </linearGradient>
  <path id="wave" d="M0 0q60 -11 120 -11t120 11 120 11 120 -11
                      120 -11 120 11 120 11 120 -11
                      120 -11 120 11 120 11 120 -11V48H0Z"/>
  <path id="petal" d="M0 8C-6 5-7-2-3-8L0-6 3-8C7-2 6 5 0 8Z" fill="currentColor"/>
  <g id="flower">
    <use href="#petal" y="-7"/>
    <use href="#petal" y="-7" transform="rotate(72)"/>
    <use href="#petal" y="-7" transform="rotate(144)"/>
    <use href="#petal" y="-7" transform="rotate(216)"/>
    <use href="#petal" y="-7" transform="rotate(288)"/>
    <circle r="2.2" fill="var(--card)"/>
  </g>
  <path id="snowflake" d="M0-13v26m-11.26-19.5 22.52 13m-22.52 0 22.52-13M-3-10l3 3 3-3m-3 17-3 3m3-3 3 3" fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.9"/>
  <path id="leaf" d="M-14 5C-11-10 4-14 14-12 13 2 4 13-11 11L6-4-14 9Z" fill="currentColor"/>
"""


def image_data(image, max_size):
    image.thumbnail(max_size, Image.Resampling.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, "WEBP", quality=88, method=6, icc_profile=image.info.get("icc_profile"))
    return "data:image/webp;base64," + b64encode(buffer.getvalue()).decode("ascii")


def hero():
    old_banner = ElementTree.parse(ASSETS / "profile-banner.svg")
    portrait = old_banner.find(f".//{{{SVG_NAMESPACE}}}image").get("href")
    with Image.open(BytesIO(b64decode(portrait.split(",", 1)[1]))) as source:
        portrait_data = image_data(source, (760, 690))

    snow = (
        (39, 38, 3.2, 12, -2), (104, 41, 4, 11, -5), (246, 55, 2.4, 14, -1),
        (360, 85, 3.8, 12, -8), (408, 193, 4.4, 10, -3), (720, 16, 2.8, 13, -6),
        (428, 239, 3.0, 11, -9), (754, 221, 4, 15, -12), (32, 195, 2.5, 12, -9),
    )
    petals = ((377, 206, 0.65, 12, -4), (425, 40, 0.72, 15, -2), (738, 253, 0.74, 13, -8))
    particles = [
        f'<circle class="flake" cx="{x}" cy="{y}" r="{radius}" style="--time:{duration}s;--delay:{delay}s"/>'
        for x, y, radius, duration, delay in snow
    ]
    particles.extend(
        f'<g transform="translate({x} {y}) scale({scale})"><use class="petal" href="#petal" '
        f'style="--time:{duration}s;--delay:{delay}s"/></g>'
        for x, y, scale, duration, delay in petals
    )
    return f"""
<g class="snow">
  <defs><clipPath id="cover-frame"><rect x="454" y="28" width="311" height="243" rx="20"/></clipPath></defs>
  <path d="M28 0H772A28 28 0 0 1 800 28V284H0V28A28 28 0 0 1 28 0Z" fill="url(#hero)"/>
  <g aria-hidden="true">
    <circle cx="587" cy="99" r="173" fill="var(--card)" opacity=".26"/>
    <use class="wave wave-back" href="#wave" x="-120" y="254" fill="var(--flake)"/>
    <use class="wave" href="#wave" y="268" fill="var(--paper)"/>
    <path d="M45 95h76" stroke="var(--accent)" stroke-width="1" opacity=".55"/>
    <use href="#flower" class="accent" transform="translate(137 95) scale(.52)" opacity=".76"/>
  </g>
  <rect class="mat" x="447" y="21" width="325" height="257" rx="26"/>
  <image id="cover-art" x="454" y="28" width="311" height="243" preserveAspectRatio="xMidYMin slice"
         clip-path="url(#cover-frame)" href="{portrait_data}"/>
  <rect class="image-edge" x="454" y="28" width="311" height="243" rx="20"/>
  <text class="title" x="43" y="164">车厘子小樱</text>
  <text class="motto" lang="ja" x="46" y="216">初雪から桜まで</text>
  <g aria-hidden="true">{''.join(particles)}</g>
</g>"""


def section_heading(name, game, theme, y):
    symbol = {"snow": "snowflake", "blossom": "flower", "leaf": "leaf"}[theme]
    return f"""
  <g class="{theme}">
    <use href="#{symbol}" class="accent" transform="translate(50 {y + 26}) scale(.85)" aria-hidden="true"/>
    <text class="character" lang="{'en' if name.isascii() else 'ja'}" x="76" y="{y + 40}">{escape(name)}</text>
    <text class="work" lang="{'en' if game[0].isascii() else 'ja'}" x="{WIDTH - INSET}" y="{y + 37}" text-anchor="end">{escape(game)}</text>
    <path d="M{INSET} {y + 58}H{WIDTH - INSET}" stroke="var(--line)"/>
  </g>"""


def gallery_card(name, source, x, y, width, height):
    frame = f"frame-{name}"
    bounds = f'x="{x}" y="{y}" width="{width}" height="{height}"'
    data = image_data(source, (round(width * 1.65), round(height * 1.65)))
    return f"""
  <g id="{name}">
    <defs><clipPath id="{frame}"><rect {bounds} rx="15"/></clipPath></defs>
    <rect class="card" {bounds} rx="15"/>
    <image {bounds} clip-path="url(#{frame})"
           preserveAspectRatio="none" href="{data}"/>
    <rect class="image-edge" {bounds} rx="15"/>
  </g>"""


def gallery_row(artworks, y):
    sources = [Image.open(ASSETS / f"{name}.webp") for name in artworks]
    try:
        aspects = [image.width / image.height for image in sources]
        area = CONTENT_WIDTH - GAP * (len(artworks) - 1)
        if len(artworks) == 1 and aspects[0] < 1.5:
            area = min(area, 610)
        height = round(area / sum(aspects))
        widths = [round(height * aspect) for aspect in aspects[:-1]]
        widths.append(area - sum(widths))
        x = (WIDTH - area - GAP * (len(artworks) - 1)) // 2
        cards = []
        for name, source, width in zip(artworks, sources, widths):
            cards.append(gallery_card(name, source, x, y, width, height))
            x += width + GAP
        return "".join(cards), y + height + GAP
    finally:
        for source in sources:
            source.close()


def main():
    body = [hero()]
    y = 308
    for name, game, theme, rows in GALLERY:
        body.append(section_heading(name, game, theme, y))
        y += 73
        for row in rows:
            markup, y = gallery_row(row, y)
            body.append(markup)
        y += 28

    height = y + 1
    svg = f"""<svg xmlns="{SVG_NAMESPACE}" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}"
     role="img" aria-labelledby="profile-title">
<title id="profile-title">车厘子小樱</title>
<style>{STYLE}</style>
<defs>{DEFINITIONS}</defs>
<rect width="{WIDTH}" height="{height}" rx="28" fill="url(#paper)"/>
{''.join(body)}
</svg>
"""
    output = ASSETS / "profile.svg"
    output.write_text(svg, encoding="utf-8", newline="\n")
    print(f"{output.name}: {WIDTH} × {height}, {output.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
