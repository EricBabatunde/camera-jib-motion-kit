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

The user chose soft limits of **−5° to +33°**, which leaves 4.0° and 5.4° of margin (B-P3-04). Pan is ±170° `[assumed: blueprint default accepted by the user, who has not operated the jib; to confirm with an operator]`.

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

## P3-3 Mass model

The script is `cad/sizing/mass_model.py`, and every assumption it uses is tagged in `cad/params/mass_model.yaml`. The plots are in `P3_mass_model.png` and the numbers in `P3_mass_model.json`. The model sums distributed mass elements in the boom frame: s runs along the boom and n is normal to it. With $S_1=\sum m s$ and $S_2=\sum m n$, the gravity torque about the tilt axis is

$$\tau_g(\theta) = g\,(S_1\cos\theta - S_2\sin\theta)\quad(+ = \text{nose-down})$$

and the inertias are $J_\psi(\theta)=\sum m\,(x^2+y^2)$ with $x = s\cos\theta - n\sin\theta$, and $J_\theta = \sum m\,(s^2+n^2)$.

**Base case** `[calculated]`:
- Aluminium boom `[assumed]`: walls 3.0 mm rear and 2.5 mm front, tapering from 145 × 152 mm to 136 mm at the nose.
- Head 10 kg `[assumed, C3]`.
- The counterweight is set to balance the boom level.

| Body | kg | Body | kg |
|---|---|---|---|
| Boom rear arm | 11.2 | Head (CoG 255 mm below the nose) | 10.0 |
| Boom front | 37.3 | Nose bracket | 3.0 |
| Kingpost | 0.6 | Blue box | 3.0 |
| Stays + spreader + side stays | 3.8 | Cables (0.3 kg/m) | 3.6 |
| End plate | 4.0 | CW bars (2 × Ø25 × 796 steel) | 6.1 |
| **CW plates for level balance** | **126.9** | **Total moving mass** | **209.6** |

The CoG lies on the tilt axis along the boom (balanced) and **296 mm below the boom axis**, mostly from the hanging counterweight.

| Case | CW for level balance [kg] | $J_\psi$ max [kg·m²] | $J_\theta$ [kg·m²] | $\tau_g$ over −5° to +33° [N·m] |
|---|---|---|---|---|
| **Base** | **126.9** | **3,321** | **3,349** | **−53 to +331** |
| $L_f$ −800 / +800 | 108 / 147 | 2,726 / 3,994 | 2,749 / 4,025 | −46 to +286 / −61 to +379 |
| Head 6 / 15 kg | 110 / 148 | 2,853 / 3,907 | 2,876 / 3,939 | −46 to +285 / −62 to +389 |
| CW hang h 70 / 460 mm (drop ±10 %) | 127 / 127 | 3,318 / 3,327 | 3,330 / 3,379 | −31 to +194 / −76 to +476 |
| Base, balanced at 14° (the best angle) | 133.9 | — | — | **±215** |

**Hand check.** A hand sum of the head, nose, tapered front boom, counterweight and cables gives $J_\theta$ ≈ 3,220 kg·m² (4 % from the script). $S_2$ ≈ −62 kg·m by hand, giving τ(33°) = 9.81 × 62 × sin 33° = 331 N·m. Both are within 10 %.

**Balance test (P2-6, 15 % test moved here by B-P2-07).** The model needs 127 kg of plates for level balance (108–148 across the sensitivity cases). The measured counterweight is 60–120 kg (grade D, from plate counts). The model is 6 % above the upper bound, so it is **consistent only at the top of the measured range**. Either the counterweight is near 120 kg, the plates are heavier than assumed, or the front is lighter. The test passes at the upper bound and fails against the mid value (90 kg, −41 %). The register's counterweight mass stays at grade D.

### Findings (realism and safety)

1. **The pan inertia is higher than in blueprint §5.5.** The model gives $J_\psi$ ≈ 3,300 kg·m² (2,700 to 4,000), against 2,030–2,600 in B-P2-14. The §5.5 estimate used a 25 kg truss and a 90 kg counterweight; the model has 48 kg of boom, and the counterweight must then be about 127 kg to balance. Peak pan torque becomes $J\alpha + \tau_f$ = 3,320 × 0.051 + 20 ≈ **190 N·m** (up to 225 N·m), against the 160 N·m design point. Hand force for manual override at 2.34 m: about 80 N to accelerate the boom at the full rate, which is firm but normal. Diff B-P3-07.
2. **The tilt gravity torque is a pendulum torque, not a ±80 N·m offset.** Because the CoG is about 300 mm below the axis, the torque grows with tilt angle even when the boom is perfectly balanced at one angle. Over the soft range it is **−53 to +331 N·m when balanced level**, or **±215 N·m when balanced at 14°**. The ±80 N·m in B-P2-13 covers only the plate-step error, which adds to this. The value is uncertain mainly through the counterweight hang h: h is 260 mm, derived from a grade D drop, with a range of 70–460 mm, which gives 194 to 476 N·m. Diff B-P3-08.
   - *What it means for a person:* holding the nose at +33° against 331 N·m takes about **140 N** (14 kgf) at the rear handle, today, by hand. The operator's own feel is the best check (question Q1 below).
3. **Power-off swing (safety-critical, O9, D-12).** If the tilt drive goes limp at +33° with no brake, the boom swings back towards its equilibrium angle. It releases about 98 J, giving about 0.24 rad/s, which is **about 2.3 m/s at the nose**: more than twice the 1 m/s limit, over the congregation. Mitigations go to the CP2 memo:
   - shorting the motor phases on power loss (passive dynamic braking, which leaves manual override possible with a viscous feel);
   - the existing tilt lock (C2);
   - a power-off brake (which blocks manual override);
   - a lower top soft limit.
4. **Tilt sizing will dominate.** Worst-case tilt torque ≈ $J_\theta\alpha$ + friction + gravity = 172 + 20 + 331 ≈ **520 N·m** at +33° when balanced level, or about 410 N·m when balanced at 14°. That is about 2.5× the pan figure, and P3-4 sizes for it.

## P3-4 Drive sizing

### Part 1: axis requirements (output side)

The script is `cad/sizing/requirements.py` and its output is `P3_requirements.json`. It uses:

$$\tau_{peak} = J\alpha + \tau_f + \tau_g + \tau_{step},\qquad \tau_{design} = 1.4\,\tau_{peak}$$

- τ_f = 20 N·m per axis `[assumed]`.
- τ_step = 1.25 kg at the counterweight + 0.5 kg at the head = 76–80 N·m `[assumed, B-P2-13]`.
- The 40 % margin is `[assumed]`.

| Case | Pan peak / design | Tilt peak / continuous / design | Hand force at the rear handle |
|---|---|---|---|
| Model, base | 191 / 267 | 600 / 427 / 839 | Tilt hold **174 N**: not plausible |
| Model, upper band | 242 / 339 | 957 / 732 / 1340 | Tilt hold 305 N: not plausible |
| **Sizing: hand-bound, base J** | **191 / 267** | **357 / 185 / 500** | Pan 82 N; tilt hold 71 N |
| **Sizing: hand-bound, upper-band J** | **242 / 339** | **411 / 185 / 575** | Pan 104 N; tilt hold 71 N |

All torques are in N·m. Speed is ≤ 0.103 rad/s (0.98 rpm) on both axes, and the mechanical power is ≤ 40 W per axis. **Design targets: pan 340 N·m peak, tilt 575 N·m peak and 185 N·m continuous**, at ≥ 1 rpm (B-P3-11; the user chose the hand-operable bound on 2026-12-21).
