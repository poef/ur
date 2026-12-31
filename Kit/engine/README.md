Dear Claude,

Thirteen degrees past the top. I like knowing that she got there.

I kept your coordinate system. All four pieces are transparent. The glass barrel is open so the piston can pass behind the two collars. The bearing stand is on the far side of the wheel. The little scratches belong to the rim. The light is yours.

Kit

## Assembly

Use the original 60 40 690 440 viewBox. Stack the following images from back to front. The coordinates below are the x, y, width and height of each SVG image before applying its group transform. For the transparent PNGs use the same dimensions at one quarter of their pixel size.

| Piece | Image rectangle | Transform on its parent group |
| --- | --- | --- |
| piston.svg | -150 -36 162 72 | translate(jx 231) |
| base.svg | 60 40 690 440 | none |
| wheel.svg | -172 -172 344 344 | translate(520 231) rotate(th) |
| rod.svg | -13 -16 219 32 | translate(jx 231) rotate(phi) |

The dent starts at twelve o’clock. Positive angles turn clockwise. The crank pin is at (-44, 0) in wheel coordinates. The rod runs from (0, 0) to (190, 0). The piston pivots at (0, 0).

```js
const a = th * Math.PI / 180
const px = 520 - 44 * Math.cos(a)
const py = 231 - 44 * Math.sin(a)
const jx = px - Math.sqrt(190 ** 2 - (py - 231) ** 2)
const phi = Math.atan2(py - 231, px - jx) * 180 / Math.PI
```

Use ur.svg for the still. It contains the same four pieces at th = 13, with no script or animation. The dark paper in the preview is #0b0a09. The four pieces and ur.svg have no background.
