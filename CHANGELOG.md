# Change notes

## M apps (TheoneLT83 fork)

- Adds CalgonDD's Custom ID6 Apps in `source/m-apps`: MBoost, MShift, MHDLive, MCodes, MService, MStrobe, MTemps, MLaunch, MApps, MTools, Airplay, BM3, MGFlasher, MHybrid and SaveDiag, from commit `fc06b6f`, the last MIT revision. Later revisions are PolyForm Strict and are not used.
- BM3 gets the fork's Bootmod3 Suite fix: the `rom-profile.txt` ROM pick and the address family probe for a security-locked DME.
- Its `build.sh` gets the QNX 6.5 flags; its host tests build with current gcc/glibc.
- The M apps need a QNX build before the Assistant can install them.

## v0.8.1 (TheoneLT83 fork)

- Merges iDriveDeck v0.8.1: HUD-Deck withdrawn after reported head-unit restart loops in v0.8.0, the bootloop recovery utility in the desktop installer, CarPlayDeck on the standard HUD-only integration.
- Upstream code up to v0.8.1 stays MIT. Upstream's new LICENSE.md reserves reuse, modification and redistribution of iDriveDeck code published after that revision, so later upstream changes are not merged without the authors' written permission.

## v0.8.1

- Restores the v0.8.0 themes and individually selectable menus while withdrawing HUD-Deck.
- Replacing installed menus retires HUD-Deck from the withdrawn release.
- CarPlayDeck uses the standard NBT Evo HUD-only integration and restores startup recovery for interrupted starts. Directions are enabled from the menu after installation.
- Fixes the EntryNav2 CarPlay bridge dependency on older glibc systems.
- Includes the recovery operation for affected NBT Evo head units.

## v0.8.0 (TheoneLT83 fork)

- Merges iDriveDeck v0.7.21, v0.7.22 and v0.8.0 (selectable menus, themes, HUD-Deck, CarPlayDeck, BMW Car Data Service telemetry, DSC_10 xDrive readback).
- Keeps the fork's fixes: Bootmod3 Suite on security-locked DMEs and `rom-profile.txt` (#136), MOST reply ECU matching, full connection-list search and the stop/free race fix, and the gcc 4.4.2 build flags.
- xDrive Control keeps the no-ENET fallback to the gateway on the head unit's internal network. Upstream moved the worker onto the shared `diag_link` layer, so the fallback is now the opt-in `internal_gateway` field of `diag_link_cfg`, set only by xDrive.
- HUD-Deck's own MOST copy gets the same MOST fixes.
- The full-screen build now uses the standard sources (upstream de-duplication), which already carry the fork's diagnostics fixes.
- Prebuilt `packages/*.zip` are still the fork's v0.7.22 builds; v0.8.0 apps need a QNX rebuild.

## v0.7.22 (TheoneLT83 fork)

- xDrive Control without an ENET cable (experimental): when the configured gateway (`gateway-ip.txt`, or `auto`) does not answer, the worker tries the gateway on the head unit's internal network 160.48.199.0/24. The Toyota Supra (J29) build reaches its gateway at 160.48.199.16 this way. All 254 addresses are tried at once for up to 1.5 s. A found address is saved in `/var/opt/hmi/data/ID5/gateway-internal.txt` and tried first next time; delete that file to search again. Only xDrive uses this; the other apps keep their MOST fallback. Not yet confirmed on an F36.

## v0.7.21 (TheoneLT83 fork)

- Merges iDriveDeck v0.7.19 and v0.7.20.
- MOST diagnostics: a tunnel reply naming another ECU no longer answers the current request, the connection and registry lists are searched in full, and the per-message hex dump runs only with info logging. The full-screen apps' worker copy gets the same fixes.
- Bootmod3 Suite on security-locked DMEs (#136): when the ROM marker is refused, the worker reads back the map slot and burble switch of each of the six address families (one byte each, nothing written) and uses the one family that answers in range; with none or two it stops and asks for a ROM choice. This is meant to identify R1C900001 (F36 440i) automatically.
- Bootmod3 Suite reads `rom-profile.txt` from its own folder first, so the full-screen `ID6FullBootmod3Suite` install honours it (before, only `Bootmod3Suite/` was read). The iDrive7 Assistant's ROM picker writes this file.
- Bootmod3 Suite plugin: the worker starts on a thread of its own, so the iDrive thread never waits in `spawn()`; a worker still running after 15 s is stopped; after a failed identification the menu no longer probes again on every visit (a button press still does).
- HUD Gauges source removed, as upstream retired it (#137).
- All packages rebuilt with QNX SDP 6.5 on Windows (build scripts accept qcc 4.4.2). Not yet run on a car.

## v0.8.0

- Adds individually selectable menus and optional App Updates and CarPlayDeck.
- Adds Default, CarPlay Style, Frutiger and HUD Minimal themes, with selectable CarPlay Style backgrounds.
- Uses the factory OnOff application reset for iDrive Appearance and CarPlayDeck.
- Adds full-screen HUD-Deck with Tach1, a configurable shift light, rev range, and red light and speed camera alerts with 124 selectable countries.
- Updates HUD-Deck controller navigation and keeps a single HUD renderer active.
- Expands CarPlayDeck support for compatible MOST and Ethernet clusters, HUDs, and optical EntryNav2 HUDs.

## v0.7.22

- Adds BMW Car Data Service as a third telemetry source for the full-screen NBT Evo gauges alongside Ethernet diagnostics and automatic MOST fallback.
- BoostDeck, WarmDeck, ShiftDeck, LaunchDeck, SportDeck and HybridDeck can show supported iDrive-published readings when diagnostics are unavailable.
- Adds xDrive status readback for DSC_10 paired with LMV 0F1480.

## v0.7.21

- NBT Evo installs use the full-screen apps by default.
- EntryNav2 artwork fits the native display area using the detected screen resolution.
- EntryNav2 dashboard gauges can use BMW Car Data Service when diagnostic values are missing.
- The NBT Evo App Updates menu can add full-screen menus from a matching signed USB package after the initial desktop installation.
- Automatic diagnostics retry MOST after Ethernet failures.
- Retains CarPlayDeck for factory CarPlay navigation in HUD.

## v0.7.20

- BEAMer and Road Jet use a speed cutoff of 8 km/h (about 5 mph). Either app pauses or stops if speed exceeds the cutoff or the reading is lost.
- Bootmod3 and the standalone exhaust flap worker use their respective captured S55 fallback requests after a matching format rejection.
- WarmDeck counts the time spent waiting for a diagnostic reply against sample freshness.
- MOST diagnostics keep the DSI client alive until an in-progress stop call returns.

## v0.7.20

- Adds iDrive Appearance with snow, rain, separate factory and app palettes, and a restart control.
- Adds SportDeck and DPFDeck as optional NBT Evo apps.
- Adds CarPlayDeck for factory CarPlay navigation in HUD.
- Refreshes full-screen layouts and EntryNav2 support.

## v0.7.19

- Recovers from empty managed plugin folders left behind after a reset.
- Adds an 800 × 480 EntryNav2 layout for 6.5-inch displays.
- Adds the captured GS7D36SG transmission temperature source to BoostDeck and WarmDeck.
- Fixes LaunchDeck record reads after I/O errors and BoostDeck telemetry parsing across numeric locales.
- Accepts explicitly addressed, on-link EntryNav2 and NBT Evo SSH peers at the edge of the ENET subnet. Updates the Trio Collector to accept explicitly addressed private on-link subnets.
- Publishes the standard, full-screen and EntryNav2 source together.

## v0.7.18

- Renames the project to **iDriveDeck**.
- Adds 12 native EntryNav2 menus to the desktop installer under **EntryNav2**.
- Adds independent full-screen NBT Evo ID6 apps under **My Vehicle**, with layouts for five panel sizes from 800 × 480 to 1920 × 720.
- Gives MHD+ Suite, Bootmod3 Suite, and MG Flasher a shared full-screen design with their own logos and controls.
- Displays ShiftDeck RPM in 10 RPM steps and adds shift-light targets from 6,000 to 8,000 RPM.
- Backs up and replaces previously installed managed menus. Retires HUD Gauges from the installer.
- Adds **ID6 App Updates** to the full-screen bundle for future signed USB updates.

## v0.7.6

- Adds MG Flasher live controls and HybridDeck for plug-in hybrid telemetry, including battery health where reported.
- BoostDeck gets larger circular gauges, radio-button settings, gasoline rail-pressure fallback, and improved handling of unavailable signals and an occupied HUD sharing port.
- Bootmod3 detects supported ROMs automatically. Exhaust flap and Active Sound work independently of the ROM lookup.
- The installer qualifies firmware variants by two matching framework hashes and reads firmware from Jacinto first on split-node head units.
- Engine Fault Codes gains a wider code column and a read-only diagnostic trace.

- **v0.7.5** adds T24081I as an exact-hash alias of Y24073J. The Windows and macOS installers offer opt-in [CarPlay Advanced HUD by @st1ng](https://github.com/st1ng/nbtevo-carplay-advanced).

- **v0.7.5-rc9** labels the ethanol gauge tile `E%`.

- **v0.7.5-rc8** shortens BoostDeck tile captions to fit the bars and dials, with abbreviated captions for the narrow gauge.

- **v0.7.5-rc7** LaunchDeck uses a dedicated telemetry port so its menu can coexist with BoostDeck.

- **v0.7.5-rc6** adopts the standalone QNX worker and RHMI plugin layout from [Andreas Boehm’s PR #109](https://github.com/inotbarnacle/ID6_apps_prerelease/pull/109).

- **v0.7.5-rc5** uses the measured engine-running Park response for DSC_25 with LMV 0F1480. [zelnkup’s PR #114](https://github.com/inotbarnacle/ID6_apps_prerelease/pull/114)

- **v0.7.5-rc4** narrows the BoostDeck low-oil-pressure alert choices to 5–25 psi. Earlier saved thresholds above 25 psi load as 25 psi.

- **v0.7.5-rc3** adds WarmDeck to the native packages and desktop installer. It shows warm-up progress for engine oil, coolant, and transmission fluid from existing read-only diagnostics.
- **xDrive documentation** records FreZZZeR's factory SGBD cross-check and zelnkup's follow-up drive observations for DSC_25.

- **v0.7.5-rc2 BoostDeck** adds saved unit combinations, circular dials, and configurable coolant, oil temperature, and low oil pressure alerts with a soft chime option. Choice lists close after selection and show the saved value on the settings page. The compact dial artwork follows [lucasaviao’s image-size findings](https://github.com/inotbarnacle/ID6_apps_prerelease/issues/55#issuecomment-6975682884).
- **Engine Fault Codes** waits for a clear response, verifies fault memory in the active session, and reports when the ECU acknowledges the clear but codes remain. A possibly delivered clear is not retransmitted.

- **Desktop installer v0.7.5-rc1** reuses one logical layout on 8:3 displays and stages compact layouts on narrower panels, based on Andreas Boehm’s measurements. It adds W20204I and recognises the submitted J16383I and O18184I capture-only profiles.
- **HUD Gauges** starts on demand per iDrive session, shares dashboard telemetry, and yields to native projection add-ons and dashboards using the MOST diagnostic tunnel. Its reference HUD handles still require compatible cluster hardware.

- **Engine Fault Codes and MHD+ Suite** wait up to three seconds for another app to release diagnostics. MHD+ sends the requested map command once after acquiring the gateway.
- **HUD Gauges** polls after a 30 ms gap between reads and checks for redraws every 5 ms.
- **Desktop installers v0.7.4 beta** add exact framework matches for M17345I, R19101I, S19221I, and T23235J.

- **BoostDeck** has nine configurable gauge positions in the original layout and separate saved gasoline and diesel layouts. New choices include OBD oil temperature, control module voltage, RPM, load, air flow, and fuel rate.
- **LaunchDeck** adds 0–60 and 60–130 mph plus 0–100 and 100–200 km/h timing with three saved results per mode.
- **MHD+ Suite** shows the last map and Max Cooling settings acknowledged by the DME.
- **xDrive Control** incorporates the DSC_25/LMV 0F1480 profile with engine-running, Park, and zero-speed checks.
- **Diagnostic gateway** lookup supports a shared address and link-local HSFZ discovery. Bootmod3 and HUD Gauges report more specific compatibility failures.

- **Desktop installers v0.7.3 beta** add eleven firmware and framework profiles and manual firmware and display selection when automatic detection cannot read them.
- **BoostDeck** saves color and units across iDrive restarts. **ShiftDeck** saves units and shift-light RPM.

- **MOST fallback** covers Bootmod3 map switching, Exhaust Flap and Active Sound, plus the dedicated Exhaust Flap submenu in MHD+ Suite. Bootmod3 burble presets and xDrive still require HSFZ.
- **Desktop installers v0.7.1 beta** embed both rebuilt workers.

- **BoostDeck** has faster gauge updates, a new layout, an Active Ethanol gauge, and metric measurements under OPTIONS.
- **ShiftDeck** performance improvements.
- **MHD+ Suite** groups map switching, exhaust flap control, and Max Cooling. The new Max Cooling tiles show the last request accepted by the DME.
- **Bootmod3 Suite** adds a new control menu for compatible CustomROM tunes. Beta.
- **xDrive Control** adds an xDelete-style menu for temporary rear-wheel drive on supported DSC variants.
- **Engine Fault Codes** reads engine codes and shows their descriptions when available. It can read codes even when the DME refuses to clear them.
- **HUD Gauges** adds a curved windshield tachometer and numeric boost in PSI, with a persistent on/off checkbox. The packaged build targets the reference 340i with its factory HUD.
- **Dashboard diagnostics** uses the MOST fallback from PR #9 in the packaged workers. A per-app gateway address can be set in gateway-ip.txt.
- **Exhaust Flap** moves under MHD+ Suite → Options, alongside Max Cooling.
- **Desktop installers** add a read-only compatibility check and recognize matching N18092I and P18362I framework captures.
- **xDrive Control** distinguishes missing DSC replies, negative replies, and detected DSC indices outside the write allowlist.
