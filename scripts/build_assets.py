"""Build the animated SVG assets used in README.md.

Run: python scripts/build_assets.py
Outputs: assets/icons/*.svg (animated tech-stack icons) and assets/divider.svg

Icons come from two sources and share one animation style (outline draws itself, then fills):
  * qkrdmstlr3/techstack-generator (MIT): vendored as-is
  * Simple Icons (CC0): same draw-and-fill animation applied here for logos the pack lacks
"""
import os
import re
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..", "assets")
TSG = "https://raw.githubusercontent.com/qkrdmstlr3/techstack-generator/master/static/{}-icon.svg"
SIMPLE = "https://cdn.jsdelivr.net/npm/simple-icons@13.21.0/icons/{}.svg"

# output name -> techstack-generator icon name
VENDORED = {
    "python": "python", "javascript": "js", "cpp": "cpp", "django": "django",
    "restapi": "restapi", "docker": "docker", "nginx": "nginx", "mysql": "mysql",
}
# output name -> (simple-icons slug, brand colour)
GENERATED = {
    "bash": ("gnubash", "#4EAA25"),
    "html": ("html5", "#E34F26"),
    "css": ("css3", "#1572B6"),
    "postgres": ("postgresql", "#4169E1"),
    "fastapi": ("fastapi", "#009688"),
    "flask": ("flask", "#8B949E"),  # Flask's black logo would vanish on dark mode
}
ACCENT = "#ABF8FE"  # matches the typing SVG colour
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important;fill:currentColor}}"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "readme-assets"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def draw_fill_icon(slug, color):
    """Simple Icons logo animated like techstack-generator: trace outline, then fill, loop 5s."""
    d = re.search(r'<path d="([^"]+)"', fetch(SIMPLE.format(slug))).group(1)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 28 28" color="{color}">'
        "<style>"
        "@keyframes draw{0%{stroke-dasharray:0 100;fill:transparent}"
        "50%{stroke-dasharray:100 100;fill:transparent}"
        f"75%,100%{{stroke-dasharray:100 100;fill:{color}}}}}"
        f"path{{fill:transparent;stroke:{color};stroke-width:.3px;"
        "animation:draw 5s linear infinite}"
        f"{REDUCED}</style>"
        f'<path pathLength="100" d="{d}"/></svg>\n'
    )


def divider():
    w = 800
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="6" viewBox="0 0 {w} 6">'
        "<style>.s{animation:s 6s ease-in-out infinite}"
        f"@keyframes s{{0%{{transform:translateX(-240px)}}100%{{transform:translateX({w}px)}}}}"
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>"
        '<defs><linearGradient id="g" x1="0" x2="1">'
        f'<stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{ACCENT}"/>'
        f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient></defs>'
        f'<rect y="2.5" width="{w}" height="1" fill="#8b949e" opacity=".35"/>'
        '<rect class="s" y="2" width="240" height="2" rx="1" fill="url(#g)"/></svg>\n'
    )


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    icons = os.path.join(ROOT, "icons")
    for name, src in VENDORED.items():
        write(os.path.join(icons, f"{name}.svg"), fetch(TSG.format(src)))
    for name, (slug, color) in GENERATED.items():
        write(os.path.join(icons, f"{name}.svg"), draw_fill_icon(slug, color))
    write(os.path.join(ROOT, "divider.svg"), divider())
    print(f"built {len(VENDORED) + len(GENERATED)} icons and divider.svg")


if __name__ == "__main__":
    main()
