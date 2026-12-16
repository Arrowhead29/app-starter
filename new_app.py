#!/usr/bin/env python3
"""Makes a new iPhone app from template/.

    python3 new_app.py "TV Remote" --out ../tv-remote --color teal

Writes a complete app into --out (a fresh clone of the new, empty repo): an Xcode project, the
shared Swift pieces, an icon, the compile check, and a CLAUDE.md with Kyle's standing rules.
It prints the bundle ID and what to do next. Nothing is committed or pushed.
"""

import argparse
import colorsys
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "template"

# Light, middle and dark stops for the icon, then the accent color.
COLORS = {
    "orange": ("#FF9433", "#DB4D0D", "#8C2405", "#FF7A2E"),
    "blue": ("#5CA3FF", "#1A61EB", "#0A2980", "#2F7BFF"),
    "green": ("#73E073", "#219E4D", "#0A4D24", "#2FB45C"),
    "purple": ("#B885FF", "#7A3DE0", "#38147A", "#8E55F0"),
    "teal": ("#4DD9D9", "#0D94A6", "#054757", "#14A8B8"),
    "pink": ("#FF80B3", "#E0337A", "#7A0F3D", "#F0488C"),
    "red": ("#FF6B61", "#D62424", "#730A0F", "#EB3B36"),
    "yellow": ("#FFD952", "#EB9E0F", "#854D05", "#F0AA1E"),
    "graphite": ("#9EA3AD", "#5C616B", "#24262B", "#6E7480"),
}

CATEGORIES = ["utilities", "games", "entertainment", "productivity", "sports", "lifestyle",
              "social-networking", "photo-video", "music", "finance", "education", "developer-tools"]

# A Swift module with one of these names would hide Apple's framework of the same name.
TAKEN = {"App", "Swift", "SwiftUI", "UIKit", "Foundation", "Network", "Photos", "Contacts", "Messages",
         "Translation", "Vision", "Speech", "Charts", "Observation", "Combine", "Intents", "Maps", "MapKit",
         "Games", "GameKit", "GameController", "Metal", "Security", "Matter", "Spatial", "StoreKit",
         "Symbols", "System", "Testing", "Accounts", "Social", "Accessibility", "Duo", "Haptics"}


def fail(message):
    sys.exit(f"error: {message}")


def module_name(name):
    words = re.findall(r"[A-Za-z0-9]+", name)
    module = "".join(w[0].upper() + w[1:] for w in words)
    if not module:
        fail("the name needs at least one letter or digit; pass --module for names without any")
    if module[0].isdigit():
        module = "App" + module
    return module + "App" if module in TAKEN else module


def slug(name):
    return "-".join(re.findall(r"[a-z0-9]+", name.lower()))


def stops_for(color):
    if color in COLORS:
        return COLORS[color]
    if not re.fullmatch(r"#?[0-9A-Fa-f]{6}", color):
        fail(f"--color is one of {', '.join(COLORS)}, or a hex color like #1E90FF")
    accent = "#" + color.lstrip("#").upper()
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb(accent)))

    def at(lightness):
        return "#%02X%02X%02X" % tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, lightness, s))

    return at(min(0.9, l + 0.16)), at(l * 0.85), at(l * 0.42), accent


def rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def find_font(size):
    from PIL import ImageFont
    for family in ("Inter Display:bold", "Inter:bold", "Roboto:bold", "DejaVu Sans:bold"):
        try:
            path = subprocess.run(["fc-match", "-f", "%{file}", family], capture_output=True, text=True).stdout
            if path:
                return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def draw_icon(path, initials, stops, dark):
    """The app's initials on a gradient. Icons must be opaque, so there's no alpha channel."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter

    size = 1024
    y, x = np.mgrid[0:size, 0:size].astype("float32") / (size - 1)
    t = ((x + y) / 2)[..., None]
    light, middle, deep = (np.array(rgb(s), "float32") for s in stops[:3])
    if dark:
        light, middle, deep = (np.array(c, "float32") for c in ((44, 45, 50), (26, 27, 30), (12, 12, 14)))
    base = np.where(t < 0.5, light + (middle - light) * t * 2, middle + (deep - middle) * (t * 2 - 1))
    glow = np.clip(1 - np.hypot(x, y) / 0.85, 0, 1)[..., None] * (0.06 if dark else 0.22)
    image = Image.fromarray((base + (255 - base) * glow).clip(0, 255).astype("uint8"), "RGB")

    font = find_font(520 if len(initials) < 2 else 430)
    left, top, right, bottom = font.getbbox(initials)
    at = ((size - right - left) / 2, (size - bottom - top) / 2)
    shadow = Image.new("L", (size, size), 0)
    ImageDraw.Draw(shadow).text((at[0], at[1] + 14), initials, font=font, fill=90)
    image.paste((0, 0, 0), mask=shadow.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(image).text(at, initials, font=font, fill=rgb(stops[0]) if dark else (255, 255, 255))
    image.save(path)


def use_icon(source, folder):
    from PIL import Image
    image = Image.open(source)
    if image.size[0] != image.size[1]:
        fail(f"the icon has to be square; {source} is {image.size[0]}x{image.size[1]}")
    image = image.convert("RGBA").resize((1024, 1024), Image.LANCZOS)
    flat = Image.new("RGB", image.size, (0, 0, 0))
    flat.paste(image, mask=image.getchannel("A"))
    for name in ("AppIcon.png", "AppIcon-Dark.png"):
        flat.save(folder / name)


def main():
    parser = argparse.ArgumentParser(description="Make a new iPhone app from the template.")
    parser.add_argument("name", help="the name under the icon, like \"TV Remote\"")
    parser.add_argument("--out", required=True, type=Path, help="the new repo's folder (empty apart from .git)")
    parser.add_argument("--color", default="blue", help=f"{', '.join(COLORS)}, or a hex color")
    parser.add_argument("--bundle", help="bundle ID; app.<name>.ios if left out")
    parser.add_argument("--module", help="Swift module and project name; made from the name if left out")
    parser.add_argument("--category", default="utilities", choices=CATEGORIES)
    parser.add_argument("--about", default="", help="one line on what the app is, for its README and CLAUDE.md")
    parser.add_argument("--initials", help="one or two letters for the icon")
    parser.add_argument("--icon", type=Path, help="a square PNG to use as the icon")
    args = parser.parse_args()

    name = args.name.strip()
    if not 1 <= len(name) <= 30:
        fail("App Store names are 1 to 30 characters")
    if re.search(r'["\\\n$]', name):
        fail("leave quotes, backslashes and $ out of the name")
    module = args.module or module_name(name)
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", module):
        fail("--module is letters and digits, starting with a capital")
    bundle = args.bundle or f"app.{slug(name) or module.lower()}.ios"
    if not re.fullmatch(r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", bundle):
        fail(f"{bundle} isn't a valid bundle ID")
    stops = stops_for(args.color)

    out = args.out.resolve()
    if out == ROOT or ROOT in out.parents:
        fail("--out can't be inside app-starter")
    if out.exists() and any(p.name != ".git" for p in out.iterdir()):
        fail(f"{out} already has files in it")
    out.mkdir(parents=True, exist_ok=True)

    repo = out.name
    words = {
        "StarterApp": module,
        "app.starterapp.ios": bundle,
        "Starter App": name,
        "public.app-category.utilities": f"public.app-category.{args.category}",
        "{{REPO}}": repo,
        "{{ABOUT}}": args.about.strip() or "An iPhone app.",
    }
    pattern = re.compile("|".join(re.escape(w) for w in words))

    for source in sorted(TEMPLATE.rglob("*")):
        if source.is_dir():
            continue
        target = out / str(source.relative_to(TEMPLATE)).replace("StarterApp", module)
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            text = source.read_bytes().decode("utf-8")
            target.write_bytes(pattern.sub(lambda m: words[m.group(0)], text).encode("utf-8"))
        except UnicodeDecodeError:
            shutil.copyfile(source, target)

    assets = out / module / "Assets.xcassets"
    red, green, blue = (f"{c / 255:.3f}" for c in rgb(stops[3]))
    (assets / "AccentColor.colorset" / "Contents.json").write_text(json.dumps({
        "colors": [{"color": {"color-space": "srgb", "components": {
            "alpha": "1.000", "blue": blue, "green": green, "red": red}}, "idiom": "universal"}],
        "info": {"author": "xcode", "version": 1},
    }, indent=2) + "\n")

    icons = assets / "AppIcon.appiconset"
    if args.icon:
        use_icon(args.icon, icons)
    else:
        found = re.findall(r"[A-Za-z0-9]+", name)
        initials = (args.initials or "".join(w[0] for w in found[:2]) or module[0]).upper()[:2]
        draw_icon(icons / "AppIcon.png", initials, stops, dark=False)
        draw_icon(icons / "AppIcon-Dark.png", initials, stops, dark=True)

    print(f"Made {name} in {out}")
    print(f"  project    {module}.xcodeproj")
    print(f"  bundle ID  {bundle}")
    print(f"Next: commit and push it to the {repo} repo, then run Ship in app-starter with repo={repo}.")


if __name__ == "__main__":
    main()
