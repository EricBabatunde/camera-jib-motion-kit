# Camera Jib Motion Kit, Phase 3: Skeleton, kinematics, load sizing and control architecture

**Scope:**
- Build the master layout (skeleton) from the dimension register, and compute the kinematics, the mass model and the inertias.
- Size the pan and tilt drives at the worst pose, including the backdrive torque that manual override depends on.
- Prepare the CP2 decision memo (actuators, belts, sector, encoders, brake, pan range, power, stop category).
- This phase does **not** model detailed parts (Phase 4/5) and does **not** order hardware (Phase 10).

Blueprint sections used:
- §5.5 (load sizing), §3.2 (frames), §3.7 (`dimensions.yaml`) and Phase 3.
- L3: D-06 to D-14. L4: O4, O5, O6, O9, O16. L5: R5, R6, R10. Forward dependencies F-03, F-06, F-08, F-09. Assumptions A-03, A-04, A-06, A-07, A-08, A-09, A-10.

Also read:
- `docs/CP1_review.md` (§6, §7 and the outcome)
- `work/measure/P2_report.md` (Updates 6 and 7)
- `cad/params/dimensions.yaml` (revision 3)

**Status: not started.** The agent updates this line, the results (§8) and the diff states (§7) as the phase proceeds.

**Credentials:** none.

**Hard rules for this phase**
- **Tags.** Every number is tagged `[measured: video, grade X]`, `[datasheet p.N]`, `[assumed]` or `[calculated]` (state the source values). A value recalled from memory says "verify against datasheet".
- **No guessing.** Ask for any number you cannot trace. A jib dimension is read from `dimensions.yaml` only, never typed into a script.
- **Realism check on every load figure.** State what it means for a person: push force at the rear handle (≈ 2.34 m), speed at the hand, and the mass a crew handles. A figure that is not humanly plausible is flagged, not used.
- **Safety-critical (O9, R10).** Manual override must always remain possible. Report the backdrive torque at each axis, and the behaviour on power loss with the boom out of balance (A-03, ±80 N·m). Limits, E-stop and current limits live in the drives and the MCU, never only in a UI.
- **Decisions.** Present options, analysis and a recommendation. Record the user's answer, not the recommendation. A decision the user cannot make yet is deferred with a named trigger.
- **Diffs.** Every baseline change is a diff row (§7), shown and approved before it is applied.
- **Version control.** Commit at each stage gate and before bulk edits. Never commit videos, frames, proxies or COLMAP databases.
- **Memory.** WSL has 7.6 GB. Start Python with `ulimit -v 4000000` and two BLAS threads. Run one heavy job at a time.
- **Style.** British English, SI units, mm for geometry, LaTeX for control and physics maths.

---

## 0. Carry-in items (resolve first, in this order)

| # | Item | Why it blocks | Action |
|---|---|---|---|
| C1 | **Tilt and pan ranges and speeds used in services** (O6, F-06). Every clip shows the boom parked at about 34° nose-up, so the footage gives no range | P3-2, and the worst pose for P3-4 | Ask the user, who operates the jib: the lowest and highest boom angle, the pan sweep, and the fastest move used live. If unknown, keep O6's default (θ −30° to +45°, ±170°) `[assumed]` |
| C2 | **The ~150 mm disc on the tilt axis** (−x side): levelling pulley, brake disc or tilt lock? | It occupies the natural tilt-drive position (CP1 §7.2), and D-12 relies on "the existing lock" | Ask the user what it is and whether the jib has a tilt lock or brake |
| C3 | **Head and camera mass** (O4, F-03, A-04). The head envelope is 390 × 510 mm, grade D | It is the largest inertia term (≈ 10·L_f²) | Ask whether the head or camera model is known. Otherwise use 10 kg, with a 6 to 15 kg sensitivity band `[assumed]` |
| C4 | **Budget ceiling** (O16, F-08) | Cost is weighted in D-06 (G7) | Ask for a rough ceiling for the kit's drive hardware |
| C5 | **Sector clamp location.** The kingpost foot is at s = 189 mm and the spreader at 225 mm on the boom top. There is no bolt pattern near F | Sector radius and position (D-08) | Analysed in P3-1 and P3-5: below the boom at s = 0–200, on the rear arm, or on the boom sides. Decided at CP2 |

## 1. Decisions to close at CP2

| ID | Decision | Options | Recommended default and reason (to be confirmed by the user) |
|---|---|---|---|
| D-06 | Actuator | BLDC+FOC+planetary+belt; closed-loop stepper+belt; low-cost BLDC with open FOC; worm; integrated actuator | Scored in P3-5 on torque margin (≥ 40 %), backdrive torque, noise and cost. No default change until sizing is done |
| D-07 | Pan drive | Split belt ring on the pan disc (Ø163 mm, D); ring on the rotating upright; friction wheel | Belt ring, if the disc band holds a ring of r ≥ 150 mm. The ring radius sets the belt reduction |
| D-08 | Tilt drive | Omega belt on a clamp-on sector; capstan cable; gear sector; linear actuator | Omega belt on a clamped sector. **The reason text needs a diff**: there are no usable holes at F (A-08 refuted) |
| D-09 | Encoders | Motor encoder only; plus an absolute output encoder | Output encoder (belt compliance, true position at power-up) |
| D-11 | Power | Mains PSU; battery; both | Mains 48 V, if A-09 holds |
| D-12 | Tilt brake | None (balance + lock + manual lever); spring brake | Depends on C2 and on the power-off drift at ±80 N·m (P3-4) |
| D-13 | Pan range | ±170° with a cable loop; slip ring | ±170°, unless C1 shows more |
| D-14 | Stop behaviour | Controlled stop + 1 s hardware torque-off; immediate torque-off | Proposed here and closed in Phase 8. Size the deceleration torque for 2,600 kg·m² |

## 2. Analyses the agent produces

1. **Skeleton (P3-1).** `cad/params/skeleton.py` reads only `dimensions.yaml` and gives:
   - the floor datum, the pan axis, F (2029 mm), the tilt axis, L_f (9720, grade D) and L_r (2335);
   - the kingpost (1007 mm, foot at s = 189), the spreader (s = 225, half span 680), the counterweight bars and the levelling offsets (null: mark them as gaps);
   - a sheet of the side and plan views (PNG) and a layout STEP, with every value traced to its yaml key.
2. **Kinematics (P3-2).**
   - Range table, from C1.
   - Nose height and clearance against the 7.0–7.4 m parked nose.
   - A levelling check across θ (the head stays level within 0.5° `[assumed]`) for a parallelogram with equal pulleys (A-06). The levelling cable offset is unknown, so state the parameter used.
3. **Mass model (P3-3).**
   - Simplified bodies with densities: boom box sections, front box, kingpost, stays, counterweight (60–120 kg), head (C3), the blue box and cables.
   - Report the masses, the CoG and the inertia about F for pan ($J_\psi$) and tilt ($J_\theta$), with a ± band from the grades.
   - Compare the moment balance with P2-6 (140–280 kg·m against ≈ 220 kg·m in front). Do the quantitative 15 % test here (B-P2-07).
   - Report the CoG offset from the tilt axis, because it drives the imbalance across θ.
4. **Drive sizing (P3-4).** For each axis:

   $$\tau = J\alpha + \tau_f + \tau_{imb}(\theta)$$

   - Pan: $\alpha$ = 0.051 rad/s² `[assumed]`. Tilt: the same tip acceleration.
   - Worst pose: the extreme θ with the largest imbalance (±80 N·m, A-03).
   - Speed: 1 m/s tip speed `[assumed]`.
   - Reduction split: planetary × belt.
   - Reflected inertia ratio.
   - **Backdrive torque at the axis** (target ≤ 30 N·m `[assumed]`), from the gearbox backdrive efficiency and the motor cogging and drag `[datasheet]`.
   - Jam case: the torque limit that stops on a collision.
   - **Power-off drift**: with no brake and a ±80 N·m imbalance, how fast does the boom move against the backdrive friction? Express it as a hand force to hold it at the rear handle.
   - A margins table with ≥ 40 % torque margin `[assumed]`. The 60 %-of-continuous rule is in the blueprint's verification section.
5. **Hand check.** An independent hand calculation must agree with the script within 10 %.

## 3. Procedure

1. Ask the user C1 to C4, a few questions at a time, each with a recommendation. Record the answers in this package (§8) and as tags.
2. P3-1: skeleton script and sheet. Render it and look at it. Commit.
3. P3-2: kinematics and range table. Commit.
4. P3-3: mass model, inertia and balance test. Commit.
5. P3-4: collect the datasheets (blueprint Phase 3 documentation table: ODrive S1/Pro, moteus-x1/n1, CubeMars AK, planetary gearboxes, Gates/Optibelt HTD and GT guides, MT6835/AS5047P). Cite page numbers. Size the drives. Commit.
6. P3-5: CP2 decision memo `out/sizing/P3_sizing.md`. Present the decisions to the user and record their answers in L3.
7. Close-out (§4, prompt 6).

## 4. Prompts for the agent (paste one at a time in a new session from the project root)

**Prompt 1: carry-in interview.**
> Read CLAUDE.md, BLUEPRINT.md (Part I §5.5, Phase 3, Part II L3 to L5) and docs/P3_package.md §0. Ask me carry-in items C1 to C4, no more than three questions per message, each with your recommendation. Challenge any answer that is not humanly plausible. Record each answer in docs/P3_package.md §8 with its tag. Then list what you recorded and stop.

**Prompt 2: P3-1 skeleton.**
> Read docs/P3_package.md §2.1 and cad/params/dimensions.yaml. Write cad/params/skeleton.py. It reads only the yaml, and build() returns the layout points and axes. Write out/sizing/skeleton_sheet.png (side and plan views, labelled with yaml keys and values) and a layout STEP. Do not type any jib dimension into the script. Render the sheet, look at it, and fix any error. Commit. Then list the files and stop.

**Prompt 3: P3-2 kinematics.**
> Read docs/P3_package.md §2.2 and the C1 answer. Produce the range table, nose height and clearance, and a levelling error plot across θ (stating the cable-offset parameter used, since it is null in the yaml). Add them to out/sizing/P3_sizing.md. Commit and stop.

**Prompt 4: P3-3 mass model.**
> Read docs/P3_package.md §2.3. Build the simplified mass model with tagged densities and masses. Report J_psi and J_theta about F, the CoG and the imbalance across θ, each with a ± band from the yaml grades. Run the 15 % balance test against P2-6. Add the results to P3_sizing.md, each with a realism check (hand force, crew handling). Commit and stop.

**Prompt 5: P3-4 drive sizing.**
> Read docs/P3_package.md §2.4 and the Phase 3 documentation table. Fetch the datasheets and cite their page numbers; mark any value you recall from memory "verify against datasheet". For pan and tilt give: worst-pose torque, speed, the reduction split, reflected inertia ratio, backdrive torque at the axis, the jam torque limit, power-off drift with the hand-hold force, and a margins table. Do an independent hand check within 10 %. Add everything to P3_sizing.md. Commit and stop.

**Prompt 6: P3-5 CP2 memo and close-out.**
> Read docs/P3_package.md §1 and out/sizing/P3_sizing.md. Write the CP2 decision memo: for D-06 to D-13, give the options, the analysis, a recommendation and the reason; propose D-14. Ask me for each decision and record my answers (not your recommendations) in BLUEPRINT.md L3, but only after showing the diffs and getting my approval. Fill §8, and mark each §7 row Applied, Pending, Deferred or Rejected. Bump the revision, update L1, L4, L5 and L6 and the status line, and commit. List the remaining [assumed] items and the questions for Phase 4. Do not start Phase 4.

## 5. Acceptance criteria (CP2)

1. `skeleton.py` produces the sheet and a layout STEP, and every value traces to a yaml key. *Check: grep the script for numeric literals other than 0, 1 and unit factors.*
2. The sizing report gives $J_\psi$, $J_\theta$, the worst-pose peak torques, the speeds and the reductions, each tagged. *Check: read the report.*
3. A drive and motor candidate has ≥ 40 % torque margin `[assumed]`, using datasheet values with page numbers.
4. Backdrive torque ≤ 30 N·m `[assumed]` at each axis, or flagged with a design-around. Power-off drift is reported.
5. The hand calculation agrees with the script within 10 %.
6. D-06 to D-13 are Decided or Deferred with a trigger; D-14 is proposed.
7. The user signs off CP2.

## 6. Notes for later stages (do not act on them now)

- Phase 4:
  - The front boom looks like a closed box, not a lattice truss.
  - There are two cross bars.
  - Floor-level positions from IMG_4258 m0 frames after f300 carry up to 3.7° of local tilt; check them before modelling.
  - The upper tripod leg may be twin tubes.
- Phase 5: the sector clamp must clear the kingpost foot (s = 189), the spreader clamp (s = 225), the T-handle knob (s ≈ 240) and the Ø52 hole (s = 338).

## 7. Blueprint diffs

| ID | Section | Old | New | Reason | Affects custom instructions? | State |
|---|---|---|---|---|---|---|
| B-P3-01 | L4 O5 default | 50 kg at 1.5 m `[assumed]` | 60 to 120 kg at L_r 2.34 m `[measured: video, grade D]` (90 kg used) | Superseded by Phase 2 (A-05 closed) | No | Pending |
| B-P3-02 | L3 D-08 reason | "Zero backlash, quiet, uses existing holes" | "Zero backlash, quiet; the sector clamps on (no usable holes at F, A-08 refuted)" | Phase 2 finding | No | Pending |
| B-P3-03 | Phase 3 P3-2 | "tilt range and pan range from the footage (O6)" | "tilt and pan ranges from the operator's account (C1); the footage shows only the parked pose (32.5–36° nose-up)" | The footage cannot supply a range | No | Pending |

| B-P3-04 | L4 O6 default; operating range | θ from −30° to +45° `[assumed]` | Geometric envelope **−9.0° to +38.4°** `[calculated: skeleton.py]`: at −9.0° the 510 mm head touches the floor; at +38.4° the lower counterweight plates (Ø310) touch the floor. Operating soft limits to be chosen by the user inside this envelope | C1 confirmed the impossible default: at −30° the nose would be 2.8 m below the floor (my recommendation was not checked against the geometry) | No | Approved by the user; applied at close-out |

| B-P3-05 | L5 risks | n/a | R18: counterweight crush at the rear. At the +33° soft limit, the 60–120 kg plates are driven down to 147 mm above the floor. Mitigation: rear keep-out marking, a speed limit near the top of the range, a stall current limit, a Phase 11 test | Found in P3-2 kinematics | No | Pending |
| B-P3-06 | dimensions.yaml note; L4 | `level_pulley_dia_F` = 150 (the disc) | The disc is the tilt lock (C2); the levelling pulley size is unmeasured. A new open item for the levelling geometry (needed for SA5 in P4) | C2 answer | No | Pending (yaml note done) |

| B-P3-07 | §5.5 pan sizing; D-14 wording | J range 2,030 to 2,600 kg·m²; design point 160 N·m (B-P2-14) | $J_\psi$ ≈ 3,300 kg·m² (2,700 to 4,000) `[calculated: P3-3 mass model]`; peak ≈ 190 N·m (up to 225); design point set in P3-4 with a ≥40 % margin | The P3-3 mass model has a 48 kg aluminium boom (not a 25 kg truss) and a 127 kg counterweight for balance | No | Approved by the user 2026-12-21; applied at close-out |
| B-P3-08 | §5.5 tilt; A-03; SA62 row | Static imbalance ±80 N·m `[assumed]` (B-P2-13) | Tilt gravity torque $g(S_1\cos\theta - S_2\sin\theta)$ with the CoG ≈ 300 mm below the axis: −53 to +331 N·m balanced level, ±215 N·m balanced at 14°, plus ±80 N·m for the plate step and head error `[calculated]`; uncertainty dominated by the counterweight hang (194 to 476 N·m) | The pendulum effect of the hanging counterweight was not in the ±80 figure | No | Approved by the user 2026-12-21; applied at close-out |
| B-P3-09 | L5 risks; O9 | n/a | R19: power-off swing. A limp tilt drive at +33° lets the boom swing at up to ≈ 2.3 m/s at the nose. Mitigation options go to the CP2 memo (phase shorting, tilt lock, brake, soft limit) | P3-3 | No | Approved by the user 2026-12-21; applied at close-out |

| B-P3-10 | Forward dependency F-06 | "Footage, and the operator's own account (the user operates it)" | "An experienced operator contacted by the user (the user has not operated the jib); questions in `docs/operator_questions.md`. The footage shows only the parked pose" | The user stated on 2026-12-21 that they have not used the jib | Yes: the custom instructions' user profile should not imply operating experience | Pending |

| B-P3-11 | §5.5 tilt sizing basis; Phase 10 entry | n/a | Tilt drive sized on the **hand-operable bound**: gravity + plate step ≤ 165 N·m `[assumed]` (≤ ~70 N hold at the rear handle). Tilt peak 357–411 N·m, continuous 185 N·m, design 500–575 N·m. **Gate before Phase 10:** the operator answers (Q1–Q3) or a bench measurement of the real hold force confirm it; otherwise add a passive spring counterbalance or lower the top soft limit | The model's pendulum torque (331 N·m, 174 N hold) is not humanly plausible for hand operation; the counterweight hang h is grade D and sensitive (≈ 40 mm per degree) | No | Approved by the user 2026-12-21; applied at close-out |

| B-P3-12 | §5 safety architecture; SA64; D-14 | Hardwired E-stop "cuts drive power (STO)" | The selected drive (ODrive S1) has no STO and no SIL/PL rating. The hardwired E-stop opens a contactor on the motor DC bus, and normally-closed relays short the motor phases when de-energised (passive dynamic braking). Firmware disable remains an extra layer. A certified STO drive is outside the budget | ODrive S1 datasheet (no STO; only a configurable enable pin) | No | Pending (CP2) |

| B-P3-13 | L3 D-06, D-07, D-08, D-09, D-11, D-12, D-13, D-14 | Default (open) | **Decided (user, 2026-12-21; provisional until P3-6).** D-06: BLDC + FOC, all-belt (ODrive S1 + D6374 per axis; two 4:1 belt stages + 8M GT2 30 mm final stage; no planetary). D-07: split belt ring r ≈ 200 mm on the pan part, motor on the tripod top, quick-release tensioner. D-08: clamped sector r ≈ 300 mm on the +x side, clear of the tilt lock and kingpost; motor on the yoke 3-hole column. D-09: absolute output encoder per axis + motor encoders. D-11: **24 V** DC bus (was 48 V); source reviewed in P3-6. D-12: no spring brake; phase-short relays + existing tilt lock + top soft limit. D-13: pan ±170° with a cable loop. D-14: as B-P3-12 | CP2 answers (user accepted the recommendations "for now") | Yes: the CLAUDE.md decisions summary still says "BLDC + FOC + planetary + timing belt … open until CP2" | Pending (approve with close-out) |
| B-P3-14 | §9.0 phase table; Phase 3 stages and gate; Phase 4 and 5 entry | CP2 closes on the P3-5 memo; Phase 4 entry is CP1 (SA1 may start before CP2) | New stage **P3-6 full hardware review** before CP2 is signed: electronics (drives, MCU, host, encoders, relays, contactor, E-stop chain), motors, power (mains PSU, battery or mains + battery buffer), mechanisms (belts, pulleys, bearings, sector, ring, tensioners, guards), cabling and the safety chain, each with datasheet sources, cost against the US$1,500 budget, and the open verifications (S1 80 A at 24 V derating, 8MGT minimum teeth, S1 encoder inputs). **No STEP files (Phase 4 or 5) until CP2 is signed after P3-6** | The user: "Before we build the step files, I want us to go over all the electronics, motors, batteries, mechanisms, etc. before finalising" | No | Pending |
| B-P3-15 | L4 open items; A-09 | A-09 "Mains power is available at the jib position", Open | New **O18 power source**: mains PSU / battery / mains + battery buffer (ride-through, controlled stop on mains loss). Default: enclosed certified 24 V mains PSU `[assumed]`; closed in P3-6 | The user raised batteries; mains loss mid-move is a stop case (O9) | No | Pending |
| B-P3-16 | L4 O4, O5, O6, O9; L5 | O4 10 kg, O5 50 kg at 1.5 m, O6 ±170° / −30..+45, O9 open | O4: 10 kg (6–15) `[assumed]`, waiting on the operator. O5: closed by B-P3-01. O6: pan ±170°, tilt soft −5°..+33° inside the envelope −9.0°..+38.4° `[calculated]`, speeds 1 m/s nose; confirmation by the operator. O9: design closed by D-12/D-14 (backdrive ≈ 10 N·m tilt, phase-short drift ≈ 0.8 m/s at the nose `[calculated, ±50 %]`); proof stays in Phase 8 and 11. R5, R6, R10 updated with the P3 results | Phase 3 results | No | Pending |

The agent adds rows as the phase uncovers conflicts.

## 8. Results

*Filled in by the agent at close-out.*

| Check | Result |
|---|---|
| C1 ranges and speeds | User (2026-12-21): pan ±170°, nose speed ≤ 1 m/s `[assumed: blueprint defaults accepted by the user, who has not operated the jib; questions for an experienced operator in docs/operator_questions.md]`. Tilt: the first answer (−30° to +45°) was geometrically impossible (B-P3-04); the user then chose soft limits **−5° to +33°** inside the geometric envelope −9.0° to +38.4° `[calculated]` |
| C2 tilt-axis disc / lock | User (2026-12-21), after seeing the IMG_4258 f00764 crop: treat the ~150 mm disc as a **tilt lock** `[assumed: user judgement from video]`. The kit must clear it and leave it usable |
| C3 head and camera mass | User (2026-12-21): unknown; size for 10 kg with a 6 to 15 kg sensitivity band `[assumed]` |
| C4 budget | User (2026-12-21): **1,500** for the drive hardware of both axes (currency taken as US$, as proposed `[assumed]`) |
| Q-feel (P3-3) | User (2026-12-21): has not operated the jib; assume the boom **swings back to level** (pendulum) `[assumed]` until an experienced operator answers (`docs/operator_questions.md`) |
| Q-balance angle | Unknown; size for the **level-balance** case (−53 to +331 N·m, the larger torque) `[assumed]` |
| Tilt sizing basis | User (2026-12-21): hand-operable bound (B-P3-11) |
| 1 Skeleton traceable | Met. `skeleton.py` `build()` reads every jib value from `dimensions.yaml` and the ranges from `operating.yaml`; its only literals are maths constants (midpoint ÷2, unit vectors, array sizes), checked by an AST scan 2026-12-21 |
| 2 Sizing report | Met. `out/sizing/P3_sizing.md` sections P3-1 to P3-5, with the JSON outputs of `kinematics.py`, `mass_model.py`, `requirements.py` and `drivetrain.py` |
| 3 Torque margin | Met for D-06 A on the hand-operable basis (B-P3-11): beyond the 40 % design margin, tilt motor peak +12 % (3.91 of 4.40 N·m) and pan +27 % `[calculated; S1 80 A at 24 V to verify against the derating chart]`. Not met on the raw mass-model tilt case (839 N·m design); that case is gated before Phase 10 |
| 4 Backdrive and drift | Met: back-drive ≈ 10 N·m at the tilt output (≈ 4 N at the rear handle), target ≤ 30 N·m. Power-off drift with phase shorting ≈ 0.8 m/s at the nose in the hand-bound case `[calculated, ±50 %]`; R19 mitigated, proof in Phase 8 and 11 |
| 5 Hand check | Met: $J_\theta$ by hand 3,220 kg·m² (4 % from the script); τ(33°) by hand 331 N·m (matches) |
| 6 Decisions | User (2026-12-21): D-06 A all-belt S1 + D6374; D-11 24 V; D-12/D-14 approved (no spring brake, contactor + NC phase-short relays, controlled stop + 1 s timer); D-07, D-08, D-09, D-13 defaults accepted. The user added: "Before we build the step files, I want us to go over all the electronics, motors, batteries, mechanisms, etc. before finalising. For now, we go with the choices made" (B-P3-13, B-P3-14) |
| 7 CP2 sign-off | **Held.** Decisions recorded as provisional; CP2 is signed after the P3-6 hardware review (B-P3-14) |

## 9. Files

```
docs/P3_package.md              (this file)
cad/params/skeleton.py          new
out/sizing/P3_sizing.md         new
out/sizing/skeleton_sheet.png   new
out/sizing/skeleton.step        new
BLUEPRINT.md                    diffs at close-out only
```
