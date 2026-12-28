"""The parts of the picture zips no other generator can make on a fresh checkout (ID6_apps fork, 2026-12-28).

plugin/*_ALL_Images.zip are not in the repository. tools/make_mlaunch_art.py and tools/make_mstrobe_fullscreen.py only
edit a zip that is already there, so both stopped with "No such file or directory". This writes a starting zip for
each, only when it is missing:

  MLaunch   an empty zip (make_mlaunch_art.py keeps nothing of the old one and writes every picture itself)
  MStrobe   the M240i's car picture, lamp layers, blank and hint taken back out of plugin/MStrobe_screen.pak (which is
            in the repository) at the iDrive page's size, and its five buttons (57620-57624) drawn as full-screen tiles.
            The iDrive page names these pictures but shows only the plain picture, so they are never seen.

Do not run make_mstrobe_fullscreen.py on this MStrobe zip: its car picture already has the full-screen colours and
size steps applied, and the pack in the repository is the good one. Add the plain picture with its plain_picture().

With --finish, after make_bars.py, make_drive_apps.py and make_mboost_art.py:

  MBoost    without the pictures of make_bars.py's old layout, which nothing names (they took the zip over the 950 KB
            limit of tools/png_small.py), and with the blank 58400 that layout used to bring along
  MHDLive   what make_mhd_fullscreen.py's add_plain_picture() does; that program starts from a zip in private/, which
            is not published

Usage (from m-apps/): python tools/make_base_images.py [--finish]"""
import io
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_mapps  # noqa: E402
import make_mstrobe_fullscreen as strobe  # noqa: E402
import plain_page  # noqa: E402
import png_small  # noqa: E402
import stage_payload  # noqa: E402

PLUGIN = Path(__file__).resolve().parents[1] / "plugin"
CAR_IMAGES = range(57600, 57617)
BUTTON_IMAGE0, BLANK, HINT = 57620, 57625, 57626
HINT_SIZE = (320, 24)
MHD_BACKGROUND = 0x08090B   # BACKGROUND in tools/make_mhd_fullscreen.py


def unpacked(picture, size):
    """A pack picture (cropped, premultiplied) back on its whole canvas."""
    ox, oy, cropped = picture
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    if cropped is not None:
        canvas.paste(cropped.convert("RGBA"), (ox, oy))
    return canvas


def mstrobe_images():
    packed = make_mapps.read_pack(PLUGIN / "MStrobe_screen.pak")["images"]
    page = strobe.CAR_PAGE[2:]
    out = {i: unpacked(packed[i], (strobe.CAR_W, strobe.CAR_H)).resize(page, Image.LANCZOS) for i in CAR_IMAGES}
    names = [strobe.pattern_names()[b].upper() for b in strobe.DEFAULT_BUTTONS] + ["STOP"]
    for n, name in enumerate(names):
        tile = strobe.tile_bg(strobe.TILE_W, strobe.TILE_H)
        tile.alpha_composite(strobe.fit_label(strobe.TILE_W, strobe.TILE_H, name, 24))
        out[BUTTON_IMAGE0 + n] = tile
    out[BLANK] = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    out[HINT] = unpacked(packed[HINT], HINT_SIZE)
    return out


def write(app, images):
    path = PLUGIN / f"{app}_ALL_Images.zip"
    if path.exists():
        print(f"{path.name}: already there, left alone")
        return
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for key in sorted(images):
            out.writestr(zipfile.ZipInfo(f"{key}.png"), png_small.small_png(images[key]), zipfile.ZIP_DEFLATED)
    print(f"{path.name}: {len(images)} pictures")


def rewrite(app, change):
    """The app's zip with its {name: PNG bytes} passed through change()."""
    path = PLUGIN / f"{app}_ALL_Images.zip"
    with zipfile.ZipFile(path) as old:
        pictures = change({name: old.read(name) for name in old.namelist()})
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for name in sorted(pictures):
            out.writestr(zipfile.ZipInfo(name), pictures[name], zipfile.ZIP_DEFLATED)
    print(f"{path.name}: {len(pictures)} pictures, {png_small.check_size(path) // 1024} KB")


def finish_mboost(pictures):
    named = {f"{i}.png" for i in stage_payload.RUNTIME_IMAGES["MBoost"]}
    for layout in (PLUGIN / "MBoost.xml", plain_page.layout_path("MBoost")):
        named |= {f"{i}.png" for i in re.findall(r'imageId="(\d+)"', layout.read_text(encoding="utf-8"))}
    pictures.setdefault("58400.png", png_small.small_png(Image.new("RGBA", (1, 1), (0, 0, 0, 0))))
    return {name: data for name, data in pictures.items() if name in named}


def finish_mhdlive(pictures):
    for strip in range(56007, 56011):   # no iDrive page shows these any more
        pictures[f"{strip}.png"] = png_small.small_png(Image.open(io.BytesIO(pictures[f"{strip}.png"])))
    plain = io.BytesIO()
    plain_page.picture("MHDLive", None, MHD_BACKGROUND).convert("RGB").save(plain, "PNG", optimize=True)
    pictures[f"{plain_page.IMAGE_ID}.png"] = plain.getvalue()
    return pictures


if __name__ == "__main__":
    if "--finish" in sys.argv[1:]:
        rewrite("MBoost", finish_mboost)
        rewrite("MHDLive", finish_mhdlive)
        raise SystemExit
    write("MLaunch", {})
    write("MStrobe", mstrobe_images())
