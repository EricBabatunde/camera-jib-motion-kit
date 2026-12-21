# Clip map (Phase 1, stage P1-4)

Source: 10 iPhone XR clips, 2026-08-19 19:26 to 19:29 (one session, A-02). Frame numbers refer to `work/frames/index.csv` (decode order, 60 fps).
"Jib static?" is a first read from the contact sheets. Phase 2 confirms it from triangulation residuals (R3).

| Clip | Dur. s | SfM frames | What it shows | Camera motion | Jib static? | Primary use in Phase 2 |
|---|---|---|---|---|---|---|
| IMG_4253 | 2.6 | 13 | Dolly corner + tripod legs, close, crowd passing | Small handheld drift | Likely | Dolly section, caster, leg clamps (detail) |
| IMG_4254 | 5.2 | 26 | From behind the counterweight looking forward along the boom axis to the nose; kingpost and spreader in view | Tilt up along the boom | Likely | Plate count, end plate, **boom axis view: segment joints, kingpost, spreader width** |
| IMG_4255 | 12.0 | 60 | Counterweight → rear boom → fulcrum, dolly and tripod → kingpost, blue box, stays against the ceiling | Walk + tilt up | Check | Counterweight bars/plates; rear boom section; **fulcrum + kingpost geometry** |
| IMG_4256 | 4.0 | 20 | Rear boom from the side with monitor/control box → fulcrum, dolly | Walk forward | Likely | Rear boom side profile, accessory positions, $L_r$ |
| IMG_4257 | 9.0 | 45 | Rear → tripod and dolly → **whole boom in side view up to the nose**, head, spreader, front truss sections against the ceiling | Long tilt up | Check | **Only full-length view: $L_f$, segment count, truss sections, stays** |
| IMG_4258 | 21.9 | 110 | **Slow walk around the whole dolly** (all four corners and casters), then up the tripod to the fulcrum, blue box and yoke close-up | Orbit + tilt | Likely (best SfM candidate) | **Dolly, casters, tripod, pan head, yoke plates, tilt pivot (IF-05, IF-06)** |
| IMG_4259 | 6.1 | 30 | Fulcrum/blue box → along the top of the rear boom (top-down) to the counterweight | Pan along the boom | Likely | Rear boom top face, bolt-hole rows, leveling/stay cable terminations, socket strips (scale) |
| IMG_4260 | 11.5 | 57 | Rear boom underside with cables, monitor and control box → rear end and counterweight | Walk along | Likely | Hole pitch, section facets, rear end plate, accessory masses |
| IMG_4261 | 5.6 | 28 | Counterweight → up the boom to the kingpost and spreader from below | Tilt up | Check | Kingpost height, stay geometry, spreader |
| IMG_4262 | 3.5 | 18 | Nose and remote head against a plain ceiling (far, soft, low detail) | Near static | Likely | Head envelope (grade C/D), nose geometry only |

## Coverage notes
- **Strong (expected grade A to B):** dolly, casters, tripod, pan head and yoke (IMG_4258); counterweight and rear boom (IMG_4255, 4259, 4260).
- **Medium (B to C):** kingpost, stays, spreader, fulcrum-to-rear length.
- **Weak (C to D):** front truss sections, $L_f$, nose and head (IMG_4257, 4262: far, against the ceiling, little texture).
- The crowd moves through most clips. The static terrazzo floor, the chairs and the balcony rails give SfM its anchors.
