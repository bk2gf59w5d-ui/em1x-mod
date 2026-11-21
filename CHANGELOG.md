# Changelog

## v1.0.0 — 2026-11-21

- Initial public release.
- Video limit patch: `_get_limits` 1740 s → `0x70707070` s (ported from the camera-tested
  E-M1 II v3.6 community mod).
- Focus-stacking whitelist patch: `C9 04` → `CB CB` at `0x68BEB2` (experimental, not
  verified on E-M1X hardware).
- Added `verify_bin.py` for checksum / patch verification without unpacking.
