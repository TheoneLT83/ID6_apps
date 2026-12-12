"""Colour themes for the full-screen picture packs (2026-12-03).

Reads a built plugin/<App>_screen.pak (format: tools/make_screen_pack.py) and writes plugin/<App>_screen_<theme>.pak
with the warm accents (reds, oranges, ambers) turned to the theme's hue. Whites, greys and the blue M stripe stay
as they are, and so do the pictures in KEEP: the M logo header, the shift lights and every warning picture (they must
stay red/amber/green whatever the theme). Nothing else changes: same pictures, same IDs, same layout, so the
full-screen program draws a themed pack exactly as it draws the stock one. To use a theme, install the themed file
on the car under the stock name (<App>_screen.pak); the assistant does this when a theme is picked.

Usage: python tools/make_theme_pack.py MShift [theme ...]      themes: blue green purple teal (default: all)
"""
import colorsys
import struct
import sys
from pathlib import Path

NATIVE = Path(__file__).resolve().parents[1]
MAGIC = 0x3150534D
# theme -> target hue (degrees); red 355 deg is the stock accent
THEMES = {"blue": 212, "green": 132, "purple": 278, "teal": 182}
WARM_LOW, WARM_HIGH = 330.0, 55.0   # hues treated as accent: 330..360 and 0..55 degrees
MIN_SAT = 0.30
KEEP = {
    "MShift": set([55997]) | set(range(55866, 55880))          # header (tools/fs_header.py), shift lights
              | set(range(55902, 55914)) | {55915}               # warning digits, SHIFT flag on
              | set(range(55776, 55789)),                        # warning gear glyphs, SHIFT status strip
}


def recolour(word, target, cache):
    if word in cache:
        return cache[word]
    a = word >> 24
    out = word
    if a:
        r, g, b = ((word >> 16) & 255) * 255 / a, ((word >> 8) & 255) * 255 / a, (word & 255) * 255 / a
        h, s, v = colorsys.rgb_to_hsv(min(r, 255) / 255, min(g, 255) / 255, min(b, 255) / 255)
        deg = h * 360
        if s >= MIN_SAT and (deg >= WARM_LOW or deg <= WARM_HIGH):
            off = deg - 360 if deg >= WARM_LOW else deg       # -30..55 round red
            nh = ((target + off * 0.6) % 360) / 360           # keep part of the orange-red spread
            nr, ng, nb = colorsys.hsv_to_rgb(nh, s, v)
            nr, ng, nb = (round(c * 255) for c in (nr, ng, nb))
            out = (a << 24) | ((nr * a + 127) // 255) << 16 | ((ng * a + 127) // 255) << 8 | ((nb * a + 127) // 255)
    cache[word] = out
    return out


def theme_pack(words, target, keep=()):
    w = list(words)
    assert w[0] == MAGIC and w[1] == 1, "not an MSP1 pack"
    if (w[2] >> 16) & 255 > 8:          # a coloured background follows the accent too (all stock ones are near-black)
        w[2] = recolour(w[2] | 0xFF000000, target, {}) | 0xFF000000
    ncomp, nmodels, npics = w[3], w[4], w[5]
    i = 6 + ncomp * 5 + nmodels * 2
    cache = {}
    for _ in range(npics):
        pid, _ox, _oy, cw, ch = w[i:i + 5]
        i += 5
        if not cw:
            continue
        skip = pid in keep
        for _row in range(ch):
            spans = w[i]
            i += 1
            for _ in range(spans):
                n = w[i + 1]
                i += 2
                if not skip:
                    for k in range(i, i + n):
                        w[k] = recolour(w[k], target, cache)
                i += n
    assert i == len(w), "pack length mismatch"
    return w


def main(argv):
    if not argv:
        sys.exit(__doc__)
    app, themes = argv[0], argv[1:] or list(THEMES)
    src = NATIVE / "plugin" / f"{app}_screen.pak"
    data = src.read_bytes()
    words = struct.unpack(f"<{len(data) // 4}I", data)
    for theme in themes:
        out = theme_pack(words, THEMES[theme], KEEP.get(app, ()))
        path = src.with_name(f"{app}_screen_{theme}.pak")
        path.write_bytes(struct.pack(f"<{len(out)}I", *out))
        print(path.name, len(data), "bytes")


if __name__ == "__main__":
    main(sys.argv[1:])
