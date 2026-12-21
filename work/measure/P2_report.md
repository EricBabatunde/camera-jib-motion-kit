# Phase 2 report (draft, in progress)

Model units (u) are arbitrary per COLMAP model until scale is fixed. All picks are in `work/measure/picks/`.

## P2-2 SfM status

| Clip | Model | Registered | Points | Reproj. px | Focal px | Notes |
|---|---|---|---|---|---|---|
| IMG_4258 | 0 | 78/110 | 36,676 | 1.22 | 3136 | Dolly orbit + tripod (f00001 to f00931) |
| IMG_4258 | 1 | 25/110 | 1,670 | 1.21 | 3114 | Fulcrum close-ups (f01031 to f01313); not linked to model 0 |
| others | | | | | | Running (sequential, 6 extraction threads; R12: 12 threads peaked at 7.25 GB) |

## Methods in use
- Two-view or multi-view triangulation of hand picks, with projection and template-matching refinement (`measure.py refine`).
- **Floor-plane metrology:** RANSAC floor plane (IMG_4258 m0: 16,163 inlier points). Any floor-contact pixel is located from a single view (ray-plane intersection). Heights of points on a vertical through a floor point come from a single view (`measure.py above`).
- Floor orthomosaic (`scratchpad/mos4258.png`, 100 px/u): caster footprints visible.

## IMG_4258 model 0: results in model units (u)

| Quantity | Value (u) | Method | Notes |
|---|---|---|---|
| Camera height (median) | 4.00 | Floor plane | Phone held by the user |
| Caster king-bolt A height | 1.04 | Triangulated (2 views, 6.4 px) | |
| Caster king-bolt B height | 1.00 | Depth seed + 5-view refine (3.0 px) | |
| Bolt A to bolt B | 2.51 | Triangulated | One dolly side |
| Caster footprint layout | ≈2.6 × 2.6 to 2.8 | Orthomosaic | Square dolly |
| Caster housing footprint | ≈0.68 square | Orthomosaic | |
| Chair (red banquet) cushion top | 1.094 | Single-view vertical (f00660, chair 14 u away) | ±0.045 u per ±10 px |
| Chair seat frame (under cushion) | 0.842 | Single-view vertical | |

## Scale evidence (P2-3)

| Reference | Assumed true size | Implied m/u | Weight | Notes |
|---|---|---|---|---|
| Banquet chair cushion-top height | 0.46 m ±0.02 `[assumed]` | 0.42 | Medium | One chair so far; measure ≥ 5 chairs |
| Phone height while filming | 1.5 to 1.7 m `[assumed]` | 0.37 to 0.42 | Low | Bracket only |

**Working scale (not yet adopted): ≈ 0.42 m/u.** Implied dolly caster spacing ≈ 1.09 m, bolt height ≈ 0.44 m.

## Update: all clips reconstructed (P2-2 complete)

| Clip | Model | Registered | Points | Reproj. px | Focal px |
|---|---|---|---|---|---|
| IMG_4253 | 0 | 13/13 | 3,944 | 1.33 | 4251 (short clip; focal suspect) |
| IMG_4254 | 1 | 26/26 | 6,899 | 1.39 | 2942 |
| IMG_4255 | 0 | 60/60 | 18,780 | 1.34 | 3181 |
| IMG_4256 | 0 | 20/20 | 6,585 | 1.34 | 2889 |
| IMG_4257 | 1 | 45/45 | 15,360 | 1.34 | 2999 |
| IMG_4258 | 0 / 1 | 78 / 25 of 110 | 36,676 / 1,670 | 1.22 / 1.21 | 3136 / 3114 |
| IMG_4259 | 1 | 30/30 | 3,145 | 1.36 | 3430 |
| IMG_4260 | 0 | 57/57 | 27,127 | 1.24 | 3167 |
| IMG_4261 | 0 | 28/28 | 3,374 | 1.37 | 2800 |
| IMG_4262 | 0 | 2/18 | 40 | n/a | **Failed** (far, soft, plain ceiling); single-view only |

Peak RAM 4.0 to 4.1 GB with 6 extraction threads (R12 mitigated).
Focal spread of 2800 to 4251 px across clips: check clips with a fixed focal of ~3150 px before trusting their shape (O15).

## IMG_4257 model 1 (full boom, looking up from the base)

| Quantity | Value (u57) | Method |
|---|---|---|
| Blue box corner (fulcrum proxy) height | 1.617 | 11-view track, 1.3 px |
| Nose tip height | 8.368 | 9-view track, 2.3 px |
| Blue box → nose distance | 13.27 (horizontal 11.43, rise 6.75; boom at 30.6° up) | |
| Spreader bar left end → nose tip | 0.75 | **The lateral spreader is at the nose, not mid-boom** |
| Camera height (median) | 1.376 | Floor plane |
| Standing adults, head-top height (3 people, f00322, 5.5 u away) | 1.142, 1.122, 1.148 | Single-view vertical |

## Scale status (first cross-check). NOT yet adopted

| Model | Reference | Implied m/u | Comment |
|---|---|---|---|
| 4258 m0 | 1 banquet chair cushion top (0.46 m) | 0.42 | Single sample, 14 u away |
| 4258 m0 | Phone height 1.5 to 1.7 m | 0.37 to 0.42 | |
| 4257 m1 | 3 adults at 1.60 to 1.75 m (incl. shoes and hair) | 1.40 to 1.53 | Consistent sample |
| 4257 m1 | Phone height 1.5 to 1.7 m | 1.09 to 1.24 | User may hold the phone higher when filming up |
| 4257 m1 | Dolly outline from mosaic vs 4258 caster spacing | 1.09 → ~1.3 to 1.4 after correcting the elevated-frame parallax (×h_cam/(h_cam − h_frame)) | Parallax trap: never measure elevated parts on a floor mosaic |

**Provisional reading:** the crane is much larger than assumed (A-05: $L_f$ ≈ 5 m). With scale 1.1 to 1.5 m/u, blue box → nose ≈ 14.5 to 20 m (horizontal 12.5 to 17 m), nose height ≈ 9 to 12.5 m, fulcrum ≈ 1.8 to 2.4 m. The sizing in §5.5 (≈500 kg·m², ≈100 N·m) is very likely an underestimate by a large factor. To be tightened before CP1:
1. People: ≥ 10 adults per model in 4255, 4257 and 4258 (with a sex-mixed mean height of 1.63 to 1.68 m `[assumed]`; σ_person ≈ 7 cm → σ_mean ≈ 2 %).
2. Chairs: ≥ 5 cushion-top and back-top heights per model.
3. Cross-model links via rigid shared objects (blue box, dolly casters, counterweight plates) measured only by triangulation, not floor mosaics.

## Update 2: pose drift found; scale chain via the blue box; first arm lengths

**IMG_4257 poses after f00365 are invalid.** The camera height jumps from 1.45 u to 1.9 to 5.5 u (physically impossible) once the view is mostly ceiling. All 4257 picks now use `_max_frame: 365`. The earlier nose estimate (13.3 u, which used f00480) is withdrawn.
*Rule for all models: check the camera-height trace for jumps before using a frame.*

| Quantity | Model | Value | Quality |
|---|---|---|---|
| Blue box front-face corner height | 4255 | 10.216 u55 = **1.87 m** at s55 | 26 views, 1.5 px |
| Blue box top corner height | 4257 | 1.617 u57 | 11 views, 1.3 px |
| Blue box → nose tip | 4257 | **8.0 u57** (horiz 6.75, rise 4.30, **32.5° up**) | 6 views f00287 to f00340, ~2.5 px |
| Nose tip height | 4257 | 5.9 u57 | as above |
| Upper counterweight bar length | 4255 | 4.29 u55 = 0.79 m | Poor (7 to 20 px; correspondence suspect) |
| Bar centre → blue box | 4255 | 12.9 u55 = 2.36 m (horiz 1.93, rise 1.37, **35° down to the rear**) | Poor, indicative only |
| Woman (yellow) head height | 4255 | 9.009 u55 (camera 8.484 u55) | 1 person |

### Scale per model (current best)

| Model | Basis | m/u | Spread |
|---|---|---|---|
| 4255 | Woman at 1.65 m `[assumed]` (camera then 1.55 m) | 0.183 | ±6 % (single person) |
| 4258 m0 | Banquet chair cushion 0.46 m; phone at 1.55 m | 0.39 to 0.42 | ±6 % |
| 4257 m1 | Blue box height 1.87 m (from 4255), corner offset ≤ 0.15 m | 1.16 to 1.23 | ±8 % |
| 4257 m1 (rejected) | Four people near the rail → 1.44 | n/a | Likely standing on a different floor level from the jib; check |

### Provisional jib numbers (grade C, ±10 to 15 %)
- Fulcrum (blue box) height above the floor ≈ **1.9 m**
- Front arm, blue box → nose ≈ **8.0 u57 × 1.2 ≈ 9.6 m** (horizontal 8.1 m, nose ≈ 7.1 m above the floor at the observed 32.5° tilt)
- Rear arm, blue box → counterweight bar ≈ **2.4 m**. $L_f/L_r$ ≈ 4
- The boom was tilted ~33° nose-up when filmed (front and rear slopes agree: 32.5° and 35°)

### Consequence for sizing (flag for CP1/CP2)
A-05 assumed $L_f$ ≈ 5 m. With $L_f$ ≈ 9.6 m, a 10 kg head `[assumed]`, a ~25 kg truss front `[assumed]` and the counterweight balancing it (≈ 90 kg at 2.4 m), pan inertia ≈ 10·9.6² + 90·2.4² + 25·9.6²/3 ≈ **2,200 kg·m²** `[assumed]`, ~4× the §5.5 estimate. For the same 0.5 m/s² tip acceleration, axis torque ≈ 115 N·m + friction ≈ **150 N·m peak**. A blueprint diff will follow at CP1.

## Update 3: fused scales (user height added)

User-stated: the user is **1.80 m (5'11")** and held the phone roughly at chest height, varying while moving.
The references imply a phone height of 1.52 (4255, woman), 1.67 (4258, chairs) and ~1.5 m (4257, blue-box chain), i.e. chest-to-face. **The phone height is taken as 1.52 ± 0.10 m** and fused per model with the model's own references (`work/measure/scales.json`, `work/measure/camera_heights.json`).

| Model | m/u | ±1σ | Basis |
|---|---|---|---|
| IMG_4255 m0 | 0.1799 | 4.4 % | phone + woman |
| IMG_4258 m0 | 0.4093 | 4.4 % | phone + 2 chairs (cushion 1.094 and 1.084 u) |
| IMG_4257 m1 | 1.2149 | 5.1 % | phone (early frames) + blue-box chain |
| IMG_4253/4254/4256/4260/4261 | phone only | 9.6 % | needs cross-links |
| IMG_4259 m1 | n/a | n/a | floor plane invalid |

The four "short" people in 4257 (1.40 m at this scale) suggest they stood on a floor level about 0.25 m below the jib's floor (the jib may stand on a raised section). Check in 4259/4260.

### Provisional dimensions written to `dimensions.yaml` (revision 1)

| Key | Value | Grade |
|---|---|---|
| F_height (blue box proxy) | 1840 mm | C |
| L_f (blue box → nose tip) | 9720 mm (horizontal 8.2 m at 32.5°; nose 7.2 m up) | C |
| L_r (bar → blue box) | 2320 mm | D |
| Dolly caster spacing | 1060 × 1060 mm | C |
| Counterweight bar length | 790 mm | D |

## Update 4: fulcrum close-ups, a bridge model, and a joint 4255/4258 scale

### Bridge model (IMG_4258 f706 to f1313)
COLMAP split IMG_4258 at the fulcrum close-ups (m0 to f931, m1 from f1031), so m1 had no floor and no scale. I extracted 54 extra frames across the two gaps (every 3rd frame from f933 to f1039, every 2nd from f1042 to f1088) into `work/frames/IMG_4258/bridge/` and reconstructed f706 to f1313 as one model: **106/106 frames, 7,776 points, 1.31 px** (`sfm_clip.py --set bridge`).
- The model's own RANSAC plane is not the floor (85° off), so the floor plane and scale come from m0 by a similarity fit on 20 shared camera centres (residual < 0.02 u). These are stored in `work/measure/planes.json`.
- The camera height stays at 1.5 to 1.75 m through the close-ups (joint scale), with no drift.

### Fulcrum (bridge model, joint scale)
| Feature | Result | Evidence |
|---|---|---|
| Yoke cheek top bolt (taken as the tilt axle) | **1920 mm** above floor | 14 views, 3.2 px |
| Cheek front face width | **80 mm** | Edge lines in 2 views → 3D lines, vertical within 2 to 4° |
| Hole column on the cheek centreline | 3 holes, pitch **52.3 mm** (52.8 / 51.9), 65.5 mm below the top bolt, ~6.5 mm dia | 16 to 22 views, 1.4 to 2.0 px |
| Cheek section | Box or channel; the label face sits 70 to 145 mm deeper → depth ≳ 140 mm | Grade D |
| Pan-head top plate (front-right corner) | 1670 mm | 3 views, 3.7 px, grade D |
| Tripod crown leg-hinge bolt | 1586 mm | 3 views, 4.2 px, grade D |
| Top bolt head | ~19 mm across (M12 class) | Grade D |

Reading: the stationary yoke is a vertical box-section upright on the pan head. The tilt axle passes through its top, about 250 mm above the pan-head top plate. The hole column is an existing set of holes on a part that **pans but does not tilt**, so it is a candidate mount for the tilt motor bracket (IF-06). The pan body between about 1.60 and 1.67 m is the candidate IF-05 band. Its diameter is still unmeasured, because the underside views are too dark to pick corners.

Not resolved: the blue-box corners in the close-ups are worn and chipped (picks disagree by 12 to 48 px). They are recorded only as roughly at or above the axle.

### Scale conflict found and resolved: the dolly link
The rigid dolly frame appears in both 4255 and 4258. Its corner-stud tops were measured in each model by intersecting rays with the plane of the stud tops (h = 0.42 m). Triangulation was ill-conditioned here (ray angles 0.8 to 2.3°, because the camera moved along the line of sight).
- **4255 (f00531):** 938 × 983 mm at the old scale, corner 93.8°.
- **4258 (f00001), all four studs:** 1027/1049 × 1102/1079 mm at the old scale.
- The ratio is the same for the short and the long sides (2.0565 vs 2.0514 u55/u58). So the two old scales disagreed by **~10 %**.

Fusing both clips through the link gives these per-reference scales (m/u55):
- phone in 4255: 0.1800
- phone in 4258: 0.1848
- woman: 0.1798

They agree. The 4258 chair is the odd one out: at the joint scale its cushion reads **0.41 m**. A chair standing about 0.25 m below the jib floor reads short by H/(H+δ) ≈ 0.87 in a single-view measurement, which matches what the 4257 people showed. The chairs are therefore **excluded** as a reference.

| Model | Old m/u | New m/u | ±1σ |
|---|---|---|---|
| IMG_4255 m0 | 0.1799 | **0.1813** | 3.7 % |
| IMG_4258 m0 | 0.4093 | **0.3724** | 4.2 % |
| IMG_4258 bridge | n/a | **0.2909** | 4.2 % |
| IMG_4257 m1 | 1.2149 | unchanged (<0.5 % via the box chain) | 5.1 % |

Consequences:
- Every 4258-derived length falls by 9 %.
- The dolly stud spacing is now **944 × 992 mm** (both clips agree within 2 mm). It was 1060 mm (caster spacing) at the old scale.
- F_height becomes **1920 mm**. The old 1840 mm proxy (blue box in 4255) is now 1855 mm, which fits a box mounted just below the axle at a 33 to 35° tilt.
- L_f is unchanged, so the inertia flag for CP1 still stands (~2,200 kg·m²).

### dimensions.yaml revision 2
| Key | Value | Grade |
|---|---|---|
| F_height (tilt axle) | 1920 mm | C |
| L_f | 9720 mm | C |
| L_r | 2340 mm | D |
| Dolly stud spacing | 992 × 944 mm | C |
| Tripod crown (hinge bolt) | 1586 mm | D |
| Pan-head top plate | 1670 mm | D |
| Yoke cheek face width | 80 mm | C |
| Yoke hole column | 3 × Ø~6.5, pitch 52.3, 65.5 below the axle bolt | C |
| Counterweight bar length | 796 mm | D |

### Still open in Phase 2
- Pan-head diameter (IF-05).
- Yoke inner gap and boom width at F.
- Kingpost.
- Boom section and hole pitch.
- Counterweight plates and balance check (P2-6).
- Redo L_r with good correspondences.
- Cross-link the phone-only clips.

## Update 5: pan head, counterweight, rear arm, rear boom

### Pan head (IF-05): silhouette-tangent cylinder fit
I wrote a new tool for this, `work/tools/silhouette_cyl.py`. In each of the 106 bridge views, it finds the right-hand silhouette edge of the head on the image row of a chosen band height. Each edge defines a vertical tangent plane, and a circle is fitted to all the tangent lines. The camera azimuth covers about 200° (f706 to f1313). Left edges were rejected because they run into dark legs and the boom. I checked the overlays visually: every edge lands on the flange rim.

| Band height | Diameter | rms | Reading |
|---|---|---|---|
| 1610 mm | (107, rms 13.6) | n/a | Three-lobed crown with leg-hinge lugs: not a cylinder |
| **1635 mm** | **174 mm ±8** | 3.8 mm | Round flange just above the crown |
| **1655 to 1675 mm** | **163 mm ±10** | 5.1 to 5.3 mm | Upper disc, separated from the flange by a groove (read as the pan bearing split) |
| 1700 mm | 49 mm | n/a | Small boss under the yoke |

- **The pan axis and the tilt axis effectively intersect.** The tilt axis (through the cheek bolt, normal to the cheek face) passes **23 ± 20 mm** from the fitted pan axis.
- **The near cheek's outer face is 84 to 89 mm from the pan axis** along the tilt axis. That is about the flange radius. With a cheek at least 140 mm deep, this looks more like **a single upright with the boom pivoting beside it** than a two-cheek yoke. The far side is never seen. **Flag for CP1.**

### Counterweight (IMG_4255 static frames)
- **Bar diameter: 24.5 mm**, consistent with a standard 25 mm bar `[assumed standard]`. This comes from a triangulated bar end with a 19.5° ray angle (0.52 mm/px). It is also an independent check on the 4255 scale.
- **Plate count:**
  - upper bar: 4 (one black-faced plate of about 310 mm diameter, plus large, medium and small chrome plates);
  - lower bar: about 8 to 9 (padlocked);
  - total: about 12 to 13.
- **Mass: 60 to 120 kg**, `[assumed]` from plate size classes. Verify against a plate datasheet. The CP1 inertia figure used 90 kg.

### The boom moved during IMG_4255
Points on the rear boom triangulate with 10 to 12 px residuals in 4255, even though the picks are good to about 2 px. Near the pivot (the blue box) the residual is 1.5 px. So the boom swung slightly while that clip was filmed. **4255 is not used for rear-end geometry.** That explains the earlier bar-end disagreement of 7 to 20 px.

### Rear arm and rear boom, from IMG_4257 (one model with L_f)
Early frames f9 to f65 look down on the counterweight. Pairs with a 0.25 m baseline give 2 to 3 px triangulations.
- **L_r = 2335 mm.** This is blue box → upper bar left tip (2.368 m), minus the half bar length. It agrees with 4255 (2340 mm), which used an independent scale. **L_f/L_r = 4.17.**
- The blue box is 1.96 m above the floor in 4257, close to the 1.92 m axle.
- The upper and lower bar tips are 293 mm apart.
- The rear arm line runs 40° down, against 32.5° up for the front arm: the bars sit below the boom axis on the end plate.
- **Rear top-face holes:** a triangle with sides 51.6, 53.8 and 80.5 mm, measured at 1.9 to 2.4 px. It is not a regular row.
- **Rear top-face width:** 123 mm (flat face), or 153 mm including the chamfer facets. Grade D, single view on the plane through the holes.

### Tried and not usable
- **Boom tilt in IMG_4258 from single-view silhouettes:** two views gave 19.6° and 3.6°. Seen from below, the camera looks nearly along the boom, so the silhouette plane is almost parallel to the boom plane and the intersection is unstable.
- **Boom section at F:** same problem from below. It needs a side view. IMG_4256 (rear boom from the side) and IMG_4260 (underside) are the candidates, but they only have the phone-height scale.

### Remaining Phase 2 items
| Item | Status | Effect on the kit |
|---|---|---|
| Boom section at F (IF-06 sector clamp) | Open. Candidates: 4256 or 4260, after linking their scale | The sector clamp is designed with a wide adjustment range anyway |
| Kingpost height, stays, spreader | Open. Candidates: 4261, 4254 | Modelling only |
| Head envelope and mass | Open. Grade D from 4262 at best | Inertia: keep `[assumed]` 10 kg with a margin |
| Linking the phone-only clips (4253, 4254, 4256, 4260, 4261) | Open | Needed before using them |
| Balance check (P2-6) | Bounded only: the front masses are unknown | Shows that measured CW 60 to 120 kg × 2.33 m is plausible against a ~10 kg head at 9.7 m plus the truss |

### Linking the phone-only clips: IMG_4256 attempt (failed, recorded)
- **Hole-triangle link:** gave 0.0237 m/u, but f10 and f48 view the holes with a 1.1° ray angle. Manual-only and tracked triangulations differ in depth by 20 %, so the link is invalid.
- **Dolly-stud link (plane method, f183):** gave 0.0168 m/u. That implies a camera height of 0.9 m, which is implausible, so the link isn't trusted.
- **Phone height:** gives 0.0278 m/u.

IMG_4256 stays **unlinked**. Lesson: before using any rigid link, check the ray angle (> 5°). The 4257 rear-boom triangulations had about 9°, and the 4255 bar end had 19.5°.

## Update 6: dolly, casters, tripod, fulcrum (four workers, register rev 3)

Four measurement workers ran one at a time. An earlier parallel run crashed WSL three times: the journal shows the out-of-memory killer each time, triggered by a full-matrices SVD in `measure.floor_plane` (about 2 GB on 16k points), now `full_matrices=False`. Worker outputs are in `work/measure/results/{dolly,caster,tripod,fulcrum}.json` and were merged with `work/tools/merge_results.py`. Sixteen entries were filled: 35 of 56 in total.

| Key | Value | Grade | Realism check |
|---|---|---|---|
| frame_tube_w / _h | 75 / 74 mm | B / C | Normal square dolly tube; underside 288 mm above the floor leaves room for the casters |
| frame_top_height | 362 mm | C | The stack is in order: tube 362 < corner plates ~370 < stud tops 395–412 |
| leg_socket_positions | 3 feet, r ≈ 500 mm, ~117° apart | C | Each foot sits on a frame member; the feet centroid is on the dolly centre within 15 mm |
| caster_wheel_dia | 224 mm | C | Fits under the tube with ~64 mm for fork and swivel; 200 mm standard is 1.3σ away (logged, not adopted) |
| caster_wheel_width | 115 mm (twin pair) | C | Normal twin caster |
| caster_swivel_offset | 22 mm | D | Low end of the usual 20–40 mm for twin casters |
| leg_od_lower / _upper | 38.5 / 47 mm | C / D | Normal for a jib tripod; the upper section may be twin tubes (open) |
| foot_radius | 505 mm | C | Agrees with the dolly worker's 500 mm (independent picks) |
| collar_heights | 797–865 mm | C | Lock collars at hip height, reachable by an operator |
| yoke_plate_t / _h | 13 / 287 mm | C | Two 13 × 80 mm steel cheeks are lightly stressed by this boom |
| blue_box_size | L 275, H 105, W not measured | D | Small enclosure |
| kingpost_od | 42.2 mm | C | Slender but credible with stays; buckling margin to check in P4 |
| tilt_range | 32.5–36° nose-up (parked) | C | One parked attitude, not a range of use. Cross-check: 2.335 m × sin 34° + ~0.2 m bar hang ≈ 1.5 m below F, matching the measured upper bar (1505 mm below F) |

Quality gates. The IMG_4258 m0 model drifts 10–50 px round the orbit, so the workers triangulated on local frame subsets. frame_top_height and leg_socket_positions fail the 4 px gate on full-orbit fits and are graded C on the spread of the subsets. The R2 leg axis fails the gate. None of these reaches its target grade, and the 4.2 % scale uncertainty alone rules out grade A.

Findings:
1. **O17 answered: two-sided yoke** (strong evidence). Background is visible between the far cheek and the boom underside (f01040–f01068, f01139). The inner faces are 77 and 72 mm from the pan axis, so the gap is about 149 mm, centred within 3 mm. This matches the 123–153 mm boom. The earlier "box depth ≥140 mm" reading was the far cheek.
2. **Pan axis about 93 mm from the feet centroid at floor level.** This is most likely a transfer error: the bridge-model vertical tilts about 2.5° (the yoke hole column leans 2.4–2.6°, and 2.5° over 1.9 m ≈ 83 mm). The head is concentric with the crown within 25 mm. The bridge floor normal must be re-levelled before positions near the floor are trusted.
3. **Leg lean does not close.** Fits give 18–22°, against 13.8° from feet and crown geometry (fit uncertainty about ±4°).
4. **Stud spacing.** Multi-view triangulation gives 908/935 × 985/977 mm, 1–4 % below rev 2 (944 × 992). This is within the scale band, so rev 2 is kept and flagged.
5. **Upper tripod leg: one tube or two.** Cannot be resolved at video resolution.

Still owed a second-clip check: frame_top_height, leg sockets, casters, kingpost_od, blue box W (IMG_4259 once linked).

### Update 6b: boom section at F (boomF worker)

Source: IMG_4258 bridge model, scale 0.2909 m/u ±4.2 %. Results file: `work/measure/results/boomF.json`. The register now has 43 of 56 entries filled.

| Key | Value | Grade | Realism check |
|---|---|---|---|
| box_h_at_F / box_w_at_F | 152 / 145 mm | C / C | With about 220 kg·m of front moment, a 3 mm wall gives about 25 MPa. Low stress. The 145 mm width fits the 149 mm yoke gap |
| hole_dia | 51.7 mm | C | A lightening or cable hole, not a bolt hole |
| IF06_holes_at_F | One Ø52 hole on the +x face only, at s = 338 mm | C | No bolt pattern exists near F, so the tilt sector must clamp on (the B-P2-06 design-around is confirmed) |
| yoke_gap | 149 mm | C | Consistent with the boom width |
| box_facet | Large inclined lower +x face | D | Section shape near F is not settled; do not model a flat-bottomed box without a caveat |
| level_pulley_dia_F | ~150 mm disc, coaxial with the tilt axis, −x side | D | Could be a levelling pulley or a brake disc; function unconfirmed |
| stay_dia | 5.4 mm (doubled rear stay) | D | 4–6 mm wire rope; safety factor above 10 |
| tilt_shaft_dia, level_cable_offset | null (shaft hidden, bound 12–30 mm; cables not separable from the signal bundle) | — | — |

Flags:
1. **Frame error in the bridge model.** In the bridge model's frame, the boom is yawed −11° against the pan-axis-to-yoke-bolt direction, which is impossible for a pivoting boom. This is the same root cause as the 93 mm pan-axis offset. Sizes are unaffected. Positions across the boom near F need the bridge model re-levelled first.
2. **Method trap.** Two rays from views about 90° apart can nearly intersect even when their picks are wrong, so a low residual on such a pair proves little. Triangulate each group of views separately and compare.
3. **Possible clash.** The ~150 mm disc on the tilt axis sits where a tilt drive would naturally go. Its function must be confirmed before CP2.
4. **Rear height entry.** box_h_at_rear (153 mm) is probably the box width at the rear.

## Update 7: upper boom (upper worker); L_f gate re-check; re-levelling the bridge model

### Upper boom and far items (`work/measure/results/upper.json`; register 50 of 56)

| Key | Value | Grade | Realism check |
|---|---|---|---|
| kingpost_height | 1007 mm above the boom axis | C | Front stay at about 6° to the boom carries about 1.5–2 kN, which suits doubled 5 mm rope and a 42 mm post. The kingpost block sits 2770–2784 mm above the floor in IMG_4257 |
| spreader_from_F | 225 mm | C | Clamped on the boom top, against the kingpost foot (which is at s = 189 mm) |
| spreader_half_span | 680 mm | C | About 1.36 m overall, symmetric within 10 mm |
| spreader_od | 25.1 mm (inner tube) | C | Normal for a short telescopic strut |
| truss_section | apparent width 136 mm | D | No measurable taper |
| head_envelope | W 390 × H 510 mm | D | Fits a small remote head and camcorder of about 10 kg |
| nose_bracket | block ~117 × 94 mm; nose cross bar half span ~610 mm | D | Plausible |
| box_front_length, truss_segment_lengths, end_plate_size | null | — | No joint or plate can be identified |

Findings:
- **The front boom looks like a closed box, not a lattice truss.** It shows printed lettering and a row of fasteners.
- **There are two lateral cross bars:** one near F and one just behind the nose.
- **The kingpost foot is at s = 189 mm and the spreader at 225 mm**, so the top face of the boom between about s = 150 and 260 mm is occupied. A tilt-sector clamp at s = 0–200 mm must stay below or beside the kingpost foot, or move to the rear arm. This is decided in P3.

### L_f fails the ray-angle gate (re-checked)

The nose tip has two hand-picked views, with a 0.48° ray angle (0.15 m baseline at 11.8 m range). The gate requires 5°. L_f is downgraded from C to D and keeps its value of 9720 ± 800 mm. Two checks are consistent with it, but neither is an independent length: the nose height of 7.0–7.1 m from the kingpost line, and a ~10 m jib being a common size. Over that range of L_f, J = 2030–2600 kg·m² and the peak pan torque at α = 0.051 rad/s² is 124–153 N·m. The upper end is just above the 150 N·m design point (proposed diff B-P2-14).

### Re-levelling the bridge model: IMG_4258 m0 bends round its orbit

The bridge model's own floor (433 points at 1–3 m from the jib, RMS 9.9 mm) is 5.0° from the floor transferred from m0. Camera orientations confirm that the m0→bridge similarity is correct (rotation within 0.41°, same scale). The error is in m0 itself. Its local floor tilts progressively along the orbit, measured against the global fit:

| m0 frames | f0–150 | f150–300 | f300–450 | f450–600 | f600–706 | f706–931 (shared with bridge) |
|---|---|---|---|---|---|---|
| Local floor tilt | 0.27° | 0.26° | 2.03° | 3.26° | 3.66° | 6.68° |

The yoke hole column, which should be vertical, leans 0.86° from the local floor normal and 4.24° from the transferred one. The local floor is therefore the correct vertical near the jib. It is stored as `IMG_4258_bridge_m0_local` in planes.json; the old entry is kept. `silhouette_cyl.py` gained a `--plane` option.

Consequences:
1. **Heights near F rise by about 110 mm** against the local floor. Yoke bolt (the F_height point): 1923 → 2029 mm. Crown bolt: 1585 → 1701. Pan plate: 1669 → 1779. The independent IMG_4257 kingpost check gives F ≈ 1942 ± 140 mm, which does not decide between them. The scale near the jib comes from the bent part of m0, and its drift cannot be checked. **F_height is left at 1920 pending a CP1 decision.**
2. **The 93 mm pan-axis offset and the −11° boom yaw are artefacts** of this bend: 6° over about 1 m is about 100 mm. They are resolved as explanations; the pan-axis position has not been re-measured.
3. **Sizes are unaffected.** cos 5° changes sizes by under 0.4 %.
4. **A pan-flange refit at the new height found the crown block** (Ø105, σ 7.6 mm), not the flange. A full height sweep is left for P4 if the flange height is needed.
5. **Other m0 values.** Values from m0's far orbit (frames above f300) carry up to about 3.7° of local tilt. Dolly and tripod heights near those frames may be off by up to sin 3.7° × the horizontal distance from the early-orbit region. This should be checked in P4 before those heights are modelled.
