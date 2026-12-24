"""Rebuild the README SVGs with Python and Pillow: python scripts/build_profile.py."""

from base64 import b64encode
from contextlib import ExitStack
from io import BytesIO
from math import ceil
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "assets"
CARDS = ASSETS / "cards"
CARD_WIDTH = 640
MARGIN = 20
GAP = 8

SHOWCASES = (
    ("enagi", "Harumi Ena", "Limelight Lemonade Jam", "#843d62", "#f5accd", "#fcf3f8", "#2c202d", (
        "enagi-starlight",
        "enagi-classroom-glance", "enagi-classroom-smile",
        "enagi-street-performance", "enagi-title-ensemble",
    )),
    ("tamaki-sakura", "Tamaki Sakura", "Hatsuyuki Sakura", "#65508b", "#d7c0fa", "#f6f3fc", "#252138", (
        "tamaki-sakura-classroom", "tamaki-sakura-snowmen",
        "tamaki-sakura-graduation", "tamaki-sakura-strawberry",
        "tamaki-sakura-pajamas", "tamaki-sakura-karaoke",
        "tamaki-sakura-stage", "tamaki-sakura-summer",
        "tamaki-sakura-christmas", "tamaki-sakura-bunny",
    )),
    ("tomotake-yoshino", "Tomotake Yoshino", "Senren＊Banka", "#8b4659", "#f7b4be", "#fdf4f3", "#302127", (
        "tomotake-yoshino-01", "tomotake-yoshino-05",
        "tomotake-yoshino-03", "tomotake-yoshino-06",
        "tomotake-yoshino-04", "tomotake-yoshino-07",
        "tomotake-yoshino-02", "tomotake-yoshino-08",
    )),
    ("murasame", "Murasame", "Senren＊Banka", "#3c6955", "#a9dfbd", "#f0f8f4", "#1b2a27", (
        "murasame-01", "murasame-02",
        "murasame-03",
    )),
)

FONT = '"PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", "Hiragino Sans", sans-serif'


def svg(width, height, title, style, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"
     viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<style>
  svg {{ font-family: {FONT}; }}
{style}
</style>
{body}
</svg>
"""


def image_data(image, max_size):
    image.thumbnail(max_size, Image.Resampling.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, "WEBP", quality=86, method=6, icc_profile=image.info.get("icc_profile"))
    return "data:image/webp;base64," + b64encode(buffer.getvalue()).decode("ascii")


def hero():
    nickname = "CherrySakura"
    with Image.open(ASSETS / "profile-avatar.webp") as avatar:
        portrait = image_data(avatar, (440, 440))
    style = """
  svg { --ink: #342742; --sub: #654d71; --start: #ffe9f1; --end: #ebe9ff;
        --line: #cdb5d2; --accent: #b44573; --violet: #7450b9; --glow: #c6a7f9;
        --glint: #fff; --arrival: cubic-bezier(.16, 1, .3, 1);
        --typing-cycle: 5s steps(7, end) .52s infinite both; }
  .beam, .signature-caret { opacity: 0; }
  @media (prefers-reduced-motion: no-preference) {
    .heading { animation: enter-heading .66s var(--arrival) .12s both; }
    .trace { animation: draw-trace .72s var(--arrival) .24s both; }
    .beam { animation: cross-banner 8s ease-in-out infinite; }
    .wash { animation: drift-wash 6s ease-in-out infinite alternate; }
    .signature-reveal {
      transform-origin: 268px 153px;
      animation: type-signature var(--typing-cycle);
    }
    .signature-caret {
      opacity: 1;
      animation: move-caret var(--typing-cycle), blink-caret .85s step-end infinite;
    }
  }
  @keyframes enter-heading {
    from { transform: translate(-24px, 7px); opacity: 0; }
    to { transform: translate(0, 0); opacity: 1; }
  }
  @keyframes draw-trace { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
  @keyframes cross-banner {
    0% { transform: translateX(0); opacity: 0; }
    4% { transform: translateX(300px); opacity: .85; }
    8% { transform: translateX(580px); opacity: .8; }
    12% { transform: translateX(860px); opacity: .65; }
    17%, 100% { transform: translateX(1200px); opacity: 0; }
  }
  @keyframes drift-wash {
    from { transform: translate(0, 0); }
    to { transform: translate(-78px, 30px); }
  }
  @keyframes type-signature {
    0%, 87%, 100% { transform: scaleX(0); }
    28%, 66% { transform: scaleX(1); }
  }
  @keyframes move-caret {
    0%, 87%, 100% { transform: translateX(0); }
    28%, 66% { transform: translateX(203px); }
  }
  @keyframes blink-caret { 50% { opacity: 0; } }
  @media (prefers-color-scheme: dark) {
    svg { --ink: #fff1fc; --sub: #e6caeb; --start: #45263b; --end: #262746;
          --line: #805979; --accent: #ffacd2; --violet: #c4a5ff; --glow: #925ae4;
          --glint: #ffc4ea; }
  }"""
    body = f"""
<defs>
  <linearGradient id="paper" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop stop-color="var(--start)"/>
    <stop offset="1" stop-color="var(--end)"/>
  </linearGradient>
  <linearGradient id="ink" x2="100%" y2="0%">
    <stop offset=".25" stop-color="var(--ink)"/>
    <stop offset="1" stop-color="var(--violet)"/>
  </linearGradient>
  <linearGradient id="light" x2="100%" y2="0%">
    <stop offset=".18" stop-color="var(--glint)" stop-opacity="0"/>
    <stop offset=".6" stop-color="var(--glint)" stop-opacity=".55"/>
    <stop offset="1" stop-color="var(--glint)" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="wash">
    <stop stop-color="var(--glow)" stop-opacity=".68"/>
    <stop offset="1" stop-color="var(--glow)" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="banner-frame"><rect x=".5" y=".5" width="799" height="251" rx="25"/></clipPath>
  <clipPath id="avatar-crop"><circle cx="144" cy="126" r="78"/></clipPath>
  <clipPath id="signature-clip">
    <rect class="signature-reveal" x="268" y="153" width="203" height="42"/>
  </clipPath>
</defs>
<g clip-path="url(#banner-frame)" aria-hidden="true">
  <rect width="800" height="252" fill="url(#paper)"/>
  <ellipse class="wash" cx="727" cy="114" rx="277" ry="205" fill="url(#wash)"/>
  <path d="M688 0h112v60L639 252H477Z" fill="var(--violet)" opacity=".09"/>
  <path d="M750 0h50v104L676 252h-34Z" fill="var(--accent)" opacity=".13"/>
  <path d="M722 12l-54 64m102-39-36 43m-45 97-53 63m-34-36-28 33"
        fill="none" stroke="var(--violet)" stroke-width="2" stroke-linecap="round" opacity=".3"/>
  <g class="beam">
    <path d="M-232 0H8l-211 252h-240Z" fill="url(#light)"/>
    <path d="M-58 5l-202 242M-35 14l-69 82" fill="none" stroke="var(--glint)"
          stroke-width="2" stroke-linecap="round" opacity=".65"/>
  </g>
</g>
<rect x=".5" y=".5" width="799" height="251" rx="25" fill="none" stroke="var(--line)"/>
<image x="66" y="48" width="156" height="156" clip-path="url(#avatar-crop)" href="{portrait}"/>
<path class="trace" d="M267 89h51l8-8h20" fill="none" stroke="var(--accent)"
      stroke-width="2" stroke-linecap="round" pathLength="1" stroke-dasharray="1" aria-hidden="true"/>
<text class="heading" x="264" y="145" lang="en" font-size="48" font-weight="700"
      letter-spacing="2" fill="url(#ink)">{nickname}</text>
<text x="268" y="185" lang="ja" font-size="26" letter-spacing="3"
      textLength="203" lengthAdjust="spacingAndGlyphs"
      fill="var(--sub)" clip-path="url(#signature-clip)">初雪から桜まで</text>
<path class="signature-caret" d="M271 163v26" stroke="var(--accent)" stroke-width="2"
      stroke-linecap="round" aria-hidden="true"/>"""
    return svg(800, 252, f"{nickname} · 初雪から桜まで", style, body)


def gallery(artworks):
    y = 100
    content_width = CARD_WIDTH - 2 * MARGIN
    first_pair = len(artworks) % 2
    rows = [artworks[:1]] if first_pair else []
    rows.extend(artworks[start:start + 2] for start in range(first_pair, len(artworks), 2))
    tiles = []
    for row in rows:
        with ExitStack() as stack:
            images = [stack.enter_context(Image.open(ASSETS / f"{name}.webp"))
                      for name in row]
            ratios = [image.width / image.height for image in images]
            height = (content_width - GAP * (len(row) - 1)) / sum(ratios)
            x = MARGIN
            for image, ratio in zip(images, ratios):
                width = height * ratio
                bounds = f'x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}"'
                data = image_data(image, (ceil(2 * width), ceil(2 * height)))
                tiles.append(f'<image {bounds} preserveAspectRatio="xMidYMid meet" href="{data}"/>')
                x += width + GAP
        y += height + GAP
    return "\n".join(tiles), ceil(y - GAP + MARGIN)


def showcase(name, work, accent, dark_accent, paper, dark_paper, artworks):
    tiles, height = gallery(artworks)
    style = f"""
  svg {{ --paper: {paper}; --ink: #302338; --accent: {accent}; --line: {accent}; }}
  @media (prefers-color-scheme: dark) {{
    svg {{ --paper: {dark_paper}; --ink: #f9edf9; --accent: {dark_accent}; --line: {dark_accent}; }}
  }}"""
    body = f"""
<rect x=".5" y=".5" width="{CARD_WIDTH - 1}" height="{height - 1}" rx="20" fill="var(--paper)"/>
<rect x=".5" y=".5" width="{CARD_WIDTH - 1}" height="{height - 1}" rx="20"
      fill="none" stroke="var(--line)" stroke-opacity=".35"/>
<text x="24" y="49" lang="en" font-size="36" font-weight="700" fill="var(--ink)">{escape(name)}</text>
<text x="24" y="82" lang="en" font-size="24" fill="var(--accent)">{escape(work)}</text>
{tiles}"""
    return svg(CARD_WIDTH, height, f"{name} · {work}", style, body)


def main():
    CARDS.mkdir(exist_ok=True)
    (CARDS / "hero.svg").write_text(hero(), encoding="utf-8", newline="\n")
    for slug, *details in SHOWCASES:
        (CARDS / f"{slug}.svg").write_text(showcase(*details), encoding="utf-8", newline="\n")
    print(f"Wrote the hero and {len(SHOWCASES)} character showcases")


if __name__ == "__main__":
    main()
