# E-M1X QLUT048 + 3:2 XPan

This release adds the camera-confirmed QLUT updates and a hidden XPan mapping
for the still-image 3:2 selection.

## Camera-confirmed operation

- Assign the **`Q-LUT`** function to a custom button.
- A short press turns Quasi LUT on or off.
- Hold the button and turn a dial to select Q1-Q8.
- The selected Q1-Q8 label appears in the lower-left shooting HUD, above the
  current Picture Mode.
- Q1-Q8 produce distinct output in Vivid, Nature, Muted and Portrait.
- Q4 and Q7 provide grayscale output in the supplied QLU bank.

## Included changes

- QLUT state persistence for E-M1X.
- Previous-generation film-grain engine and ISP hooks.
- Existing Stage13 six-LOOK pipeline.
- 3:2 menu alias to hidden XPan aspect ID8.
- 65:24 live-view box, output geometry, VSC ratio and five-row AF table.

The QLUT base patch manifest is unchanged from the prior QLUT generation.
The new functionality comes from the persistence and grain add-ons.

## QLU bank

Copy both files to the SD-card root:

```text
QLU40.BIN
QLU41.BIN
```

The supplied bank does not contain grain fields, so grain remains Off until a
bank exported with grain settings is used.

## Generate

First generate the frozen Stage13 image from official E-M1X v2.4:

```powershell
python scripts\make_stage13.py --download out\E1349999.BIN
```

Then apply this patch:

```powershell
python scripts\apply_qlut048_3to2_xpan.py out\E1349999.BIN out\E1349999_QLUT048.BIN
```

Expected source and output:

```text
Stage13 SHA-256:
1AA9812CC8D041EBEE0106E48C37BEF7F42582FA1E1CD319D86449F18218B96E

QLUT048 + 3:2 XPan SHA-256:
C006AF97C73B65023ABF5F1E00870C9D9A32CA51BA32B197ACA2A6556ED4BE00
```

## Limits

- The current QLU bank enables profiles only for modes
  `[1,2,3,4,5,8,10]`; Stage13 Custom is not included.
- Grain requires a QLU bank containing grain fields.
- The 3:2 XPan geometry should still be checked on the user's camera for
  live-view framing, JPEG dimensions and AF coverage.
- This release does not redistribute official or complete modified firmware.

