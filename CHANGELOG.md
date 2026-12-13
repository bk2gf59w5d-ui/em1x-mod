# Changelog

## Unreleased

- Documented the E-M1X SD-card recovery/update sequence using a camera-formatted
  sub-32 GB card, `DCOLYMP/E1349999.BIN`, slot 1, AEL/AFL and battery insertion.

## v2.3.0 — 2026-12-13

- Added a Stage13 → QLUT048 + 3:2 XPan differential patch.
- Added E-M1X QLUT state persistence and previous-generation grain patches.
- Added a custom-button workflow: short press toggles QLUT; hold + dial selects
  Q1-Q8.
- Documented the lower-left shooting HUD slot label above Picture Mode.
- Added a hidden ID8 XPan mapping for the 3:2 menu selection.

## v2.1.0 — 2026-12-02

- Added a local Stage13 firmware generator.
- The Release package contains no complete camera firmware.
- The builder downloads or accepts an official E-M1X v2.4 image, verifies its
  SHA-256, applies a digest-anchored 793-byte patch manifest, recomputes all
  container checksums and verifies the final Stage13 SHA-256.
- Added `build-stage13.cmd` and `build-stage13.ps1` entry points.

## v2.0.0 — 2026-12-02

- Published the Stage13 firmware research record and fingerprints.
- Based on the official E-M1X v2.4 firmware; no complete firmware binary is
  redistributed.
- Includes six custom LOOKs: Astia, Portra 400, Classic Neg, Eterna, Polaroid
  and Cross Proc.
- Includes the video 29:59 limit patch.
- Includes the focus-stacking lens-whitelist patch.
- Re-verified all 8 firmware container blocks.
- Documented that internal 4:2:2 10-bit recording is not available on E-M1X.

## v1.0.0 — 2026-11-21

- Initial public release.
- Video limit patch: `_get_limits` 1740 s → `0x70707070` s (ported from the camera-tested
  E-M1 II v3.6 community mod).
- Focus-stacking whitelist patch: `C9 04` → `CB CB` at `0x68BEB2` (experimental, not
  verified on E-M1X hardware).
- Added `verify_bin.py` for checksum / patch verification without unpacking.
