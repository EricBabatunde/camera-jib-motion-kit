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
