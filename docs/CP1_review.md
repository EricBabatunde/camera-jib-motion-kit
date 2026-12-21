# CP1 review: dimension register (end of Phase 2)

**Blueprint revision:** 1.2 · **Register:** `cad/params/dimensions.yaml` revision 2 · **Evidence:** `work/measure/P2_report.md` (updates 1 to 5)

CP1 needs your explicit sign-off. This pack gives the gate status against the Phase 2 exit criteria (§9), the register, the findings that change the baseline, and the proposed blueprint diffs. Nothing in the blueprint has been changed yet.

## 1. Gate status (Phase 2 exit criteria)

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Every needed dimension (P2-1) has an entry with value, grade, method, frames and uncertainty | **Met for the measurable entries**: 50 of 56 filled at register rev 3 (was 19). The 6 still empty cannot be measured from video: head_mass, the shaft (hidden), the levelling cable spacing (in the cable bundle), the box front and segment lengths (no joint visible) and the end plate (no plate visible). Each carries a reason and a bound | Register; P2 report Updates 6 and 7 |
| 2 | IF-05 and IF-06 dimensions at grade B or better, or flagged with a design-around | **Met by flagging.** No interface dimension reaches B. Each has a design-around (§3) | Diffs B-P2-05, B-P2-06 |
| 3 | At least three independent scale references agree within 3 % | **Met.** Phone height in 4255 and in 4258 (via the dolly link), the woman, and the 25 mm counterweight bar agree within 2.7 %. The chairs were rejected (seating floor lower than the jib floor) | Update 4; bar in update 5 |
| 4 | Balance cross-check (P2-6) within 15 % | **Not testable as written.** The front masses (head, truss) are not measurable from video. Bounded check: counterweight moment 140 to 280 kg·m against about 220 kg·m in front `[assumed]` → consistent | Diff B-P2-07 |
| 5 | User has reviewed and accepted the register | Pending | This pack |

**Correction to my earlier message.** I said the open items were modelling-only. Most of the 37 empty entries are dolly, tripod and fulcrum details for the SA1/SA2 CAD (Phase 4). Several of them are targeted at grade A or B, and the IMG_4258 orbit model is good enough to measure them. None of them is needed for the Phase 3 drive decision (CP2). The interface items that are open (boom section at F, yoke gap) are covered by design-arounds.

## 2. Register (revision 2)

| Section | Key | Value | Unit | Grade (target) | Uncertainty | Source |
|---|---|---|---|---|---|---|
| skeleton | F_height | 1920 | mm | C (B) | +-85 mm (scale 4.2 %; pick <2 mm) + identification risk | IMG_4258 |
| skeleton | L_f | 9720 | mm | C (C) | ±800 mm | IMG_4257, IMG_4254 |
| skeleton | L_r | 2335 | mm | C (B) | +-160 mm (scale 5.1 %, F proxy offset) | IMG_4257, IMG_4255 |
| skeleton | tilt_pan_offset | 23 | mm | D (B) | +-20 mm | IMG_4258 |
| sa1_dolly | frame_length | 992 | mm | C (A) | +-45 mm (scale 4.2 %) | IMG_4258, IMG_4255 |
| sa1_dolly | frame_width | 944 | mm | C (A) | +-45 mm (scale 4.2 %) | IMG_4258, IMG_4255 |
| sa1_tripod | crown_height | 1586 | mm | D (A) | +-70 mm | IMG_4258 |
| sa2_fulcrum | pan_base_dia | 174 | mm | C (B) | +-8 mm (scale 7 mm, edge blur ~2 mm) | IMG_4258 |
| sa2_fulcrum | pan_rot_band_dia | 163 | mm | D (B) | +-10 mm | IMG_4258 |
| sa2_fulcrum | pan_rot_band_height | 1670 | mm | D (B) | +-70 mm | IMG_4258 |
| sa2_fulcrum | yoke_plate_w | 80 | mm | C (B) | +-8 mm | IMG_4258 |
| sa2_fulcrum | yoke_hole_pattern | n_holes 3, pitch 52.3, top_bolt_to_first 65.5, on_centreline True, hole_dia_approx 6.5 | mm | C (B) | pitch +-3 mm; hole dia +-3 mm (grade D) | IMG_4258 |
| sa3_boom | box_h_at_rear | top_face_flat 123, top_face_incl_facets 153 | mm | D (B) | +-20 mm | IMG_4257 |
| sa3_boom | hole_pitch | rear_top_triangle [51.6, 53.8, 80.5] | mm | C (B) | +-4 mm | IMG_4257 |
| sa4_counterweight | bar_dia | 25 | mm | C (B) | +-3 mm | IMG_4255 |
| sa4_counterweight | bar_length | 796 | mm | D (B) | ±120 mm | IMG_4254, IMG_4255 |
| sa4_counterweight | bar_positions | upper_to_lower_bar 293, upper_bar_below_F 1505 | mm | D (B) | +-30 mm | IMG_4257 |
| sa4_counterweight | plate_od | large 310 | mm | D (B) | +-30 mm (plate depth vs bar end) | IMG_4255 |
| sa4_counterweight | plate_count_mass | upper_bar 4, lower_bar 8-9, total 12-13, mass_kg_range [60, 120] | kg | D (B) | mass +-35 % | IMG_4255 |

**Empty entries (target grade):**

- **skeleton:** kingpost_height (C), spreader_from_F (C), spreader_half_span (C), level_cable_offset (B), level_pulley_dia_F (B), tilt_range (C)
- **sa1_dolly:** frame_tube_w (B), frame_tube_h (B), frame_top_height (A), caster_wheel_dia (A), caster_wheel_width (B), caster_swivel_offset (B), leg_socket_positions (B)
- **sa1_tripod:** leg_od_upper (B), leg_od_lower (B), foot_radius (A), collar_heights (C)
- **sa2_fulcrum:** yoke_plate_t (B), yoke_plate_h (B), yoke_gap (B), tilt_shaft_dia (B), kingpost_od (B), blue_box_size (B)
- **sa3_boom:** box_w_at_F (B), box_h_at_F (B), box_facet (C), hole_dia (B), IF06_holes_at_F (B), box_front_length (C), truss_section (C), truss_segment_lengths (C), spreader_od (C), stay_dia (D)
- **sa4_counterweight:** end_plate_size (B)
- **sa5_head:** head_envelope (D), head_mass (D), nose_bracket (D)

## 3. Findings that change the baseline

1. **The jib is about twice as long as assumed (A-05).** It has a front arm of 9.72 m, a rear arm of 2.34 m, and a counterweight of 60 to 120 kg. The first-pass pan inertia rises from about 510 to **about 2,300 kg·m²** `[assumed masses]`, and the peak axis torque from about 100 to **about 150 N·m** for the same 0.5 m/s² tip acceleration. The tip-speed limit of 1 m/s now means about 1 rpm at the axis.
2. **F is at 1920 mm, and the pan and tilt axes intersect** within 23 ± 20 mm.
3. **Pan interface (IF-05).** The head has a round flange of Ø174 mm (1.62 to 1.64 m) and, above a groove I read as the bearing split, a Ø163 mm disc (1.65 to 1.68 m, only about 35 mm tall). The rotating yoke upright (80 mm face, box section at least 140 mm deep) is the alternative clamp surface.
4. **Tilt interface (IF-06).** I found no hole row on the boom at F, which refutes the boom-hole part of A-08. Instead, the **stationary-in-tilt yoke upright has three existing holes** (about Ø6.5 mm, 52.3 mm pitch, on the centreline, 65.5 mm below the axle bolt). This is a ready mount for the tilt motor bracket, with no drilling. The sector on the boom needs a clamp saddle with a wide adjustment range.
5. **Possibly a single upright, not a two-sided yoke.** The tilt bolt head is about 87 mm from the pan axis. The far side is never seen.
6. **The boom moved during IMG_4255.** Rear-boom points reproject 10 to 12 px off there. A new rule follows: accept a boom triangulation only if its residual is under 4 px and its ray angle is at least 5°.

## 4. Proposed blueprint diffs (not applied)

| ID | Section | Old | New | Reason | Affects custom instructions? |
|---|---|---|---|---|---|
| B-P2-01 | §5.5 load budget; D-14 wording | $J_\psi$ ≈ 510 kg·m² (10·5² + 50·1.5² + 150); ≈ 100 N·m peak; ω ≤ 0.2 rad/s. D-14: "a coasting 500 kg·m² boom" | $J_\psi \approx 10\cdot9.72^2 + 90\cdot2.34^2 + 25\cdot9.72^2/3 + 80 \approx 2{,}300$ kg·m² (range 2,170 to 2,500 for 60 to 120 kg of counterweight); $\alpha = 0.5/9.72 = 0.051$ rad/s², $\tau \approx 118 + 20 \approx 140$ N·m → **design point 150 N·m peak**; ω ≤ 0.10 rad/s (≈ 1 rpm). Tilt: same order of inertia, plus ±30 N·m imbalance `[assumed]` (to be re-checked in P3-3). D-14: "a coasting 2,300 kg·m² boom" | Measured arm lengths and counterweight (P2) | No |
| B-P2-02 | §11 A-05 | Counterweight ≈ 50 kg at $L_r$ ≈ 1.5 m; $L_f$ ≈ 5 m. Open | Superseded by measurement: $L_f$ 9.72 m (C), $L_r$ 2.34 m (C), counterweight 60 to 120 kg (D, masses `[assumed]`). **Closed** | P2 results | No |
| B-P2-03 | §11 A-07 | Rotating part offers a clampable band. Open | Partly verified: Ø163 mm disc, about 35 mm tall, at 1.65 to 1.68 m (D); alternative is the rotating upright (80 × ≥140 box). Open until CP2 | P2 results | No |
| B-P2-04 | §11 A-08 | Existing bolt holes at the boom fulcrum section can take a sector clamp. Open | **Refuted** for the boom at F (no hole row found). New: tilt motor bracket on the existing 3-hole column of the yoke upright; sector clamped to the boom with a saddle, adjustable over the unknown section | P2 results | No |
| B-P2-05 | §7 IF-05; §L4 O1 | BLOCKER (O1): geometry unknown until Phase 2 | Flagged with a design-around: split ring for Ø163 ±10 mm at 1.645 to 1.68 m, **or** a clamp on the rotating upright; choose at CP2. O1 → Partly resolved (design-around), still open until P5-1 | P2 results | No |
| B-P2-06 | §7 IF-06; §L4 O2 | BLOCKER (O2): geometry unknown until Phase 2 | Flagged with a design-around: motor bracket on the yoke hole column (3 × ~Ø6.5 mm, pitch 52.3 mm, slotted for ±3 mm); sector saddle clamp sized for a box section 100 to 200 mm `[assumed range]`. Boom section at F stays open (Phase 4, from IMG_4256/4260 if they can be linked). O2 → Partly resolved | P2 results | No |
| B-P2-07 | §9 Phase 2 exit criterion 4; P2-6 | Balance cross-check within 15 % | Bounded consistency check at Phase 2 (front masses are not observable); the 15 % test moves to P3-3, using the CAD mass model with the head mass `[assumed]` | Not testable from video | No |
| B-P2-08 | §9 Phase 2 exit criterion 1 | Every needed dimension has an entry | **Option A (recommended):** keep the criterion. Before CP1 closes, fill the dolly, tripod and fulcrum items measurable from IMG_4258 (about 15 entries). **Option B:** entries needed for Phase 3 and the interfaces are required at CP1; the remaining SA1 to SA5 modelling entries are measured on demand in Phase 4 (P4-n), with the same provenance rules | 37 empty entries | No |
| B-P2-09 | §L5 risks | n/a | **R17:** the jib moved during a clip, so multi-view triangulation of moving parts is invalid. Trigger: residual > 4 px with good picks. Mitigation: residual and ray-angle (≥ 5°) gates; use a static clip; flag in the clip map. Phase 2 and Phase 4 | Found in IMG_4255 | No |
| B-P2-10 | §L4 open items | n/a | **O17:** single upright or two-sided yoke at F (far side unseen). Default: the kit mounts on the near side only; SA2 modelled with a single upright and flagged. Closes at Phase 4 (P4-3) | Finding 5 | No |
| B-P2-11 | §L6 results | n/a | Rows P2-1 to P2-7 and CP1 with evidence links (P1-3 closed: detail frames were extracted on demand, including the IMG_4258 bridge set) | Gate record | No |
| B-P2-12 | Header, §L1 | Revision 1.2; Phase 2 in progress | Revision 1.3; Phase 2 passed (CP1) or held, depending on your decision | Gate record | No |

## 5. Decisions needed from you

1. **Criterion 1:** Option A (fill about 15 measurable dolly, tripod and fulcrum entries first, then close CP1) or Option B (close CP1 now; the remaining modelling dimensions are measured on demand in Phase 4).
2. **Approve, edit or reject diffs B-P2-01 to B-P2-12.**
3. **Accept the register** as it stands, apart from whatever criterion 1 adds.

## 6. After review (2026-12-21)

The user chose option A, approved diffs B-P2-01 to B-P2-12 (applied in blueprint revision 1.3), and accepted the register. CP1 is held until the measurable SA1/SA2 entries are filled.

### Realism check of the load figures (the user requires human-plausible values)

| Figure | Value | What it means for a person | Verdict |
|---|---|---|---|
| Pan inertia | ≈ 2,300 kg·m² | Comparable to swinging a 90 kg counterweight 2.3 m out against a ~10 kg head 9.7 m out | Plausible for a ~10 m jib |
| Pan torque for 0.5 m/s² at the nose | 118 N·m + 20 N·m friction | About **60 N push** at the rear handle (≈ 2.3 m): a firm but normal push | Plausible |
| Tip speed limit | 1 m/s at the nose | About 0.24 m/s at the operator's hand (a slow walk); 5.9 °/s at the axis | Plausible for live shots |
| Balance (P2-6) | Counterweight moment 140 to 280 kg·m against ≈ 220 kg·m in front | 90 kg × 2.34 m ≈ 210 kg·m against 10 kg × 9.72 m + 25 kg truss × 4.86 m | Consistent |
| **Tilt imbalance allowance** | **±30 N·m `[assumed]`** | Only **0.3 kg at the nose**. The smallest standard plate step (1.25 kg at 2.34 m) is already **29 N·m**, so a crew cannot balance more finely than this | **Optimistic. Proposed diff B-P2-13 below** |

### Proposed diff (not applied, needs approval)

| ID | Section | Old | New | Reason | Affects custom instructions? |
|---|---|---|---|---|---|
| B-P2-13 | §5.5 tilt; A-03 | Static imbalance ±30 N·m `[assumed]` | ±80 N·m `[assumed]` design allowance: one 1.25 kg plate step at 2.34 m (29 N·m) plus 0.5 kg of head-side error at 9.72 m (48 N·m). Manual override at this imbalance is about a 35 N push at the rear handle | A real crew balances in plate steps; the old figure is finer than achievable | No |

## 7. Closing CP1 (register rev 3)

The six measurement workers filled 31 entries, so 50 of 56 are now filled. The six empty entries cannot be measured from video (§1, criterion 1). The full detail and the per-entry realism checks are in P2 report Updates 6 and 7.

### Findings that matter for the kit

1. **IF-06: there is no bolt pattern on the boom near F.** There is only one Ø52 lightening hole, at s = 338 mm. The tilt sector must clamp on, as the B-P2-06 design-around already says. Two features crowd the clamp zone: the kingpost foot sits on the boom top at s = 189 mm and the spreader at 225 mm. A clamp at s = 0–200 must stay below or beside them, or move to the rear arm. This is decided in P3.
2. **A ~150 mm disc sits on the tilt axis (−x side).** It could be a levelling pulley or a brake. It occupies the natural position for the tilt drive, and its function must be confirmed before CP2.
3. **O17 is answered: the yoke is two-sided.** The inner gap is 149 mm, against a boom of 145 × 152 mm at F, so about 2 mm each side.
4. **L_f fails the ray-angle gate** (0.48°). It is downgraded from C to D, ±800 mm. See B-P2-14.
5. **IMG_4258 m0 bends round its orbit** by up to 6.7°. This explains the 93 mm pan-axis offset and the −11° boom yaw. Against the local floor, F_height would be 2029 mm instead of 1920 (decision below).
6. **The front boom looks like a closed box, not a lattice truss.** There are two lateral cross bars, one near F and one near the nose.

### Proposed diff (not applied, needs approval)

| ID | Section | Old | New | Reason | Affects custom instructions? |
|---|---|---|---|---|---|
| B-P2-14 | §5.5 pan sizing | J ≈ 2,300 kg·m² (range 2,170 to 2,500); design point 150 N·m peak | J ≈ 2,300 kg·m² (range **2,030 to 2,600**, from L_f 9720 ± 800 at grade D); peak 124 to 153 N·m at α = 0.051 rad/s²; **design point 160 N·m peak** | L_f fails the ray-angle gate (0.48°), so its uncertainty widens. The upper end of J exceeds 150 N·m. 160 N·m covers it, and it is still about a 70 N push at the rear handle (160 N·m ÷ 2.34 m) for manual override | No |

### Decisions needed to close CP1

1. **F_height:** keep 1920 mm (transferred floor; the IMG_4257 check gives 1942 ± 140) or change to 2029 mm (local floor, with the yoke column vertical within 0.86°). Recommendation: **2029 ± 120 mm, grade C**. The local vertical is confirmed by two independent features. The ±120 mm covers the scale drift that cannot be checked. F_height does not drive the pan or tilt torque. It affects only the nose height and the clearance.
2. **Approve or reject B-P2-13** (tilt imbalance ±80 N·m) **and B-P2-14** (pan design point 160 N·m).
3. **Sign off CP1** on register rev 3.

### CP1 outcome (2026-12-21)

The user signed off CP1 on register rev 3 and made these decisions:
- F_height is 2029 mm (local floor), grade C, ±120 mm. The rev 2 value of 1920 mm is logged.
- B-P2-13 is approved and applied: the tilt imbalance allowance is ±80 N·m.
- B-P2-14 is approved and applied: the pan J range is 2,030 to 2,600 kg·m², and the design point is 160 N·m.

Both diffs are applied in blueprint revision 1.4, together with B-P2-15, which records the gate. O17 is closed: the jib has a two-sided yoke.

Still open: crown_height and pan_rot_band_height also rise by about 110 mm under the local floor (candidates 1701 and ~1780 mm). They are left unchanged until the user decides.
- Follow-up decision (user, 2026-12-21): crown_height is now 1701 mm and pan_rot_band_height is now 1779 mm, both against the local floor and both ±100 mm. The old values, 1586 and 1670 mm, are logged in the register.
