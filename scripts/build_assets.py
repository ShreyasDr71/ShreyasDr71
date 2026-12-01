"""Build the animated SVG assets used in README.md.

Run: python scripts/build_assets.py
Outputs: assets/icons/*.svg (floating icons), assets/marquee.svg, assets/divider.svg
"""
import os
import re
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..", "assets")
OPENAPI = "https://raw.githubusercontent.com/devicons/devicon/master/icons/openapi/openapi-original.svg"

# (file name, skillicons id or None for a custom source)
ICONS = [
    ("python", "py"), ("javascript", "js"), ("cpp", "cpp"), ("django", "django"),
    ("restapi", None), ("docker", "docker"), ("nginx", "nginx"),
    ("bash", "bash"), ("html", "html"), ("css", "css"), ("postgres", "postgres"),
    ("fastapi", "fastapi"), ("flask", "flask"), ("mysql", "mysql"),
]
ACCENT = "#ABF8FE"  # matches the typing SVG colour
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "readme-assets"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def inner_svg(name, sid):
    """Return a 256x256 <svg> fragment for an icon, with ids made unique."""
    if sid:
        src = fetch(f"https://skillicons.dev/icons?i={sid}")
        frag = re.search(r"<g transform=\"translate\(0, 0\)\">\s*(<svg.*?</svg>)\s*</g>", src, re.S).group(1)
    else:  # devicon OpenAPI logo placed on a skillicons-style tile
        logo = re.sub(r"<\?xml.*?\?>", "", fetch(OPENAPI)).strip()
        logo = re.sub(r"<svg", '<svg x="48" y="48" width="160" height="160"', logo, count=1)
        frag = ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
                f'<rect width="256" height="256" rx="60" fill="#242938"/>{logo}</svg>')
    ids = set(re.findall(r'id="([^"]+)"', frag))
    for i in ids:
        frag = frag.replace(f'id="{i}"', f'id="{name}-{i}"')
        frag = frag.replace(f"url(#{i})", f"url(#{name}-{i})")
        frag = frag.replace(f'href="#{i}"', f'href="#{name}-{i}"')
    return frag


def floating_icon(frag, delay):
    # 256 icon inside a 288 canvas so the bob never clips
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="288" height="288" viewBox="0 0 288 288">'
        f"<style>.f{{animation:f 4s ease-in-out {delay:.2f}s infinite}}"
        "@keyframes f{0%,100%{transform:translateY(6px)}50%{transform:translateY(-6px)}}"
        f"{REDUCED}</style>"
        f'<g class="f"><g transform="translate(16 16)">{frag}</g></g></svg>\n'
    )


def marquee(frags):
    size, gap = 48, 20
    step = size + gap
    span = step * len(frags)
    w, h = 820, 72
    items = []
    for copy in range(2):
        for i, frag in enumerate(frags):
            x = copy * span + i * step
            items.append(f'<g transform="translate({x} 12) scale({size / 256})">{frag}</g>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<style>.m{{animation:m 40s linear infinite}}"
        f"@keyframes m{{from{{transform:translateX(0)}}to{{transform:translateX(-{span}px)}}}}{REDUCED}</style>"
        '<defs><linearGradient id="fade" x1="0" x2="1">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/>'
        '<stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        f'</linearGradient><mask id="mask"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask></defs>'
        f'<g mask="url(#mask)"><g class="m">{"".join(items)}</g></g></svg>\n'
    )


def divider():
    w = 800
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="6" viewBox="0 0 {w} 6">'
        "<style>.s{animation:s 6s ease-in-out infinite}"
        f"@keyframes s{{0%{{transform:translateX(-240px)}}100%{{transform:translateX({w}px)}}}}{REDUCED}</style>"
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
    frags = []
    for n, (name, sid) in enumerate(ICONS):
        frag = inner_svg(name, sid)
        frags.append(frag)
        write(os.path.join(ROOT, "icons", f"{name}.svg"), floating_icon(frag, -n * 0.55))
    # marquee needs its own id namespace so it doesn't collide with itself across the two copies
    mfrags = [inner_svg(f"m-{name}", sid) for name, sid in ICONS]
    write(os.path.join(ROOT, "marquee.svg"), marquee(mfrags))
    write(os.path.join(ROOT, "divider.svg"), divider())
    print("built", len(frags), "icons, marquee.svg, divider.svg")


if __name__ == "__main__":
    main()
