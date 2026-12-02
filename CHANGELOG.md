# Changelog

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
