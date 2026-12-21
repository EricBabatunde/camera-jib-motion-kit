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

### Part 2: candidate drive trains

The script is `cad/sizing/drivetrain.py` and its output is `P3_drivetrain.json`. The targets are the hand-bound, upper-band J case: **pan 339 N·m peak; tilt 575 N·m peak and 185 N·m continuous**, at 0.103 rad/s. The final stage is an 8M GT2 belt on a clamped tilt sector (r = 300 mm `[assumed]`) or a pan ring (r = 200 mm `[assumed]`), driven by a 22-tooth pulley (pitch radius 28.0 mm).

**Sources:**
- ODrive S1 drive: 12–50.5 V; 40 A continuous with the heat spreader; 40–80 A peak, depending on bus voltage; no STO input; US$149 `[docs: ODrive S1 datasheet; shop]`.
- D6374 150 kV motor: Kt 0.055 N·m/A, 39 mΩ, 2.756 N·m continuous, 4.96 N·m peak for 3 s (model figures); US$119 `[docs: ODrive motors page; shop]`.
- ODrive NEMA 34 servo: rated 2.0 N·m at 20 A, Kt 0.095 N·m/A, 40 A peak for 3 s; US$249 `[shop; docs]`.
- StepperOnline EG34-G10-D13 gearbox: 10:1, 39 N·m maximum permissible, 15 arcmin backlash, 96 % efficient; US$94.79 `[vendor page]`.
- Applied Motion 23PL010 gearbox: 13.4 N·m nominal, 20.2 N·m maximum acceleration torque, 90 % efficient; US$811 `[datasheet p.1–2]`. **Over budget and too small.**
- CubeMars AK80-64 actuator: 48 N·m rated, 120 N·m peak; US$890–1,240 each `[retailer listings, verify]`. **Two of them exceed the budget.**
- Belt working tension per 25.4 mm of width: 8M GT2 1,690 N, 8M HTD 792 N, 5M GT2 712 N `[SDP/SI Synchronous Belt Data Summary 17611-T 3/07 p.1; basis: near-minimum pulleys, < 300 rpm]`.

| Candidate | Axis | Ratio N | Motor peak needed / available | Motor continuous needed / available | Motor rpm | Belt load → width | Backdrive at the output `[assumed drag]` |
|---|---|---|---|---|---|---|---|
| **A: all-belt (D6374 + S1; 4:1 × 4:1 × final)** | tilt | 171 | 3.91 / 4.40 N·m (+12 %) | 1.26 / 2.76 (+119 %) | 168 | 1,916 N → **30 mm 8MGT** | ≈ 10 N·m |
| | pan | 114 | 3.46 / 4.40 (+27 %) | 0.20 / 2.76 | 112 | 1,696 N → 30 mm 8MGT | ≈ 7 N·m |
| B: NEMA 34 servo + EG34 10:1 + final | tilt | 107 | 5.88 / 3.80 (**−35 %**) | 1.89 / 2.00 | 105 | as A | ≈ 9 N·m; **gearbox 56 > 39 N·m** |
| B′: B + a 3:1 belt stage | tilt | 321 | 2.06 / 3.80 (+84 %) | 0.66 / 2.00 (+201 %) | 316 | as A | ≈ 30 N·m; gearbox 20 N·m |
| | pan | 214 | 1.83 / 3.80 (+108 %) | 0.11 / 2.00 | 210 | as A | ≈ 20 N·m; gearbox 18 N·m |

The margins in brackets are on top of the 40 % design margin already in the targets. The 4.40 N·m peak for the D6374 assumes the S1's 80 A peak, which needs a bus voltage below 48 V (see below).

**Reading:**
- **A (all belt)** meets both axes with the cheapest hardware (about US$270 per axis for drive and motor). It has no gear backlash, back-drives at about 10 N·m (manual override ≈ 4 N at the rear handle) and is the quietest option. Its 12 % peak margin on tilt depends on the S1 delivering 80 A. That only holds at a lower bus voltage, so the **S1 derating curve must be checked** (it is an image on the datasheet). A **24 V bus** gives the 80 A and still allows a motor speed of more than 2,800 rpm, far above the 168 rpm needed.
- **B′** has more torque margin but back-drives at about 30 N·m (at the limit of the ≤ 30 N·m target). It has 15 arcmin of gearbox backlash, divided by the belt stages, and costs about US$95 + US$100 more per axis.
- **B** fails tilt. **The AK80-64 is over budget.**

**Indicative budget for A, both axes:** 2 × (S1 + D6374) ≈ US$536. Add belts, pulleys, shafts and bearings at about US$150 per axis `[assumed]`, two output encoders at about US$30 each `[assumed]` and the sector and ring stock at about US$150 `[assumed]`. **Total about US$1,000–1,100**, within US$1,500. The PSU and enclosure are extra.

**Safety findings:**
1. **The S1 has no STO input** and no SIL/PL rating; it has only a configurable enable pin. The hardwired E-stop must therefore **open a contactor on the motor DC bus**, with normally-closed relays that **short the motor phases** when de-energised. Firmware enable and torque-off stay as additional layers. Mains-side wiring is done by a qualified person. A certified STO drive costs more than the whole budget.
2. **Phase shorting as passive braking** on power loss or E-stop. $b_{out} \approx (K_t^2/R_\phi)N^2\eta$ ≈ 1,950 N·m·s/rad on tilt `[calculated, approx. ±50 %]`. At the hand-bound gravity torque (165 N·m) a limp boom drifts at about 0.085 rad/s (about 0.8 m/s at the nose), against about 2.3 m/s free (R19). With the model's 331 N·m it would be about 1.6 m/s. This is combined with the tilt lock (C2) and a soft top limit.
3. **Manual override** with the drives disabled and phases open: about 4–13 N at the rear handle `[assumed drag]`, plus the jib's own gravity torque. With phases shorted it is viscous: about 0.08 rad/s takes the full 165 N·m.
4. **Reflected inertia ratio** is J/N² ≈ 0.16 kg·m² at the motor, against about 1e−4 kg·m² of rotor (not stated; `[assumed]`). This is a load-dominated, compliant drive, so control needs the output encoder and jerk limits (R6).

## P3-5 CP2 decision memo

Each row is a recommendation, not a decision. The user's answer is recorded in BLUEPRINT.md L3.

| ID | Decision | Options | Analysis | Recommendation |
|---|---|---|---|---|
| D-06 | Actuator | A: BLDC + FOC, all-belt (S1 + D6374, 4:1 × 4:1 × final); B′: NEMA 34 servo + 10:1 planetary + 3:1 + final; integrated AK80-64; closed-loop stepper; worm | A meets both axes within budget. It back-drives at about 10 N·m, has no gear backlash and is the quietest. B′ has more torque margin but back-drives at about 30 N·m, has 15 arcmin of backlash and costs more. AK80-64 is over budget. Steppers and worms fail on manual override and noise | **A**. This changes the D-06 default from "planetary ~10:1 + belt" to "two belt reduction stages + final belt" (diff) |
| D-07 | Pan drive | Split 8MGT ring (r ≈ 200 mm) clamped to the rotating pan part, motor on the tripod top, quick-release tensioner; friction wheel | The ring needs 1.7 kN of belt tension → 30 mm 8MGT. The clamp seat is the Ø163 disc (grade D) or the rotating upright (P5) | **Keep the default**; ring radius fixed in P5 |
| D-08 | Tilt drive | Clamped sector (r ≈ 300 mm), open-ended 8MGT 30 mm omega drive; capstan; gear sector | No holes at F, so the sector clamps on (B-P3-02). The kingpost foot is at s 189 and the spreader at 225 on top; the tilt lock disc is on the −x side. So the sector goes **under or beside the boom on the +x side**, with the motor on the yoke's 3-hole column | **Keep the default**; exact placement in P5 |
| D-09 | Encoders | Motor only; plus an absolute output encoder (MT6835 / AS5047P class) | The belts are compliant and the load inertia dominates (R6). True position at power-up is needed for the soft limits | **Output absolute encoder + motor encoder** (the S1's encoder options to be verified against its datasheet) |
| D-11 | Power | 48 V mains PSU; **24 V** mains PSU; battery | The S1's 80 A peak is only available at a lower bus voltage. 24 V gives more than 2,800 rpm of headroom against 168 rpm needed, is safer to touch (SELV) and PSUs are cheaper | **24 V DC from an enclosed, certified PSU** (changes the D-11 default: diff). Mains wiring by a qualified person |
| D-12 | Tilt brake | Spring-applied power-off brake; none + passive measures | A spring brake blocks manual override with the power off. Phase-short relays limit a limp boom to ≈ 0.8 m/s at the nose (hand-bound case); the existing tilt lock holds when parked | **No spring brake**: phase-short relays, the tilt lock, and a top soft limit; review after the operator answers (B-P3-11 gate) |
| D-13 | Pan range | ±170° with a cable loop; slip ring | No operator data yet; the default is cheaper | **±170°**; confirm with the operator (Q7) |
| D-14 (proposed) | Stop behaviour | Controlled stop then torque-off; immediate torque-off | The S1 has no STO. E-stop: a hardwired loop opens the DC-bus contactor, and NC relays short the phases (passive braking). Faults and link loss: a controlled stop at the jerk-limited deceleration, then disable, with a hardware timer forcing torque-off after 1 s `[assumed]` | **Propose as stated**; closed in Phase 8 |

**Also for the blueprint (diffs at close-out):**
- §5.5 and SA62: tilt and pan design values (B-P3-07, -08, -11).
- E-stop architecture without STO (new diff B-P3-12).
- D-06 and D-11 default changes.
