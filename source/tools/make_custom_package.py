"""Build packages/custom-apps.zip: the Custom ID6 Apps (CalgonDD/Custom-ID6-Apps, MIT, vendored in source/custom).

usage: make_custom_package.py <release payload dir> <out zip>

Binaries come from this repo's QNX build (sh source/build-windows.sh -> source/custom/native/out), except:
  * MCodes/libMCodes.so      - the release build (it carries the full DME fault titles, not in the public source)
  * Airplay/airplay-receiver-qnx - the release build (UxPlay, GPL-3; source in source/custom/third-party)
Plugin resources (XML, manifest, texts, images, *_screen.pak) are the release's own files, as tested on the car.
MStrobe is our MSTROBE_GATES=1 build: Park and zero speed are checked before and during every pattern.
MShift carries colour themes in MShift/themes/ (tools/make_theme_pack.py); the installer copies the chosen one over
MShift_screen.pak.
"""
import hashlib
import os
import sys
import zipfile

payload, out_zip = sys.argv[1:3]
here = os.path.dirname(os.path.abspath(__file__))
custom = os.path.join(here, "..", "custom")
built = os.path.join(custom, "native", "out")
plugin = os.path.join(custom, "native", "plugin")
FROM_RELEASE = {"MCodes/libMCodes.so", "Airplay/airplay-receiver-qnx"}
RESOURCE = (".xml", ".manifest", ".zip", ".pak")
DATE = (2026, 12, 3, 0, 0, 0)

files = {}
for app in sorted(os.listdir(payload)):
    for name in sorted(os.listdir(os.path.join(payload, app))):
        rel = f"{app}/{name}"
        src = os.path.join(payload, app, name)
        if rel not in FROM_RELEASE and not name.endswith(RESOURCE):
            src = os.path.join(built, name)          # our QNX build
        files[rel] = (open(src, "rb").read(), not name.endswith(RESOURCE))
for theme in ("blue", "green", "purple", "teal"):
    files[f"MShift/themes/MShift_screen_{theme}.pak"] = (
        open(os.path.join(plugin, f"MShift_screen_{theme}.pak"), "rb").read(), False)
for name in ("LICENSE", "README.md"):
    files[f"custom/{name}"] = (open(os.path.join(custom, name), "rb").read(), False)
tp = os.path.join(custom, "third-party")
for name in sorted(os.listdir(tp)):
    files[f"custom/third-party/{name}"] = (open(os.path.join(tp, name), "rb").read(), False)
sums = "".join(f"{hashlib.sha256(d).hexdigest()}  {n}\n" for n, (d, _) in sorted(files.items()))
files["SHA256SUMS"] = (sums.encode(), False)
with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for name, (data, exe) in files.items():
        zi = zipfile.ZipInfo(name, DATE)
        zi.create_system = 3
        zi.external_attr = (0o100755 if exe else 0o100644) << 16
        zi.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(zi, data)
print(out_zip, len(files), "files")
