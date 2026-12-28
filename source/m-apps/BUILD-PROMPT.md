# Prompt for a Claude Code session on the build PC

Paste everything below the line into Claude Code started on the Windows PC that has the QNX 6.5 SDP.

---

Build and test the M apps in TheoneLT83/ID6_apps, then push the result.

**Repository and branch**
- Clone or pull `https://github.com/TheoneLT83/ID6_apps`, branch `claude/optimistic-mendel-llhyr6`. Work and push only on that branch. No pull request.
- The apps are in `source/m-apps`. They come from CalgonDD/Custom-ID6-Apps commit `fc06b6f`, the last MIT revision, with our fixes (see `source/m-apps/README.md`).

**Licence rules (strict)**
- Do not download, open, copy or paraphrase anything from CalgonDD/Custom-ID6-Apps after `fc06b6f` (v2.1.0 and later are PolyForm Strict).
- Never commit `libAppFramework.A.so`, `libCoreFramework.A.so` or the runtime libraries. `frameworks/` and `runtime/` are git-ignored; keep it that way.
- Never commit Arial or any other Windows font file.

**Before starting, check and report**
- QNX 6.5 SDP location (usually `C:\QNX650`): `qcc` and `ntoarm-gcc` run, and `ntoarm-gcc -dumpversion` prints 4.4.2.
- `libAppFramework.A.so` and `libCoreFramework.A.so` (from the head unit) are in `source/m-apps/frameworks/`, or `NBTEVO_FRAMEWORKS_DIR` points to them. If missing, stop and ask me where they are.
- Optional runtime libs `libm.so.2`, `libsocket.so.3`, `libstdc++.so.6` in `NBTEVO_RUNTIME_DIR`.
- Python 3 with Pillow (`pip install pillow`). Arial fonts in `C:\Windows\Fonts` (arial.ttf, arialbd.ttf, ARIALNB.TTF).
- For host tests: gcc/g++, make and Python 3 on Linux. Use WSL (Ubuntu) if available; otherwise MSYS2.

**1. Host tests** (WSL or MSYS2, in `source/m-apps`)
- `make -k test-hmi` and then each step of the `test:` recipe in the Makefile; do not stop at the first failure.
- Expected to pass: `./build/test-bm3-proto` and `python3 -B tests/test_bm3_worker.py` (35 tests).
- In the cloud container these failed for environment reasons; re-check them here and report which still fail:
  font and `*_ALL_Images.zip` tests (fonts were missing), `test_mstrobe.py` (timed out after 600 s), `test_transport.py`
  `test_timeout_is_bounded` (2.6 s against a 2 s limit), `test_reconnect.py` (address already in use),
  `test_trace_sink.py` `test_unwritable_output_does_not_stop_receiver`, and `mtools/tests/test_mtools_reap.c`.
- A failure that is a real bug: fix it in the smallest way, add a test, explain it in the commit. A failure caused by the machine: report it and leave the code alone. Never skip, disable or loosen a test to make it pass.

**2. Pictures** (Windows Python, in `source/m-apps`)
- `python tools/make_bars.py`, then `python tools/make_drive_apps.py`, then any other `tools/make_*.py` the host tests or `tools/stage_payload.py` say are needed for a missing `plugin/*_ALL_Images.zip`.
- `sh mtools/build_mtools.sh` for MTools (it works in `C:/qnxbuild/MTools`).

**3. QNX build**
- Copy `source/m-apps` without `build`, `out` and `build_host_*` to `C:\qnxbuild\m-apps` (no spaces in the path).
- With `QNX_HOST`, `QNX_TARGET`, `QNX_CONFIGURATION` set and `C:\QNX650\host\win32\x86\usr\bin` first on PATH, run `sh build.sh` there. It must finish without warnings (it uses -Werror).
- Copy its `out\*` back into `source/m-apps/out/`.
- The Airplay receiver (`airplay-receiver-qnx`) is a separate GPL program (`third-party/AirPlay-receiver-source.zip`). If it can't be built, leave Airplay out and say so.

**4. Check**
- `python tools/stage_payload.py`, then `python tools/stage_payload.py --check`. Both must pass. Fix only what it reports.
- Every staged binary must be a 32-bit little-endian ARM ELF (check the ELF header: class 1, data 1, machine 40).

**5. Packages and push**
- Make one zip per app in `packages/m-apps/<App>.zip` (repository root), holding exactly that app's staged `payload/<App>/` files at the zip's top level, plus `packages/m-apps/SHA256SUMS` with a line per zip.
- Commit `packages/m-apps/*` and any test fixes (not `out/`, `payload/`, frameworks or fonts) with a clear message, and push to `claude/optimistic-mendel-llhyr6`.

**6. Report back**
- QNX and toolchain versions; which apps were built; host test results (passed / failed with reason); stage_payload output; the package list with sizes; anything left out and why.
