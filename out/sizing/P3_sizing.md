# Phase 3 sizing report

The geometry comes from `cad/params/skeleton.py` (register rev 3) and the operating envelope from `cad/params/operating.yaml`. The scripts are in `cad/sizing/`.

## P3-1 Skeleton

![skeleton](skeleton_sheet.png)

- Every value is read from `dimensions.yaml`; `build()` contains no jib numbers. The one key added in P3-1 is `skeleton.kingpost_foot_s` (189 mm, C). It is a Phase 2 measurement that had only been recorded in the notes.
- **Counterweight bars in the boom frame** `[calculated]`. The vertical drop of 1505 mm was measured at the parked angle θp = 33.75°. With $L_r$ = 2335 mm as the straight-line distance from F, $L_r\sin(\theta_p+\varphi) = 1505$, which gives φ = 6.4°. The upper bar is therefore 2321 mm behind F along the boom and 260 mm below its axis. The lower bar is 293 mm further down `[assumed: end plate normal to the boom]`.
- **Gaps:**
  - The levelling offsets are null, so the levelling is not drawn.
  - The tilt and pan axes miss each other by 23 mm (grade D) in an unknown direction. This is not modelled; the axes are taken as intersecting.
  - The 150 mm disc on the tilt axis is treated as the tilt lock (C2), so the levelling pulley size is unknown.
- **Layout STEP:** `skeleton.step`. It is a set of thin rods at θ = 0, for use as a sketch reference in SolidWorks; it is not a part.

## P3-2 Kinematics

The boom limits are set by floor contact `[calculated]`:
- **−9.0°:** the bottom of the head (510 mm, grade D) touches the floor.
- **+38.4°:** the lower counterweight plates (Ø310, grade D) touch the floor.

The user chose soft limits of **−5° to +33°**, which leaves 4.0° and 5.4° of margin (B-P3-04). Pan is ±170° `[assumed: operator account]`.

| θ [°] | Nose z | Head bottom | Lower CW plate bottom | Upper CW plate bottom | Kingpost top | Boom rear end |
|---|---|---|---|---|---|---|
| −9.0 (geometric) | 510 | 0 | 1691 | 1980 | 2994 | 2392 |
| **−5 (soft)** | 1182 | **672** | 1526 | 1818 | 3016 | 2231 |
| 0 | 2029 | 1519 | 1321 | 1614 | 3036 | 2029 |
| **+33 (soft)** | 7323 | 6813 | **147** | 392 | 2976 | 765 |
| 33.75 (parked) | 7429 | 6919 | 125 | 369 | 2971 | 740 |
| +38.4 (geometric) | 8064 | 7554 | 0 | 230 | 2936 | 588 |

Heights are in mm above the floor `[calculated]`. Uncertainty is dominated by $L_f$ (grade D, ±800 mm): about ±420 mm in nose height at +33°.

**Speeds** `[calculated from tip speed 1 m/s and tip acceleration 0.5 m/s² (assumed)]`:

$$\omega_{max} = \frac{v_{tip}}{L_f} = 0.103\ \text{rad/s} = 5.9\ °/\text{s}, \qquad \alpha = \frac{a_{tip}}{L_f} = 0.051\ \text{rad/s}^2$$

- A full tilt sweep (−5° to +33°) takes 6.4 s, and a full pan sweep (340°) takes 58 s.
- At the rear (2.34 m) the operator's hand moves at 0.24 m/s.

**Levelling** (see `levelling_sensitivity.png`): $e(\theta) = (\theta-\theta_0)(1-r_F/r_N)$. To keep the head within ±0.5° `[assumed]` over the soft range, levelled at θ0 = 0, the levelling ratio must be within **±1.5 %**. A parallelogram with equal links gives zero error. The levelling geometry is unmeasured. The existing remote head can trim the residual pitch.

### Realism and safety findings

1. **Counterweight crush zone (safety-critical).** At the +33° soft limit, a motorised tilt drives about 60–120 kg of counterweight down to 147 mm above the floor. Toes and feet at the rear are at risk. This needs:
   - a rear keep-out zone, or a slower speed limit near the top of the range;
   - a current limit low enough to stall on a foot.

   It is carried to P3-4 (jam torque limit) and to the Phase 11 safety tests. It is proposed as risk R18.
2. **Rear handle height changes by about 1.5 m** (2.23 m at −5°, 0.77 m at +33°). Manual override at low nose angles means pushing at or above head height. P3-4 states the push force at both ends.
3. **The head at −5° is 0.67 m above the floor**, the height of a seated person's head. No motion over people until Phase 11 (blueprint safety posture). No-go zones are set in the controller.
