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
