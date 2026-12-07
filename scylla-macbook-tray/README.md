# Scylla tray for the 14-inch MacBook Pro

![Preview](preview.png)

A desk tray for a Bastard Keyboards Scylla MK2. It covers the front 75 mm of an open 14-inch MacBook Pro
(Nov 2023) and extends 90 mm in front, resting on silicone buttons. It clears the trackpad by 3.75 mm.
Lift it off to close the lid.

## Print

PETG, 20% infill, no supports. Sized for a 270 x 270 mm bed (Snapmaker U1).

| File | Orientation | Sliced estimate |
|---|---|---|
| `print/test-strip.stl` | Flat | 47 g, 3 h |
| `print/tray.stl` | Upright on its front edge, 45 degrees across the bed, as loaded | 283 g, 19 h |

Print the test strip first: it should sit level with every button touching. For the tray, center it, skip
auto-arrange and auto-orient, use a 3 mm outer brim and turn off the skirt.

Needs 21 square silicone buttons, 12.5 x 12.5 x 6.5 mm: 8 palm rest, 4 lip, 9 desk.

## Change it

Open `scylla_tray.scad` in OpenSCAD, edit the measurements at the top (or in the Customizer), and set `part`
to `tray` or `test-strip` before exporting. From a terminal:

```sh
openscad -D 'part="tray"' -o print/tray.stl scylla_tray.scad
openscad -D 'part="test-strip"' -o print/test-strip.stl scylla_tray.scad
```
