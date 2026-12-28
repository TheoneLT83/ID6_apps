# M apps (CalgonDD Custom ID6 Apps, MIT version)

The native NBT Evo ID6 apps from [CalgonDD/Custom-ID6-Apps](https://github.com/CalgonDD/Custom-ID6-Apps) at
commit `fc06b6f` (2026-12-21). That is the last revision published under the MIT licence: from v2.1.0
(commit `453382b`) the project uses PolyForm Strict with extra terms, so nothing published after `fc06b6f` is
included here, copied or rewritten. The MIT notice is in [LICENSE](LICENSE). Third-party notices are in
[third-party](third-party).

Apps: MBoost, MShift, MHDLive, MCodes, MService, MStrobe, MTemps, MLaunch, MApps, MTools, Airplay, BM3,
MGFlasher, MHybrid and SaveDiag. Their iDrive connectors and plugin folders differ from iDriveDeck's, and both
sets share the diagnostic lease on port 42861, so they can be installed next to the iDriveDeck apps.

Not included: CalgonDD's Windows/Android installer (the iDrive7 Assistant installs these apps), and the apps that
only exist in his licensed versions (MxDrive, DPF, Drive, Tyres). xDrive control stays iDriveDeck's xDrive
Control in [../native](../native), with the fork's no-ENET internal gateway fallback.

## Changes in this fork

- BM3: `rom-profile.txt` (next to `bm3-qnx`, else `/var/opt/hmi/data/ID5/Plugins/BM3/`) names the CustomROM
  and wins over the marker's row. A marker refused with NRC 33 (security access denied) counts as bootmod3 with
  that ROM, or with the one address family whose map slot (0-3) and burble switch (0/1) read back in range.
  A marker that is simply absent is never guessed. Reads only until the user changes a map or burbles.
- `build.sh`: the QNX 6.5 SDP flags (`-mno-unaligned-access` only when the compiler knows it, `-D_QNX_SOURCE`,
  `stddef.h` first).
- Host tests build with gcc 13 / glibc 2.39 (`signal.h` before the `kill` stubs, an unused `system()` result),
  and the MService fake car shuts its listening socket down so Linux ends a pending `accept()`.

## Building

On a PC with the QNX 6.5 SDP and the head unit's `libAppFramework.A.so` and `libCoreFramework.A.so` in
`frameworks/` (or `NBTEVO_FRAMEWORKS_DIR`):

```bash
./build.sh
```

The picture zips (`plugin/*_ALL_Images.zip`) are not in the repository. `tools/make_base_images.py` makes the two that
no other generator can start (MLaunch, MStrobe); with `--finish` it completes MBoost's and MHDLive's after
`make_bars.py`, `make_drive_apps.py` and `make_mboost_art.py`. The generators also rewrite tracked XML, packs and
headers: restore those with git, then run `tools/make_accent_maps.py` last.

Host tests (Linux, gcc, Python 3): `make test`. Use a Pillow
without Raqm text layout (as on Windows), or the pictures' text differs by a pixel from the packs. `tests/test_mshift_screen.py` needs the Arial Narrow Bold font.
