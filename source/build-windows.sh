#!/bin/sh
# Build every ID6 app on Windows with QNX SDP 6.5 (C:\QNX650), in Git Bash:
#   sh source/build-windows.sh
# - the iDriveDeck apps (source/native)         -> source/native/out
# - the Custom ID6 Apps (source/custom/native)  -> source/custom/native/out
#
# No car is needed: plugins link against link-only stand-ins of libAppFramework.A.so / libCoreFramework.A.so
# made by tools/make_framework_stubs.py (they only give the plugins their DT_NEEDED entries; iDrive supplies the
# real libraries). Set NBTEVO_FRAMEWORKS_DIR to the car's own pair to link against those instead.
# MStrobe is built with MSTROBE_GATES=1: Park and zero speed are checked before and during every pattern.
set -eu
src="$(cd "$(dirname "$0")" && pwd)"
export QNX_HOST="${QNX_HOST:-C:/QNX650/host/win32/x86}"
export QNX_TARGET="${QNX_TARGET:-C:/QNX650/target/qnx6}"
export PATH="/c/QNX650/host/win32/x86/usr/bin:$PATH"
py="${PYTHON:-py -3}"

stub="$src/build/framework-stubs"
if test -z "${NBTEVO_FRAMEWORKS_DIR:-}"; then
    $py -I "$src/tools/make_framework_stubs.py" "$stub"
    for lib in libAppFramework.A libCoreFramework.A; do
        qcc -V4.4.2,gcc_ntoarmv7le -shared -fPIC -Wl,-soname,$lib.so "$stub/$lib.c" -o "$stub/$lib.so"
    done
    export NBTEVO_FRAMEWORKS_DIR="$stub"
fi
echo "frameworks: $NBTEVO_FRAMEWORKS_DIR"

echo "=== iDriveDeck apps ==="
sh "$src/native/build.sh"

echo "=== Custom ID6 Apps ==="
MSTROBE_GATES=1 sh "$src/custom/native/build.sh"

echo "=== MTools ==="
m="$src/custom/native/mtools"
out="$src/custom/native/out"
C="-V4.4.2,gcc_ntoarmv7le -Wc,-std=gnu99 -Wall -Wextra -Werror -O2 -I$m/include -I$m/src -I$src/custom/native/src"
qcc $C "$m/src/snow.c" -lm -lsocket -o "$out/mtools-snow-qnx"
qcc $C "$m/src/picture_tool.c" -lz -o "$out/mtools-picture-qnx"
qcc -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -fno-exceptions -fPIC -shared \
    -I"$m/include" -I"$m/src" -I"$src/custom/native/src" "$m/src/mtools_plugin.cpp" \
    "$NBTEVO_FRAMEWORKS_DIR/libAppFramework.A.so" "$NBTEVO_FRAMEWORKS_DIR/libCoreFramework.A.so" \
    -Wl,--allow-shlib-undefined -Wl,-soname,libMTools.so -o "$out/libMTools.so"
echo "done"
