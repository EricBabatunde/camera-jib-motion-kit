# Camera Jib Motion Kit Blueprint - System Architecture

**Revision:** 1.5 | 2026-12-21 | **Status:** Phases 0, 1 and 2 passed; CP1 signed off (register rev 3). Phase 3: P3-1 to P3-5 done, CP2 decisions recorded as provisional; **P3-6 hardware review next; CP2 held; no STEP files until CP2** (B-P3-14)
**Binding reference** for all CAD, measurement, simulation, electronics, firmware, software and test work on the project. Part I is the baseline and changes only through diffs. Part II is the living state.
**Custom instructions last reviewed at revision:** 1.5 (the custom instructions live in `CLAUDE.md` in the project root)
**Primary domain:** general mechatronics. **Attached domains:** mechanical (reverse-engineered CAD and retrofit hardware), simulation (SolidWorks Motion, load sizing), robotics (closed-loop motion control), embedded/firmware, software/service (network control), PCB (only if a custom board is needed).
**Strictness profile:** Standard, with Pushback = Strict and Independent verification = Strict for safety-critical items (see §2.3). Confirmed by the user (D-16).

A church uses a large manual camera jib: a square dolly on casters, a heavy tripod, a faceted grey boom with a kingpost and stays, rear counterweight plates, and an existing motorised L-shaped remote head at the nose. Moving the boom by hand during live services is stressful and gives jerky shots. This project first rebuilds the jib as a parametric 3D model from video alone, then designs a **bolt-on motion kit** that motorises the boom's **pan (swing)** and **tilt (up/down)**. The kit offers smoothed joystick control, presets and keyframed moves, manual override, and network control. The existing remote head is not touched. **The most important constraint: there are no drawings and no further site access, so every dimension comes from ten phone videos.** The kit must therefore tolerate dimensional error and fit by clamping, not by machining to measured sizes.

---

## PART I: BASELINE

### 1. Purpose, goals and non-goals

**Goals**

| ID | Goal | Success measure |
|---|---|---|
| G1 | Parametric 3D model of the existing jib, built from video | One STEP AP214 file per part (single solid, named, coloured) plus sub-assembly and top-level STEP files. SolidWorks opens each part as a part. FeatureWorks recognises the base features of prismatic and turned parts. The CAD wireframe reprojected into COLMAP-registered frames lands within the grade tolerance (§3.4) |
| G2 | Dimension register with provenance | Every dimension in `cad/params/dimensions.yaml` has a value, method, source frames, ± uncertainty and grade A to D |
| G3 | Retrofit motion kit for boom pan and tilt, designed in CAD against the jib's real interfaces | Kit parts clamp to existing features or use existing holes only. Interference-free across the full pan and tilt range. Slots absorb ±10 mm `[assumed]` of dimensional error |
| G4 | Motion study and drive sizing | Axis torque and speed from CAD mass properties, confirmed in SolidWorks Motion. Peak required torque ≤ 60 % `[assumed]` of the chosen drive's continuous output torque |
| G5 | Control system | Smoothed joystick, presets, keyframed moves, teach-by-hand, manual override and network control all demonstrated on the real jib (Phase 11) |
| G6 | Safe commissioning in the church | E-stop, limits, link-loss stop and hold-to-run proven by test before any motion over people (Phase 11 gate) |
| G7 | Affordable for a church that can already afford a jib (B-P0-01) | Kit hardware cost (excluding labour and the existing jib) at or below the budget ceiling in O16, default USD 1,500 `[assumed]`. Cost is a weighted criterion in every CP2 drive/electronics decision |

**Non-goals (deliberately out):**
- Motorising or replacing the remote head, zoom or focus.
- Motorised dolly travel or telescoping.
- Structural redesign of the jib.
- Unlimited pan rotation (default; see D-13).
- Product certification for sale.
- A bill of materials inside this blueprint.

**First usable result:** a reviewed dimension register (Gate CP1) and the skeleton layout with a first-pass load sizing (Gate CP2). These are enough to choose motors and start kit design.

**The user:** an engineer fluent in SolidWorks (FeatureWorks, Motion), with the full SolidWorks suite on Windows. They want the jib automated and the model rebuildable in SolidWorks. They are comfortable delegating scripting, CadQuery and photogrammetry to the assistant, and want to discuss control-system choices as the model develops.

### 2. How to use this blueprint

#### 2.1 Reading order
Read Part I (baseline), then Part II (living state: decisions, open items, results), then the package for the current stage, if one exists. A fresh chat starts by reading `CLAUDE.md` and this file, then checking §9's overview table for the current phase.

#### 2.2 Phases, stages and gates
- Phases are numbered 0 to 12 (§9). Stages are `P-n` (e.g. P2-3).
- Three named user checkpoints sit on phase gates:
  - **CP1**: dimension register review (end of Phase 2).
  - **CP2**: control decisions and drive choice (end of Phase 3).
  - **CP3**: CAD flag batch (end of Phase 6).
- A phase does not start until its entry criteria hold.
- Phases 4 to 6 may overlap, part by part, once CP2 has passed. Phase 4 may start on SA100 before CP2, because the dolly does not depend on drive choice.

**Re-entry:** when a value in `dimensions.yaml` or a drive choice changes after a phase has passed, follow the change-impact matrix (L7). Rerun the dependent builds and checks, and record the rerun in the results log (L6).

#### 2.3 Strictness table

| Knob | Setting |
|---|---|
| Gates | Gate per phase; the user confirms CP1, CP2, CP3 and every Phase 8 to 12 gate |
| Acceptance criteria | Measurable criteria per stage |
| Tagging | Tags on every number |
| Independent verification | **Strict for safety-critical items**: limits, E-stop and failsafe are verified by a test separate from the code under test. Generated STEP files are verified by re-import (§9 Phase 4) |
| Diff approval | Every diff is shown and waits for approval |
| Change tracking | Revision log, diff register, decision register and change-impact matrix |
| Pushback | **Strict**: safety blockers must clear before the dependent phase starts; other blockers are tracked as open items |
| Version control | Required. Commit at every gate and before any bulk automated edit |
| Re-entry rules | Written for every phase (§9) |

### 3. Conventions

#### 3.1 Units
- SI with millimetres for geometry: mm, kg, N, N·m, kg·m², s.
- Angles: degrees in the UI, CAD and documents; radians in control maths.
- Never mix units in a single register.

#### 3.2 Frames and signs
- **World frame W**:
  - Origin on the floor directly below the pan axis.
  - $+Z$ up.
  - $+X$ horizontal along the boom toward the camera when pan $\psi = 0$.
  - $+Y = Z \times X$ (to the left, looking toward the camera).
- **Pan angle** $\psi$: rotation about $+Z$, positive counter-clockwise seen from above.
- **Tilt angle** $\theta$: positive nose-up; $\theta = 0$ is the boom centreline horizontal.
- **Fulcrum point F**: the intersection of the pan axis and the tilt axis (or the closest point between them; record the offset if they do not intersect).
- **Arm lengths**:
  - $L_f$: from F to the head mounting axis.
  - $L_r$: from F to the counterweight bar axis.
- **Part frames** follow the drawing-to-cad modelling rules: a turned part's axis is on $Z$; a plate is in $XY$ with thickness on $+Z$.

#### 3.3 Tags
- **Hardware and physical values**:
  - `[measured]` with tool and date.
  - `[datasheet p.N]`.
  - `[assumed]`.
- **Video-derived dimensions** use `[measured: video, grade X]`, where X is the grade in §3.4. They count as measured, but the grade says how far to trust them.
- **Software values**: `[benchmarked]`, `[docs]`, `[assumed]`.
- A value recalled from memory carries *verify against datasheet/docs* and goes on the stage's verify list.

#### 3.4 Dimension confidence grades (video-derived values)

| Grade | Method | Typical uncertainty |
|---|---|---|
| A | Triangulated in a COLMAP model, with the scale reference in the same model | ±2 % `[assumed]` |
| B | Triangulated across models, or single-view with a good planar reference | ±5 % `[assumed]` |
| C | Single-view estimate, or snapped to a standard size with weak evidence | ±10 % `[assumed]` |
| D | Engineering judgement or context only | ±20 % or worse `[assumed]` |

The tolerances are first estimates. Phase 2 checks them by cross-checking scale references against each other (P2-4).

#### 3.5 IDs
As the skill conventions:
- Phase P; stage P-n.
- Decisions D-nn (cross-phase) or D-P\<P\>-nn.
- Diffs B-P\<P\>-nn.
- Open items On, risks Rn, forward dependencies F-nn, assumptions A-nn, interfaces IF-nn, goals Gn.
- Part numbers: `JIB-<SA><NN>` with SA codes from §5.1 (e.g. `JIB-11002_DOLLY_SIDE_RAIL`).
- IDs are never reused.

#### 3.6 Files and folders

```
BLUEPRINT.md                    this file (binding)
CLAUDE.md                       custom instructions for the assistant (stable)
build description.md            original sub-assembly brief from the user (reference)
camera jib videos/              source .mov clips (read-only, not in git)
work/                           not deliverables; frames, proxies, colmap and caches are gitignored
  tools/                        extract_frames.py, sharpness, contact sheets, triangulation, reprojection
  frames/<clip>/                SfM set and detail set (gitignored)
  proxies/                      1080p H.264 previews (gitignored)
  colmap/<clip>/                COLMAP databases and sparse models (gitignored)
  measure/                      keypoint picks (JSON, in git) and measurement notes
cad/
  params/dimensions.yaml        THE parameter register (single source of dimensions)
  params/skeleton.py            master layout derived from dimensions.yaml
  lib/                          export (XCAF AP214), verify, render, massprops
  parts/sa1xx_dolly/ ... sa6xx_kit/   one script per part, build() returns the solid
  assemblies/                   one script per sub-assembly and the top level
  build_all.py                  parts -> verify -> assemblies -> logs
out/
  01_STEP_parts/                JIB-<SA><NN>_<NAME>.step
  03_STEP_assemblies/           SA1..SA6, JIB_TOP.step, JIB_TOP_MOTORISED.step
  DIMENSION_LOG.md              generated from dimensions.yaml and part docstrings
  SW_MOTION_NOTES.md            mate list, joints, masses, drive inputs
  sizing/                       load and drive sizing reports
control/                        (Phase 8 onward) firmware/, host/, docs/
docs/                           phase and stage packages (P<P>-<n>_package.md)
```

#### 3.7 Parameter register
- `cad/params/dimensions.yaml` is the only place a jib dimension is typed.
- Each entry holds: `value`, `unit`, `grade`, `method`, `frames`, `uncertainty`, `notes`.
- `skeleton.py`, every part script, the sizing scripts and the reprojection checker read it.
- Control parameters (limits, gains, speeds) live in one firmware config file, named in Phase 8, and are mirrored nowhere else.

#### 3.8 Version control
- Git from Phase 0.
- Commit at every gate and before any bulk automated edit.
- Never commit the source videos, extracted frames or COLMAP databases. They are large and reproducible.
- Keypoint pick files and `dimensions.yaml` are always committed, because they are the measurement evidence.

### 4. System architecture overview

#### 4.1 Principles
1. **Retrofit, not rebuild.** The kit clamps on or uses the jib's existing holes. No welding or drilling of the main structure. Removal should take under 30 min `[assumed]`, so the church never loses its manual jib.
2. **One source of dimensions.** Every number is parametric from `dimensions.yaml`. Video estimates will be refined, and a refined number must re-flow everywhere without retyping.
3. **Manual first.** The boom must always be movable by hand: with the belt released, with the drives in free mode, and with power off. Operators in a live service need a fallback they already know.
4. **Safety lives on the device.** Limits, E-stop, link-loss stop and current limits are enforced in the drives and the motion MCU, never only in a UI or the network layer. A network client cannot command an unsafe state.
5. **Smooth and quiet over fast.** The jib works in a church service: jerk-limited motion, belts and BLDC under field-oriented control (FOC), and no stepper whine.
6. **Trust follows grade.** Every video-derived number carries a grade. Interfaces where error matters are adjustable.

#### 4.2 Subsystem and flow diagram

```
                        CONTROL ROOM (network, optional)
          vMix / ATEM / Bitfocus Companion / web browser
                 |  VISCA-over-IP (UDP)  |  OSC  |  HTTP/WebSocket
                 v
   +----------------------------+     heartbeat, setpoints, presets
   |  HOST  (Raspberry Pi 5)    |<---------------------------------+
   |  presets, keyframes, web UI|                                  |
   +-------------+--------------+                                  |
                 | IF-10 (serial/Ethernet, 100 Hz, heartbeat)      |
                 v                                                 |
   +----------------------------+   IF-12   +--------------------+ |
   | MOTION MCU (Teensy 4.1)    |<----------| OPERATOR HANDSET   | |
   | trajectory 1 kHz, limits,  |           | joystick, speed,   | |
   | joystick shaping, watchdog |           | presets, free/teach| |
   +-------------+--------------+           | E-STOP (hardwired) | |
                 | IF-09 CAN-FD             +---------+----------+ |
        +--------+---------+                          | IF-13      |
        v                  v                          v            |
  +-----------+      +-----------+          +-------------------+  |
  | PAN DRIVE |      | TILT DRIVE|<---------| SAFETY: contactor |  |
  | FOC servo |      | FOC servo |<---------| + phase short, 24V|  |
  +-----+-----+      +-----+-----+          +---------+---------+  |
        |                  |                          ^ IF-14      |
   motor+2 belts      motor+2 belts             mains -> 24 V PSU  |
        | belt ring        | omega belt + sector                   |
        v                  v                                       |
   PAN AXIS (tripod)   TILT AXIS (fulcrum)                         |
        |                  |                                       |
   output encoder     output encoder  --- IF-08 ---> MCU ----------+
        \__________________/
          EXISTING JIB (dolly, tripod, yoke, boom, stays, counterweight)
          EXISTING REMOTE HEAD + its own controller: untouched (IF-16)
```

#### 4.3 Decoupling
- The existing remote head and its controller are fully independent of the kit (IF-16), so a kit fault never takes the head down.
- The host (Pi) is decoupled from real-time control: if the Pi crashes, the MCU still runs joystick control and brings any playback to a controlled stop.
- The mechanical model is decoupled from drive choice: SA100 to SA500 do not depend on SA600.

#### 4.4 Safe state
- **The safe state is: drives disabled, boom stationary, belts engaged.** Because the boom is counterbalanced, it stays where it is.
- It is reached by a controlled stop (decelerate within the drive's stop ramp, then disable). A hardware timer forces disable if the controlled stop does not finish.
- It is backed by the hardwired E-stop chain (IF-13). This removes drive power independently of the MCU and host software.
- On power-up the system is **disarmed**. Arming needs a deliberate handset action.
- See D-14 and O9 for the stop-category decision.

### 5. Stacks

#### 5.1 Hardware stack (parts and decisions only, no BOM)

| SA | Item | Role | Key numbers | State |
|---|---|---|---|---|
| SA1 (11xx to 14xx) | Dolly frame, casters, tripod legs, tripod crown/pan bowl | Existing ground base | Dimensions from Phase 2 | Existing, keep |
| SA2 (21xx to 24xx) | Pan base, yoke side plates, tilt shaft and bearings, kingpost | Existing fulcrum. **Pan and tilt kit interfaces live here** | From Phase 2 | Existing, keep |
| SA3 (31xx to 35xx) | Boom segments (grey box rear and centre, lattice-truss front), spreader bar, stays, turnbuckles, accessory mounts | Existing boom | Front arm $L_f \approx 5$ m `[assumed]` | Existing, keep |
| SA4 (41xx to 43xx) | End plate, weight bars, plates, collars | Existing counterweight | ~50 kg `[assumed]`, plate count from frames (F-04) | Existing, keep |
| SA5 (51xx to 53xx) | Leveling cables and cradle, remote head envelope | Existing leveling and head | Head and camera ~10 kg `[assumed]` (F-03) | Existing, keep |
| SA61 | Pan drive: split timing-belt ring on the rotating pan part, motor bracket on the stationary tripod top, cam tensioner with quick release | Motorises pan | Design 339 N·m peak at the axis `[calculated: P3-4]`; reduction ≈ 114:1 (4:1 × 4:1 × ring/pulley) | Decided, provisional until P3-6 (D-06, D-07) |
| SA62 | Tilt drive: clamp-on sector (r ≈ 250 to 300 mm `[assumed]`), open-ended belt omega drive, motor bracket on the yoke | Motorises tilt | Design 575 N·m peak, 185 N·m continuous on the hand-operable basis `[calculated: P3-4]` (B-P3-11); reduction ≈ 171:1; sector clamps on (no usable holes at F) | Decided, provisional until P3-6 (D-06, D-08) |
| SA63 | Output encoders, one per axis (absolute, ≥ 18 bit `[assumed]`; at 5 m an 18-bit encoder resolves ≈ 0.12 mm at the tip) | True axis position at power-up; unaffected by belt slip | MT6835 or AS5047 class, *verify against datasheet* | Default (D-09) |
| SA64 | Electronics enclosure: drives, MCU, host, 24 V supply, safety chain (DC-bus contactor, NC phase-short relays) | Control and power | 24 V DC bus (D-11); source open (O18) | Decided, provisional until P3-6 (D-11); D-10 open |
| SA65 | Operator handset: hall-effect 2-axis joystick, speed knob, preset buttons, free/teach button, E-stop | Operator interface beside the existing head controller | n/a | Default |
| n/a | Actuators: BLDC + FOC drive (ODrive S1 / moteus class, CAN-FD) + planetary ~10:1 + belt final stage ~5 to 10:1 | Quiet, zero-backlash output, backdrivable | Ratings *verify against datasheet* at CP2 | Default (D-06) |

#### 5.2 Software stack

| Layer | Choice | Version | State |
|---|---|---|---|
| CAD scripting | Python 3.12 venv `~/.venvs/cad`, CadQuery | 2.8.0 `[docs: verified installed 2026-12-21]` | Decided |
| Photogrammetry | Python venv `~/.venvs/photo`: OpenCV (headless), pycolmap, numpy, PyYAML | Pin at Phase 0 install | Default |
| Video | ffmpeg / ffprobe (Ubuntu 24.04 package) | Record version at Phase 0 | Decided |
| CAD target | SolidWorks (Windows side): FeatureWorks, Motion | Version to record (F-02) | Decided |
| Firmware | C++ on Teensy 4.1 (PlatformIO) | Pin at Phase 8 | Default (D-10) |
| Host software | Python 3 asyncio service on Raspberry Pi OS: web UI, preset store (SQLite or JSON), VISCA-over-IP and OSC listeners | Pin at Phase 9 | Default (D-15) |
| PCB (if needed) | KiCad, or SolidWorks PCB, which is already installed | Choose at Phase 8 | Default |

#### 5.3 Tools and roles

| Tool | Role | Phase | Notes and platform |
|---|---|---|---|
| ffmpeg | Frame extraction and proxies, directly from HEVC .mov | 1 | WSL; handles rotation metadata automatically |
| OpenCV | Sharpness scoring, undistortion, single-view metrology | 1, 2 | WSL, pip headless build |
| pycolmap / COLMAP | Sparse SfM per clip; camera poses for triangulation and reprojection | 2, 6 | CPU sparse in WSL. CUDA dense MVS optional (Quadro T2000, 4 GB) |
| CadQuery + OCP | Parametric parts, STEP AP214 via XCAF, mass properties | 3 to 6 | WSL, venv `cad` |
| SolidWorks + FeatureWorks | Rebuild features from STEP; final engineering model | 7 | Windows side; open files from `\\wsl$\...` or a copied `out/` |
| SolidWorks Motion | Joint torques and speeds, motor sizing check | 7 | Needs SolidWorks Premium or the Simulation Professional/Motion add-in (F-02) |
| git | Version control | 0 onward | Installed (2.43.0) |
| gh (GitHub CLI) | Create the remote repository | 0 | **Not installed** (O8) |
| PlatformIO, Raspberry Pi OS | Firmware and host | 8, 9 | Later |

#### 5.4 Pin map
Not applicable at revision 1.0, because no board is chosen. Added in Phase 8 through a diff once the MCU and drive wiring are decided.

#### 5.5 Load and power budget (first pass, all `[assumed]` until Phase 3 replaces them with CAD mass properties)

Pan inertia about the pan axis:

$$J_\psi \approx m_h L_f^2 + m_{cw} L_r^2 + J_{boom} \approx 10\cdot9.72^2 + 90\cdot2.34^2 + \tfrac{25\cdot9.72^2}{3} + 80 \approx 2{,}300\ \text{kg·m}^2$$

$L_f$ = 9.72 m ± 0.8 m is `[measured: video, grade D]` (nose-tip ray angle 0.48°, fails the 5° gate) and $L_r$ = 2.34 m is `[measured: video, grade C]`; the counterweight 60 to 120 kg is `[measured: video, grade D]` (90 kg used); head 10 kg, truss 25 kg and the rear box term 80 kg·m² are `[assumed]`. Range: 2,030 to 2,600 kg·m² over the $L_f$ and counterweight ranges (B-P2-01, B-P2-14). **Superseded by the P3-3 mass model (B-P3-07):** with a 48 kg aluminium boom and the 127 kg counterweight needed for level balance, $J_\psi$ ≈ 3,300 kg·m² (2,700 to 4,000) `[calculated: cad/sizing/mass_model.py]`.

For a tip acceleration $a_{tip} = 0.5$ m/s² `[assumed]` at $L_f = 9.72$ m: $\alpha = 0.051$ rad/s², so $\tau_\psi = J_\psi\alpha \approx 118$ N·m (104 to 133 N·m over the J range), plus friction (say 20 N·m `[assumed]`). The design point was **≈ 160 N·m peak at the axis** (B-P2-14). **P3-4 result (B-P3-07):** peak 191 N·m (242 at the upper J), design 267 to 339 N·m with the 40 % margin `[calculated: cad/sizing/requirements.py]`; manual override at that torque is about a 70 N push at the rear handle (2.34 m). The tip speed limit is 1 m/s `[assumed]`, i.e. $\omega \le 0.10$ rad/s ≈ 1 rpm.

Tilt is similar in inertia (same masses in the vertical plane). It adds the static imbalance across the tilt range, ±80 N·m `[assumed]` (B-P2-13): one 1.25 kg plate step at 2.34 m (29 N·m) plus 0.5 kg of head-side error at 9.72 m (48 N·m); about a 35 N push at the rear handle. Re-checked in P3-3.

**P3-3 result (B-P3-08):** the hanging counterweight puts the CoG ≈ 300 mm below the tilt axis, so the gravity torque is a pendulum term $\tau_g = g(S_1\cos\theta - S_2\sin\theta)$: −53 to +331 N·m over −5° to +33° when balanced level, ±215 N·m when balanced at 14°, plus ±80 N·m for the plate step and head error `[calculated]`. The counterweight hang dominates the uncertainty (194 to 476 N·m). **Sizing basis (B-P3-11):** a jib operated by hand cannot need 174 N at the rear handle, so the tilt drive is sized on the hand-operable bound, gravity + plate step ≤ 165 N·m `[assumed]` (≤ ~70 N hold): peak 357 to 411 N·m, continuous 185 N·m, design 500 to 575 N·m. This bound must be confirmed before Phase 10 (operator answers or a bench hold-force measurement); otherwise add a passive spring counterbalance or lower the top soft limit.

Power: each axis is ≈ 160 N·m × 0.10 rad/s ≈ 16 W mechanical at peak, so drive power is set by torque, not power. A 24 V supply (D-11) sized in P3-6 leaves wide margin. Final numbers come from P3-3 and P7-2.

#### 5.6 Control laws

- **Cascade per axis.**
  - The drive closes the current and velocity loops on the motor encoder at the drive's rates (*verify against datasheet*).
  - The MCU closes the position loop on the **output encoder** at 1 kHz `[assumed]`, with velocity feed-forward.
  - Using the output encoder makes the true axis position the controlled one, despite belt compliance.
- **Joystick shaping.** For stick input $u \in [-1,1]$:
  - $v_{cmd} = v_{max} \cdot s \cdot \mathrm{sign}(u)\,|u|^{e}$, with a deadband $|u| < 0.05$ `[assumed]`, expo $e \approx 2$ `[assumed]`, and speed knob $s \in [0.1, 1]$.
  - $v_{cmd}$ then passes through a jerk-limited rate limiter ($a_{max}$, $j_{max}$ per axis), so stick slams never become jerks in the shot.
- **Keyframes and presets.**
  - Joint-space keyframes $(\psi_i, \theta_i, t_i)$, joined by a monotone cubic (or Catmull-Rom) spline.
  - The spline is time-scaled so $|v| \le v_{max}$, $|a| \le a_{max}$ and $|j| \le j_{max}$ on both axes.
  - Presets are single keyframes, reached by a jerk-limited point-to-point move.
- **Teach-by-hand.** In free mode the drives hold zero torque (with optional light gravity/friction compensation). The operator pushes the boom to a position and the output encoders record it as a preset or keyframe.
- **Resonance.** A long boom has a low first bending mode. It is measured in Phase 11 (tap test with phone accelerometer or encoder ringing). $j_{max}$ and an optional notch filter are tuned to it (R6).

#### 5.7 Communications

| Link | Medium and protocol | Rate | Notes |
|---|---|---|---|
| MCU ↔ drives (IF-09) | CAN-FD | 1 kHz setpoints `[assumed]` | Drive-native protocol, *verify against docs* |
| MCU ↔ host (IF-10) | USB serial or Ethernet, framed binary or JSON lines | 100 Hz state, event-driven commands | Message set: BLOCKER O14, closes Phase 8 |
| Handset ↔ MCU (IF-12) | Analogue and digital inputs on a shielded multicore cable, or RS-485 | 1 kHz sampling | E-stop on its own hardwired loop |
| Host ↔ network (IF-11) | VISCA-over-IP (UDP 52381 *verify against docs*), OSC (UDP), HTTP/WebSocket | Event | Isolated production network plus token auth (O12) |

#### 5.8 Safety and failsafe (all seeded items; details are closed in Phases 8 and 11)

| Element | Design | State |
|---|---|---|
| Emergency stop independent of software | Hardwired NC loop (handset + enclosure button) → opens a contactor on the 24 V motor bus; normally-closed relays short the motor phases when de-energised (passive braking). The ODrive S1 has no STO and no SIL/PL rating `[docs: ODrive S1 datasheet]` (B-P3-12) | Decided, provisional until P3-6 (D-14) |
| Safe state on power-up | Disarmed; drives disabled until a deliberate arm action on the handset | Default |
| Hardware default-off | Drive enable lines pulled to disable; bus contactor open and phase-short relays closed when the loop is broken | Default |
| Loss of host link | MCU heartbeat timeout 250 ms `[assumed]` → controlled stop; joystick control continues | Default |
| Loss of handset link | Controlled stop, then disarm | Default |
| Loss of output encoder | Controlled stop on the motor encoder, then disarm and flag | Default |
| Watchdogs | MCU hardware watchdog; drive CAN timeout → drive stops on its own | Default |
| Limits | Soft limits on ψ and θ in the MCU **and** in drive position limits; mechanical end stops on tilt `[assumed]`; no-go zones (e.g. over aisles) in the MCU | Default |
| Speed and force | $v_{max}$, $a_{max}$ caps; current limits sized to the CP2 numbers; collision detection on current residual → stop, then free | Default |
| Hold-to-run | Keyframe playback and preset moves run only while a handset button is held (dead-man) `[assumed]` | Default (O10) |
| People under the boom | Operator present whenever armed; no-go zones; low speed caps during services | **Open, O10 (safety-critical)** |
| Pinch points | Guards over belt/pulley nips and the sector; no exposed nips within reach | Default, designed in Phase 5 |
| Mains | A certified, enclosed 24 V PSU (source O18); earthed; on an RCD circuit; mains wiring done by a qualified person | **Open, O11 (safety-critical)** |
| Load paths | Clamp parts: safety factor ≥ 3 on yield `[assumed]` at peak drive torque plus a jam load; fastener retention by nyloc or threadlocker | Default, Phase 5 |

### 6. Platform and environment

| Item | Value | Notes |
|---|---|---|
| OS | Windows with WSL2 Ubuntu 24.04.5 LTS `[measured 2026-12-21]` | Scripting runs in WSL; SolidWorks runs on Windows |
| CPU | 12 logical cores `[measured 2026-12-21]` | Enough for CPU-only sparse COLMAP on ~400 frames |
| RAM visible to WSL | 7 GB, plus 2 GB swap `[measured 2026-12-21]` | **Constraint**: feed COLMAP images downscaled to about 2000 px, and process one clip at a time. The WSL memory limit can be raised in `%UserProfile%\.wslconfig` if needed (R12) |
| GPU | NVIDIA Quadro T2000, 4 GB `[measured 2026-12-21]` | CUDA in WSL is possible. Dense MVS is optional and must use reduced resolution |
| Free disk | ~933 GB `[measured 2026-12-21]` | No constraint. Frames take ~1 GB |
| Source footage | 10 × iPhone XR HEVC 3840×2160 at 60 fps, portrait (rotation metadata), 81.5 s in total, all shot 2026-08-19 between 19:26 and 19:29 `[measured: ffprobe]` | Same session, so the jib configuration is consistent (A-02) |
| SolidWorks | Installed on Windows (`C:\Program Files\SOLIDWORKS Corp\`), with Visualize, Electrical, PCB, Flow Simulation and others `[measured 2026-12-21]` | Licence tier for Motion and FeatureWorks to confirm (F-02, O7) |
| Tools new to the user | COLMAP, CadQuery | The assistant runs them; the user reviews the outputs |
| Budget | Not stated | F-08; needed at CP2 |
| Test equipment | Not stated | F-11; needed by Phase 8 |
| Mismatches | `gh` is not installed (O8). Large frame sets must not go into git (§3.8) | |

### 7. Interfaces

| ID | Between | What crosses | Units and frames | Rate | Contract owner | Verified by | State |
|---|---|---|---|---|---|---|---|
| IF-01 | Footage → measurement tools | JPEG frames + per-clip metadata (time, index, sharpness) | px, portrait-upright | n/a | `work/tools/extract_frames.py` | P1-2 | Default |
| IF-02 | Measurement → CAD | `dimensions.yaml` entries | mm, grade, frame refs | n/a | Phase 2 | P2-5, CP1 | Default |
| IF-03 | CAD → SolidWorks | STEP AP214, one solid per part, product name = file stem, colour | mm, W frame for assemblies | n/a | `cad/lib/export.py` | P4 verify, P7-1 | Default |
| IF-04 | CAD/SW mass properties → drive sizing | mass, CoG, inertia tensors per moving group | kg, mm, kg·m² about F | n/a | `cad/lib/massprops.py` | P3-3, P7-2 | Default |
| IF-05 | Pan drive (SA61) ↔ pan base / tripod crown | Clamp diameter and height band on the rotating part; stationary mounting surfaces; clearances | mm | n/a | Phase 5 | P5-1 fit study, P11 fit | Flagged with design-around (B-P2-05): split ring for Ø163 ±10 mm at 1.645 to 1.68 m, or a clamp on the rotating upright; choose at CP2 |
| IF-06 | Tilt drive (SA62) ↔ boom fulcrum section and yoke | Existing hole pattern/pitch, section size, side plate surfaces, tilt range | mm, deg | n/a | Phase 5 | P5-2, P11 | Flagged with design-around (B-P2-06): motor bracket on the yoke hole column (3 × ~Ø6.5 mm, pitch 52.3 mm, slotted ±3 mm); sector saddle for a 100 to 200 mm box `[assumed range]`; boom section at F still open |
| IF-07 | Output encoders (SA63) ↔ axes | Magnet or gear on the axis, sensor bracket on the stationary side | mm, counts | 1 kHz | Phase 5/8 | P8 bench, P11 | Default |
| IF-08 | Encoders ↔ MCU | SPI/SSI or the drive's auxiliary encoder input | counts → rad | 1 kHz | Phase 8 | P8-3 | Default |
| IF-09 | MCU ↔ drives | CAN-FD: enable, mode, position/velocity/torque setpoints, status, faults | rad, rad/s, N·m (output side) | 1 kHz | Phase 8 | P8-2 | Default |
| IF-10 | MCU ↔ host | Message set: state, setpoints, presets, keyframe tracks, arm/disarm requests (the MCU may refuse), heartbeat | deg, deg/s, s | 100 Hz | Phase 8 | P8-5, P9-1 | **BLOCKER (O14)**: message set undefined, closes Phase 8 |
| IF-11 | Host ↔ network clients | VISCA-over-IP pan/tilt/preset subset; OSC; HTTP/WebSocket UI; auth token | deg, deg/s | Event | Phase 9 | P9-3 | Default |
| IF-12 | Handset ↔ MCU | Joystick axes, speed knob, buttons, status LED; E-stop on its own loop | normalised −1..1 | 1 kHz | Phase 8 | P8-4 | Default |
| IF-13 | E-stop chain ↔ drive power | NC loop → bus contactor coil and phase-short relay coils | 24 V `[assumed]` loop | Hardwired | Phase 8 | P8-4 independent test | Default (D-14) |
| IF-14 | Mains (and battery, if O18 adds one) → PSU → 24 V bus → drives and logic | Power | V, A | n/a | Phase 8 | P8-1 | Default (O11) |
| IF-15 | Kit cabling ↔ pan rotation | Service loop for the tilt motor and encoder cables across ±170° pan | deg, mm bend radius | n/a | Phase 5 | P6 sweep, P11 | Default (D-13) |
| IF-16 | Kit ↔ existing remote head system | None electrically. Physically: the handset sits beside the head controller, and the kit cable runs share the boom | n/a | n/a | Phase 5 | P11 | Default |

### 8. Inventory (rebuild: the jib exists; the kit is new)

#### 8.1 As-built inventory (from the footage; state "in service" `[measured: video]`)

| SA | Item | Observed | Unknowns |
|---|---|---|---|
| SA1 | Dolly frame | Square welded rectangular tube frame with canvas floor, corner leg sockets, chain anchor points | Section, span, height |
| SA1 | Casters | Dual-wheel, 4×, brake pedal, swivel | Wheel Ø, offset |
| SA1 | Tripod | Black, three telescoping legs with clamp collars, feet locked into the dolly corners | Leg tube Ø, apex height, crown type |
| SA2 | Fulcrum / yoke | Vertical side plates on the tripod top; blue box (junction or tension?) at the fulcrum; tilt pivot | Pan bearing type, tilt shaft Ø, plate size |
| SA2 | Kingpost | Black mast above the fulcrum, stays to front and rear | Height, Ø |
| SA3 | Boom | Grey tapered faceted box segments with bolt-hole rows at the rear and fulcrum; **front sections are a light-coloured (aluminium-look) lattice truss** `[measured: video, grade C]`; lateral spreader bar with side stays | Segment lengths and sections, total $L_f$, $L_r$ |
| SA3 | Accessories | Monitor and control box hung under the rear section; UK-style multi-socket strips and cables strapped on | Positions, masses |
| SA4 | Counterweight | Two transverse bars at the rear end plate; chrome spin-lock plates (upper pair and lower cluster); padlock and chain | Plate count and mass, bar Ø |
| SA5 | Leveling | ~4 parallel cables with swaged terminals along the top of the boom to the nose | Cable offsets, pulley Ø at each end |
| SA5 | Remote head | L-shaped motorised pan/tilt head hung under the nose | Model, mass, envelope |

#### 8.2 Keep / replace / retire

| Item | Current state | Decision | Reason | Phase affected | Decision ID |
|---|---|---|---|---|---|
| Whole jib structure (SA1 to SA5) | In service | Keep | Retrofit principle §4.1-1 | 4, 5 | D-02 |
| Remote head and its controller | In service | Keep, untouched | Scope | n/a | D-02 |
| Manual pan/tilt operation | Only mode today | Keep as fallback | Principle §4.1-3 | 5, 8 | D-02 |
| Existing tilt/pan locks or drag knobs (if present) | Unknown | Keep | Second holding means | 5 | n/a |
| Cable dressing on the boom | Ad hoc (ties, tape) | Replace with kit cable routing where the kit needs space | Snag risk at pan (R11) | 5, 11 | n/a |

#### 8.3 Gap analysis

| Area | Now | Target | Gap | Closed in |
|---|---|---|---|---|
| Geometry | None | Graded dimension register + CAD | Everything | 1, 2, 4 |
| Pan actuation | Hand | Motorised + manual | SA61, drive | 5, 8, 10 |
| Tilt actuation | Hand | Motorised + manual | SA62, drive | 5, 8, 10 |
| Position sensing | None | Absolute output encoders | SA63 | 5, 8 |
| Control | None | MCU + host + handset | Everything | 8, 9 |
| Safety | Operator only | E-stop, limits, failsafes | Everything | 8, 11 |

#### 8.4 What must keep working, and rollback
- The jib must stay fully usable by hand for every service during the project.
- Installation happens outside service times.
- Rollback: release the belts (manual mode). If needed, unclamp and remove the kit, which should take under 30 min `[assumed]`. No permanent modification is made to the jib.

### 9. Phased plan

#### 9.0 Overview

| Phase | Name | Goal | Gate | Package | State |
|---|---|---|---|---|---|
| 0 | Environment and repository | Tools installed and smoke-tested; git repo; GitHub remote | G0 | `docs/P0_package.md` | Passed (2026-12-21) |
| 1 | Footage processing and identification | Frames, proxies, contact sheets; brand/model hunt | G1 | `docs/P1_package.md` | Passed (2026-12-21, with deviation) |
| 2 | Dimension register (video metrology) | Graded `dimensions.yaml` | **CP1** | `docs/CP1_review.md`, `work/measure/P2_report.md` | Passed (CP1 signed 2026-12-21, register rev 3) |
| 3 | Skeleton, kinematics, load sizing, control architecture | Layout, mass/inertia estimate, drive choice, control decisions | **CP2** | `docs/P3_package.md` | In progress: P3-1 to P3-5 done; P3-6 hardware review next; CP2 held |
| 4 | CAD of the existing jib (SA1 to SA5) | Verified STEP parts and sub-assemblies | G4 | `docs/P4_package.md` | Not started |
| 5 | CAD of the motion kit (SA6) | Kit parts designed against the real interfaces | G5 | `docs/P5_package.md` | Not started |
| 6 | Assemblies, verification and Motion hand-off | Top assemblies, interference sweep, reprojection check, SW Motion notes | **CP3** | `docs/P6_package.md` | Not started |
| 7 | SolidWorks FeatureWorks and Motion (user-run) | Feature rebuild and torque/speed confirmation fed back | G7 | `docs/P7_package.md` | Not started |
| 8 | Electronics and firmware on the bench | One-axis bench rig, then two axes; safety layer proven first | G8 | `docs/P8_package.md` | Not started |
| 9 | Host software and network control | Presets, keyframes, web UI, VISCA/OSC; limits enforced on the device | G9 | `docs/P9_package.md` | Not started |
| 10 | Procurement and fabrication | Parts bought or made, after the validation gate | G10 | `docs/P10_package.md` | Not started |
| 11 | Integration on the jib | Fit, restrained low-speed tests, tuning, safety proven by test | G11 | `docs/P11_package.md` | Not started |
| 12 | Commissioning and handover | Operator training, procedures, service use | G12 | `docs/P12_package.md` | Not started |

Ordering logic:
- The riskiest unknown, the geometry, is retired first, in the cheapest medium (video and scripts).
- Load sizing comes before kit design, and kit design comes before buying anything.
- The safety layer is proven on the bench before any motion on the jib.
- Fabrication (irreversible) waits for the validation gates of Phases 6, 7 and 8.

---

### Phase 0: Environment and repository

**ID and package file:** Phase 0, `docs/P0_package.md`
**State:** Not started
**Objective:** Put everything needed for Phases 1 to 6 in place and prove it works; create the git repository and the GitHub remote.
**Why this phase is here:** tool problems (WSL memory, missing packages, `gh`) surface before they block analysis.

**Entry criteria:** blueprint revision 1.0 accepted.
**Exit criteria (G0):**
- `~/.venvs/photo` imports cv2, pycolmap, numpy and yaml.
- `~/.venvs/cad` exports a test box to STEP AP214, and the re-import shows a single solid.
- ffmpeg decodes one frame from each clip.
- Git repo initialised with a `.gitignore` excluding videos, frames, proxies and colmap.
- First commit made.
- Remote created, if the user approves (O8, D-17).

**Scope in / out:** in: venvs, repo, README, `.gitignore`. Out: any analysis.
**Deliverables:** `.gitignore`, `README.md`, initial commit; tool versions recorded in L6.

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P0-1 | Create the git repo, `.gitignore`, README; first commit with BLUEPRINT.md, CLAUDE.md and `build description.md` | `git status` clean; `git check-ignore` confirms the videos are ignored |
| P0-2 | Remote: install `gh` or use the web UI; create a private repo; push | Push succeeds (user approval required) |
| P0-3 | Create the `photo` venv (opencv-python-headless, pycolmap, numpy, pyyaml, scipy) | Import smoke test passes; versions recorded `[docs]` |
| P0-4 | CadQuery STEP smoke test via XCAF AP214 | Re-import: AP214 header, 1 solid, product name |

**Tasks (summary):** as stages.
**Hardware and software needed:** internet for pip/gh; a GitHub account (F-10).
**Decisions to close here:** D-16 (strictness confirmation), D-17 (repo hosting).
**Open items owned:** O8, O13.
**Risks:** R12.
**Verification checklist:** [ ] venv imports [ ] STEP round trip [ ] repo clean and ignored files correct [ ] remote pushed or explicitly deferred.

**Documentation to collect:**

| Document | Why | Needed by stage | Source or search hint | Verify? |
|---|---|---|---|---|
| pycolmap README / API for the installed version | Sparse reconstruction calls change between versions | P0-3, P2-2 | github.com/colmap/colmap (pycolmap docs) | Yes |
| GitHub CLI install for Ubuntu | Install `gh` | P0-2 | cli.github.com, "Installing gh on Linux" | Yes |
| drawing-to-cad skill references | Export and verify rules | P0-4 | `~/.claude/skills/drawing-to-cad/references/` | No |

**Forward dependencies:** F-02, F-10.
**Re-entry rule:** if a tool version changes, rerun the smoke tests and record the new versions.
**Notes for the package writer:** never commit the `.mov` files (~0.9 GB). Ask before creating the remote, because it is outward-facing.

---

### Phase 1: Footage processing and identification

**ID and package file:** Phase 1, `docs/P1_package.md`
**State:** Not started
**Objective:** Turn the 10 clips into well-chosen frames without transcoding loss. Find the jib's and head's make and model.
**Why this phase is here:** every later measurement depends on sharp, indexed frames. A brand match could replace weeks of estimation with a spec sheet.

**Entry criteria:** G0.
**Exit criteria (G1):**
- SfM frame set: about 5 fps per clip, the sharpest frame in each 12-frame window, full resolution, upright.
- Detail sets extracted for the close-up passages.
- 1080p proxies made.
- Contact sheet per clip.
- A frame index CSV (clip, frame number, time, sharpness).
- A one-page identification note: brand/model found, or "not found" with the crops examined.

**Scope in / out:** in: extraction, indexing, identification. Out: measurement.
**Deliverables:** `work/frames/`, `work/proxies/`, `work/frames/index.csv`, `work/tools/extract_frames.py`, `work/measure/identification.md`.

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P1-1 | Proxies (1080p H.264) for scrubbing | 10 proxies play; durations match ffprobe |
| P1-2 | SfM set: sharpest frame per 0.2 s window (Laplacian variance), JPEG q≤2 | ~400 frames `[assumed]`; index CSV complete; spot-check 10 frames for blur |
| P1-3 | Detail set: all frames of the close-ups (fulcrum, tripod top, counterweight, end plate, nose) | Ranges listed in the index with reasons |
| P1-4 | Clip map: which sub-assemblies each clip shows, camera motion type, and whether the jib moved during the clip | Table in `work/measure/clip_map.md` |
| P1-5 | Identification: 4K crops of all printed text and logos (boom front sections, head, control box, monitor, plates); web search | `identification.md` lists crops, readings and candidate products with links |

**Hardware and software needed:** `photo` venv, ffmpeg.
**Decisions to close here:** none.
**Open items owned:** O3 (jib/head identity), O15 (stabilisation effect noted).
**Risks:** R1, R3.
**Verification checklist:** [ ] no transcoded frames used for measurement [ ] rotation correct [ ] index CSV complete [ ] clip map written.

**Documentation to collect:**

| Document | Why | Needed by stage | Source or search hint | Verify? |
|---|---|---|---|---|
| iPhone XR main camera specs (focal length, sensor size) | Initial intrinsics for SfM; 4K60 crop and stabilisation | P2-2 | Apple tech specs page; EXIF-style metadata in the .mov | Yes |
| Spec sheet for the identified jib/head (if found) | True dimensions, payload, mass | P2 | Manufacturer site | Yes |

**Forward dependencies:** F-01, F-03, F-04.
**Re-entry rule:** if the window size or sharpness metric changes, rerun P1-2. P2 picks reference frame numbers from `index.csv`, so keep the old index alongside any new one.
**Notes for the package writer:** extract from the `.mov` files directly; never measure on proxies. Clips are short (2.6 to 21.9 s), so take every useful frame of the close-ups.

---

### Phase 2: Dimension register (video metrology)

**ID and package file:** Phase 2, `docs/P2_package.md` (stages `P2-n_package.md` if split)
**State:** Not started
**Objective:** Produce a graded `cad/params/dimensions.yaml` that covers every dimension the skeleton, the SA1 to SA5 models and the kit interfaces need.
**Why this phase is here:** it retires the project's biggest risk, unknown geometry, before any CAD depends on it.

**Entry criteria:** G1.
**Exit criteria (CP1):**
- Every dimension in the needed list (P2-1) has an entry: value, grade, method, frames and uncertainty (kept by B-P2-08 option A).
- Every interface dimension for IF-05 and IF-06 is grade B or better, or is flagged with a design-around.
- At least three independent scale references agree within 3 % `[assumed]`.
- The balance cross-check (P2-6) is a bounded consistency check, because the front masses are not observable from video; the 15 % `[assumed]` test moves to P3-3 with the CAD mass model (B-P2-07).
- The user has reviewed and accepted the register.

**Scope in / out:** in: scale references, SfM, triangulation, single-view metrology, standard-size snapping, balance check. Out: CAD.
**Deliverables:** `dimensions.yaml`, `work/measure/*.json` (keypoint picks), `work/measure/P2_report.md` (methods, cross-checks, residuals), an annotated evidence image per key dimension (scratchpad, linked from the report).

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P2-1 | Needed-dimensions list from SA1 to SA5, the skeleton and IF-05/IF-06, with the target grade for each | List reviewed; each item mapped to the clips that show it |
| P2-2 | COLMAP sparse model per usable clip (sequential matching, one SIMPLE_RADIAL camera per clip, images ≤ 2000 px) | Registered-image ratio and mean reprojection error reported per clip; usable if reprojection < 1.5 px `[assumed]` |
| P2-3 | Scale references: socket faceplates, handrail tube, floor grid, caster wheel, plate/bar sizes, connectors | Each reference measured in ≥ 2 models or views; agreement table |
| P2-4 | Keypoint triangulation: pick corresponding points in 3 to 8 registered frames, triangulate, compute distances, propagate uncertainty | Triangulation residual < 2 px `[assumed]`; distances graded per §3.4 |
| P2-5 | Single-view metrology and standard-size snapping for what SfM misses (far boom, kingpost height, stays) | Each value has a method note and a grade |
| P2-6 | Balance cross-check: $m_{cw} L_r \approx m_h L_f + M_{boom}$ from the plate count and estimated masses | Residual reported; disagreement opens an item |
| P2-7 | Write `dimensions.yaml` and the report; CP1 review with the user | User accepts, or lists changes as diffs |

**Hardware and software needed:** `photo` venv; a simple point-picking tool (matplotlib or OpenCV window, or picks written by hand from coordinates).
**Decisions to close here:** none new; confirms A-01 to A-07 or opens diffs.
**Open items owned:** O1 and O2 (interface geometry), O4 (head mass estimate), O5 (counterweight), O6 (ranges used, from the footage), O15.
**Risks:** R1, R2, R3, R4.
**Verification checklist:** [ ] scale references agree [ ] each yaml entry complete [ ] interface dims ≥ B or flagged [ ] balance check done [ ] user sign-off at CP1.

**Documentation to collect:**

| Document | Why | Needed by stage | Source or search hint | Verify? |
|---|---|---|---|---|
| BS 1363 socket faceplate standard size (86 × 86 mm single, typical multi-strip widths) | Scale reference | P2-3 | BS 1363 / manufacturer data | Yes |
| Spin-lock dumbbell plate dimensions by mass (25 mm and 28/30 mm bore series) | Scale and mass | P2-3, P2-6 | Retailer data sheets | Yes |
| Caster catalogue (dual-wheel camera dolly casters, 100/125/150 mm) | Scale | P2-3 | Search "dual wheel camera dolly caster" | Yes |
| COLMAP documentation: camera models, sequential matcher, triangulation | Correct settings | P2-2 | colmap.github.io | Yes |
| Hartley & Zisserman, *Multiple View Geometry* (DLT triangulation, single-view metrology) | Methods | P2-4, P2-5 | Textbook | No |

**Forward dependencies:** F-03, F-04, F-05, F-06.
**Re-entry rule:** new evidence (a spec sheet, a message from the church) updates `dimensions.yaml` through a diff; then follow L7.
**Notes for the package writer:**
- People move through every clip. Rely on RANSAC and the static floor, and drop frames where crowd motion dominates.
- The jib itself may move within a clip. Check this in P1-4 and triangulate jib points only over spans where it is static.
- iPhone stabilisation can change the effective intrinsics frame to frame. Keep frames within a short span per triangulation and watch residuals.
- Never round a measured value to a standard size without logging both.

---

### Phase 3: Skeleton, kinematics, load sizing and control architecture

**ID and package file:** Phase 3, `docs/P3_package.md`
**State:** In progress (P3-1 to P3-5 done 2026-12-21; P3-6 next; CP2 held)
**Objective:**
- Build the master layout (skeleton) from the register.
- Compute the kinematics (tilt and pan ranges, leveling geometry) and the masses and inertias.
- Size the drives.
- Close the control-architecture decisions with the user.

**Why this phase is here:** drive choice and control decisions shape the kit interfaces. Deciding them before kit CAD avoids redesign.

**Entry criteria:** CP1 passed.
**Exit criteria (CP2):**
- `skeleton.py` produces a layout STEP/sketch sheet.
- The sizing report gives $J_\psi$ and $J_\theta$, peak torques (with the worst-case pose), speeds and reductions, each tagged.
- A drive and motor candidate is chosen with ≥ 40 % torque margin `[assumed]` (*verify against datasheet*).
- D-06 to D-14 are closed or explicitly deferred with triggers.
- The user signs off.

**Scope in / out:** in: layout, mass model (simplified bodies with densities), sizing, decision memo. Out: detailed part CAD.
**Deliverables:** `cad/params/skeleton.py`, `out/sizing/P3_sizing.md`, `out/sizing/skeleton_sheet.pdf` (or PNG), decision memo appended to L3.

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P3-1 | Skeleton: F, pan axis, tilt axis, $L_f$, $L_r$, kingpost, leveling offsets, floor datum | Sheet renders; all values trace to yaml keys |
| P3-2 | Kinematics: tilt and pan ranges from the operator's account (C1; the footage shows only the parked pose, 32.5–36° nose-up) and the geometric envelope (O6); leveling check across θ (head stays level within 0.5° `[assumed]`) | Range table, leveling error plot |
| P3-3 | Mass model: simplified bodies with materials; masses, CoG and inertia about F | Totals compared with the balance check (P2-6) |
| P3-4 | Drive sizing: inertia + friction + imbalance at worst pose; speed; reduction split (planetary × belt); reflected inertia ratio; backdrive torque at the axis (manual override feel) | Margins table; backdrive torque ≤ 30 N·m `[assumed]` at the axis |
| P3-5 | Decision memo for CP2: actuators, belt types (e.g. HTD 8M or GT2/GT3 equivalent), sector radius, encoder type, brake, pan range, power, stop category | Each decision Decided or Deferred with a trigger |
| P3-6 | Full hardware review before CP2 (B-P3-14): electronics (drives, MCU, host, encoders, relays, contactor, E-stop chain), motors, power (mains PSU, battery or mains + battery buffer, O18), mechanisms (belts, pulleys, bearings, sector, ring, tensioners, guards), cabling and the safety chain; open verifications (S1 80 A at 24 V derating, 8M GT2 minimum teeth, S1 encoder inputs) | Each item has a datasheet source and a cost; total within the US$1,500 budget (O16); the user signs CP2 |

**Hardware and software needed:** `cad` venv; drive and motor datasheets.
**Decisions to close here:** D-06, D-07, D-08, D-09, D-11, D-12, D-13 (D-14 is proposed here, closed in Phase 8).
**Open items owned:** O4, O5, O6, O9.
**Risks:** R5, R6, R10.
**Verification checklist:** [x] hand calculation agrees with the script within 10 % (4 %) [x] worst-case pose identified [x] margins met (hand-operable basis) [ ] P3-6 hardware review [ ] CP2 sign-off.

**Documentation to collect:**

| Document | Why | Needed by stage | Source or search hint | Verify? |
|---|---|---|---|---|
| Datasheets for the candidate BLDC drives (ODrive S1/Pro, mjbots moteus-x1/n1, CubeMars AK series) | Torque and speed ratings, CAN protocol, STO | P3-4 | Vendor sites | Yes |
| Planetary gearbox datasheets (backdrive efficiency, backlash, rated torque) | Reduction stage 1 | P3-4 | Vendor sites | Yes |
| Timing belt design guide (HTD/GT profiles: power rating, minimum pulley teeth, tension) | Belt stage sizing | P3-4 | Gates or Optibelt design manuals | Yes |
| Encoder datasheets (MT6835, AS5047P) | Resolution and interface | P3-5 | Vendor sites | Yes |

**Forward dependencies:** F-03, F-06, F-08, F-09.
**Re-entry rule:** any change to $L_f$, $L_r$, masses or ranges reruns P3-3 and P3-4. If the margin falls below target, reopen D-06.
**Notes for the package writer:** size for the worst pose (boom at its extreme tilt with the largest imbalance) and for a jam case (collision torque limit). Report the backdrive torque, because manual override depends on it.

---

### Phase 4: CAD of the existing jib (SA1 to SA5)

**ID and package file:** Phase 4, `docs/P4_package.md`
**State:** Not started
**Objective:** Model every SA1 to SA5 part parametrically in CadQuery from `dimensions.yaml`, verified, and exported one STEP AP214 per part plus sub-assemblies.
**Why this phase is here:** the kit is designed against these parts, and SolidWorks Motion needs them with correct mass.

**Entry criteria:** CP1 and CP2. No STEP file (existing jib or kit) is built before CP2 is signed after the P3-6 hardware review (B-P3-14, user decision 2026-12-21).
**Exit criteria (G4):**
- Every part script builds.
- Every STEP re-imports with the AP214 header, exactly one valid solid, the right product name and colour, and a bounding box equal to the yaml-derived size (±0.15 mm).
- FRONT/LEFT/TOP/ISO renders reviewed.
- Interface faces for IF-05/IF-06 modelled in detail.
- Sub-assemblies SA1 to SA5 exported.
- Materials and densities assigned on every part.

**Scope in / out:** in: parts, sub-assemblies, renders, verify. Out: kit parts.
**Deliverables:** `cad/parts/sa1xx..sa5xx/*.py`, `out/01_STEP_parts/JIB-1xxxx..5xxxx_*.step`, `out/03_STEP_assemblies/SA1..SA5.step`.

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P4-1 | `cad/lib`: XCAF AP214 single-part exporter, verifier, renderer, mass properties (written fresh per the drawing-to-cad `tool-specs.md`) | Smoke tests pass |
| P4-2 | SA1 dolly: one part per frame member (weldment-ready, D-18), casters as sub-assemblies (swivel + wheel), tripod legs, crown | Verify passes; renders reviewed |
| P4-3 | SA2 fulcrum: pan base, yoke plates, tilt shaft, bearing housings, kingpost | Verify passes; IF-05/IF-06 faces present |
| P4-4 | SA3 boom: segments with faceted profile (sketch-extrude), hole rows as simple cuts; spreader; stays as cosmetic straight bodies | Verify passes |
| P4-5 | SA4 counterweight; SA5 leveling cradle, head envelope, rigid virtual leveling link for Motion (D-19) | Verify passes |
| P4-6 | Sub-assemblies SA1 to SA5 placed from the skeleton | Interference-free at the home pose |

**Hardware and software needed:** `cad` venv.
**Decisions to close here:** D-18, D-19.
**Open items owned:** none new; flags collected for CP3.
**Risks:** R13.
**Verification checklist:** [ ] per-part verify [ ] renders looked at [ ] FeatureWorks build order followed (base extrude/revolve → cuts → holes → chamfers/fillets last) [ ] threads cosmetic [ ] every non-stated value logged.

**Documentation to collect:**

| Document | Why | Needed by stage | Source or search hint | Verify? |
|---|---|---|---|---|
| drawing-to-cad `modelling-rules.md`, `export-and-verify.md`, `assembly.md` | Build order and export rules | All | Skill references | No |
| CadQuery and OCP docs for the pinned version | API details | All | cadquery.readthedocs.io | Yes |
| SolidWorks help: FeatureWorks recognisable features; weldment structural members | Make recognition work | P4-2 to P4-5 | SolidWorks help | Yes |
| Standard RHS/SHS and tube size tables (EN 10219 / EN 10210) | Snap sections | P4-2, P4-4 | Steel section tables | Yes |

**Forward dependencies:** F-02.
**Re-entry rule:** a `dimensions.yaml` change reruns `build_all.py` for the affected parts (L7).
**Notes for the package writer:** the "drawing sheet" of the drawing-to-cad skill is replaced by `dimensions.yaml` plus the reference frames. "As drawn" becomes "as measured": never improve the existing jib silently; flag it.

---

### Phase 5: CAD of the motion kit (SA6)

**ID and package file:** Phase 5, `docs/P5_package.md`
**State:** Not started
**Objective:** Design SA61 to SA65 against the modelled interfaces, clamp-on and adjustable, with guards and cable routing.
**Why this phase is here:** it turns the CP2 decisions into hardware that fits the real jib.

**Entry criteria:** CP2 (signed after P3-6); P4-3 (SA2) verified.
**Exit criteria (G5):**
- Kit parts verified like Phase 4.
- Adjustable range ≥ ±10 mm `[assumed]` at IF-05 and IF-06.
- Clamp and bracket stress hand calculations (or simulation validated against a hand calculation) show a safety factor ≥ 3 on yield at peak torque plus the jam load.
- Guards cover all nips.
- Cable service loop length computed for ±170° pan.
- Bought-out envelopes at catalogue size.

**Scope in / out:** in: kit mechanics, enclosure and handset envelopes. Out: PCB layout.
**Deliverables:** `cad/parts/sa6xx/*.py`, `out/01_STEP_parts/JIB-6xxxx_*.step`, `out/03_STEP_assemblies/SA6.step`, `out/sizing/P5_structural.md`.

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P5-1 | SA61 pan drive: split ring, motor bracket, cam tensioner with quick release | Fits the IF-05 band ±10 mm; belt wrap ≥ 6 teeth on the small pulley (*verify against belt guide*) |
| P5-2 | SA62 tilt drive: clamp-on sector, belt anchors, motor bracket, idlers | Covers the full tilt range + 5° `[assumed]`; clears stays and leveling cables |
| P5-3 | SA63 encoder mounts on both axes | Air gap and runout within the encoder datasheet |
| P5-4 | SA64 enclosure and SA65 handset envelopes and mounts | Mounted beside the existing controller; accessible |
| P5-5 | Structural check of clamps and brackets; fastener retention | SF ≥ 3 `[assumed]` documented |

**Decisions to close here:** none new (implements D-06 to D-13).
**Open items owned:** O1, O2 (closed by design-around), O11 (enclosure mains layout space).
**Risks:** R4, R9, R10, R11.
**Verification checklist:** [ ] verify per part [ ] slots cover the uncertainty [ ] guards [ ] SF documented [ ] removal under 30 min plausible (count of fasteners and tools).

**Documentation to collect:**

| Document | Why | Needed by stage | Source or search hint | Verify? |
|---|---|---|---|---|
| Chosen motor/gearbox/drive STEP models and datasheets | Envelopes and mounting | P5-1, P5-2 | Vendor downloads | Yes |
| Belt and pulley catalogue (tooth profile drawings, split/taper-lock hubs) | Ring and pulley geometry | P5-1, P5-2 | Gates or Optibelt | Yes |
| ISO 13857 (safety distances to prevent reaching danger zones) | Guard design | P5-1, P5-2 | ISO | Yes |

**Forward dependencies:** F-09.
**Re-entry rule:** a changed IF-05/IF-06 dimension or drive choice reruns P5-1/P5-2 and P6.
**Notes for the package writer:** every clamp must hold without relying on friction alone where a slip would drop or swing the boom. Prefer a positive engagement (existing holes) for the tilt sector.

---

### Phase 6: Assemblies, verification and SolidWorks Motion hand-off

**ID and package file:** Phase 6, `docs/P6_package.md`
**State:** Not started
**Objective:**
- Assemble JIB_TOP and JIB_TOP_MOTORISED.
- Sweep the ranges for interference.
- Reproject the CAD into the video frames as the accuracy check.
- Collect all flags.
- Write the SolidWorks Motion hand-off notes.

**Why this phase is here:** this is the integration stage for the CAD; it is the last check before the user's SolidWorks work and before anything is bought.

**Entry criteria:** G4, G5.
**Exit criteria (CP3):**
- Zero interferences across the ψ and θ grid (step ≤ 5° `[assumed]`).
- Reprojection overlay in ≥ 1 frame per sub-assembly, with edges within the grade tolerance.
- `build_all.py` rebuilds from a clean `out/` with no errors.
- `DIMENSION_LOG.md` and `SW_MOTION_NOTES.md` written.
- Flag batch presented, and the user has decided each flag.

**Deliverables:** `out/03_STEP_assemblies/JIB_TOP*.step`, `out/DIMENSION_LOG.md`, `out/SW_MOTION_NOTES.md` (mates, joints, masses, drive input profiles), the reprojection overlays (scratchpad, linked), `cad/build_all.py`.

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P6-1 | Top assemblies from the skeleton | Opens in SolidWorks as an assembly with named components |
| P6-2 | Interference sweep across ψ, θ | Report: zero clashes, or flags |
| P6-3 | Reprojection check using COLMAP poses | Overlays reviewed; offsets fed back as diffs |
| P6-4 | Motion notes: mate list (concentric pan/tilt, virtual leveling link), materials, motion drivers (keyframe profiles from §5.6), expected torques from P3 | Notes complete |
| P6-5 | Flag batch (CP3) | User decisions recorded in L3 |

**Risks:** R2, R4, R14.
**Verification checklist:** [ ] sweep [ ] overlays [ ] clean rebuild [ ] logs [ ] CP3.
**Documentation to collect:** SolidWorks Motion help (motors, mates, results plots); drawing-to-cad `assembly.md`.
**Re-entry rule:** any part change reruns P6-1 to P6-3.
**Notes for the package writer:** SolidWorks Motion does not simulate cables. The leveling uses a rigid virtual link that has the same kinematics; say so in the notes.

---

### Phase 7: SolidWorks FeatureWorks and Motion (user-run)

**ID and package file:** Phase 7, `docs/P7_package.md`
**State:** Not started
**Objective:** The user rebuilds the features in SolidWorks and runs Motion. The assistant interprets the results and feeds them back.
**Entry criteria:** CP3; F-02 confirmed.
**Exit criteria (G7):**
- FeatureWorks recognition result recorded per part (recognised, partial, failed + reason).
- Motion torque and speed for the scripted profiles within 15 % `[assumed]` of P3.
- If not, the sizing is updated through a diff.

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P7-1 | FeatureWorks pass | Recognition table; failures fixed in the CadQuery source and re-exported |
| P7-2 | Motion study (pan sweep, tilt sweep, combined keyframe move) | Torque/speed plots exported; compared with P3 |

**Risks:** R13, R14, R5.
**Documentation to collect:** SolidWorks FeatureWorks and Motion help for the installed version.
**Re-entry rule:** P7-2 reruns after any change to drive choice or masses.
**Notes for the package writer:** the user runs SolidWorks on Windows. Give them clear step lists and ask for screenshots or CSV exports of the plots.

---

### Phase 8: Electronics and firmware on the bench

**ID and package file:** Phase 8, `docs/P8_package.md` (modules M1 to Mn)
**State:** Not started
**Objective:** Build and prove the drive, MCU, handset and safety chain on a bench rig: one axis first (motor + gearbox + a flywheel or arm that matches the reflected inertia), then two.
**Why this phase is here:** the safety layer and control quality are proven where a mistake costs nothing.

**Entry criteria:** CP2 (drive chosen); bench parts bought under a limited early purchase. This is the only purchase before Phase 10, approved by the user.
**Exit criteria (G8):**
- E-stop removes drive power with the MCU running and with the MCU halted. Independent test; time to torque-off recorded `[measured]`.
- Link-loss stop ≤ 250 ms `[assumed]` `[measured]`.
- Soft limits hold on the device even with a hostile host command.
- Joystick shaping and jerk limits verified by encoder logs.
- Teach-by-hand records positions.
- IF-10 message set defined and documented (closes O14).
- 2 h soak `[assumed]` with no faults.

**Stages (modules):**

| ID | Work | Acceptance criteria |
|---|---|---|
| M1 | Toolchain skeleton: build, flash, log, blink; drive configured over CAN | Repeatable from the README |
| M2 | Drive bring-up on the bench rig with current limits low | Motor follows velocity commands; faults clear cleanly |
| M3 | Output encoder read and dual-loop position control | Position error logs within spec |
| M4 | Safety chain: E-stop/STO, arm/disarm, watchdogs, link-loss, limits | Each failsafe proven by an independent test |
| M5 | Handset input and joystick shaping | Logs show expo, deadband and jerk limits |
| M6 | MCU ↔ host message set (IF-10) | Spec in `control/docs/IF-10.md`; loopback test |
| M7 | Soak and timing under load | Loop-time histogram, no overruns |

**Decisions to close here:** D-10, D-14.
**Open items owned:** O9, O11, O14.
**Risks:** R6, R10, R15.
**Verification checklist:** [ ] each M gate [ ] safety tests recorded with method and date.

**Documentation to collect:**

| Document | Why | Needed by | Source or search hint | Verify? |
|---|---|---|---|---|
| Drive manual: CAN protocol, STO wiring, limits, error codes | Integration and safety | M2, M4 | Vendor | Yes |
| Teensy 4.1 (i.MX RT1062) reference and FlexCAN_T4 library docs | CAN-FD and timers | M1, M2 | PJRC, library repo | Yes |
| PSU datasheet; IEC 60204-1 (stop categories, E-stop) for guidance | Safety design | M4 | IEC | Yes |
| Encoder datasheet and application note (magnet placement) | Read and mount | M3 | Vendor | Yes |

**Re-entry rule:** firmware changes to limits or the safety logic rerun M4 in full.
**Notes for the package writer:**
- Bench rig first, with current limits low and no arm or flywheel near hands at speed.
- Mains wiring of the PSU is done by a qualified person (O11).
- No firmware change is ever tested first on the jib.

---

### Phase 9: Host software and network control

**ID and package file:** Phase 9, `docs/P9_package.md`
**State:** Not started
**Objective:** The Pi service: preset and keyframe store, web UI, VISCA-over-IP and OSC listeners, Companion integration. Every command passes through the MCU's limits.
**Entry criteria:** G8 (IF-10 defined).
**Exit criteria (G9):**
- Presets and keyframes survive a reboot (backup/restore tested).
- A VISCA preset recall from a real switcher/Companion moves the bench rig.
- Unauthenticated requests are refused.
- Fuzzed or out-of-range commands are clamped or refused by the MCU (independent test).

**Stages:**

| ID | Work | Acceptance criteria |
|---|---|---|
| P9-1 | Host core and the IF-10 client | Reconnect and heartbeat tests |
| P9-2 | Preset and keyframe store, editor UI, playback with hold-to-run | Store and restore |
| P9-3 | VISCA-over-IP subset and OSC; token auth; isolated network | Real-client test |
| P9-4 | Device-limit adversarial test | Pass |

**Decisions to close here:** D-15.
**Open items owned:** O12.
**Risks:** R16.
**Documentation to collect:** Sony VISCA-over-IP command list (*verify against docs*); OSC 1.0 spec; Bitfocus Companion module docs; the user's switcher software docs (F-07).
**Re-entry rule:** IF-10 changes rerun P9-1 and P9-4.
**Notes for the package writer:** the UI never holds a limit that the device does not also enforce.

---

### Phase 10: Procurement and fabrication

**ID and package file:** Phase 10, `docs/P10_package.md`
**State:** Not started
**Objective:** Buy bought-outs and make the kit parts (machining, laser cutting, 3D-printed guards).
**Why this phase is here:** it is the irreversible spend, so it sits behind a validation gate.
**Entry criteria (validation gate):** G6 (CP3), G7, G8 passed. The tilt hand-operable bound (B-P3-11) is confirmed by the operator's answers or a bench hold-force measurement; otherwise a passive spring counterbalance is added or the top soft limit lowered. Fabrication drawings exported from SolidWorks by the user.
**Exit criteria (G10):**
- Parts received and inspected against the drawings `[measured]`.
- Kit pre-assembled on a mock interface (a printed or plywood template of the IF-05/IF-06 geometry).

**Stages:** P10-1 drawings and process choice; P10-2 order/make; P10-3 inspection; P10-4 mock-interface pre-assembly.
**Risks:** R4.
**Documentation to collect:** process design guides (laser cut, machining tolerances); supplier quotes.
**Re-entry rule:** an interface change after ordering → assess whether the slots absorb it before remaking anything.
**Notes for the package writer:** order adjustable parts first. Any part whose fit depends on a grade C/D dimension is made last or made adjustable.

---

### Phase 11: Integration on the jib

**ID and package file:** Phase 11, `docs/P11_package.md`
**State:** Not started
**Objective:** Install the kit on the real jib outside service times; fit, then restrained and low-speed tests, tuning and safety proof.
**Entry criteria:** G9, G10. The church agrees to an installation window. An empty hall for the motion tests.
**Exit criteria (G11):**
- Fit within the slot ranges (deviations from the CAD recorded `[measured]` and fed back to `dimensions.yaml` through a diff).
- E-stop, link-loss, limits and collision stop proven on the jib by test.
- First boom mode measured and $j_{max}$/notch tuned.
- Manual override verified: belt released, free mode, power off.
- Noise acceptable to the user and the church.

**Stages:** P11-1 fit and cable routing; P11-2 safety tests with the boom at low speed caps; P11-3 tuning (resonance, gains, limits, no-go zones); P11-4 full-feature test (joystick, presets, keyframes, network).
**Risks:** R6, R7, R8, R9, R11.
**Re-entry rule:** any firmware safety change reruns P11-2.
**Notes for the package writer:** no motion over people until P11-2 passes. During tests, keep the hall area under the boom's reach clear.

---

### Phase 12: Commissioning and handover

**ID and package file:** Phase 12, `docs/P12_package.md`
**State:** Not started
**Objective:** Train the operators, write the procedures, first services with the motion kit.
**Entry criteria:** G11.
**Exit criteria (G12):**
- Operator quick guide and pre-service checklist (E-stop test, limits check, balance check) in use.
- Two services `[assumed]` run without a safety event.
- Removal and manual-mode fallback procedure documented.

**Stages:** P12-1 procedures; P12-2 training; P12-3 supervised services and feedback; P12-4 final as-built update of CAD and blueprint.
**Risks:** R9.
**Re-entry rule:** n/a (feedback becomes new diffs).

### 10. Forward dependencies

| ID | Value or input | Needed in | Can be gathered in | How to gather cheaply | State |
|---|---|---|---|---|---|
| F-01 | Jib and remote head make/model | 2, 3 | 1 (now) | Zoom 4K frames on the printed text; web search | Open |
| F-02 | SolidWorks version and whether the licence includes Motion and FeatureWorks (Premium, or Simulation Professional) | 7 | 0 (now) | User checks Help → About and the Add-Ins list (2 min) | Gathered (Phase 0): user confirmed Motion and FeatureWorks available; version still to record |
| F-03 | Remote head + camera + lens mass and envelope | 2, 3 | 1 to 2 | User does not know (Phase 0). Identify from the 4K frames (F-01); otherwise size for an envelope of 6 to 15 kg `[assumed]` | Open (video only) |
| F-04 | Counterweight plate count and masses | 2, 3 | 1 | Count plates in the 4K frames; read the printed masses on the plates | Open |
| F-05 | (Optional) any one true dimension from the church (e.g. one boom segment length, or the dolly width), sent by someone on site | 2 | Any time | Not possible: the user cannot get anyone to measure (Phase 0) | Not needed (unavailable) |
| F-06 | Pan and tilt ranges and typical speeds actually used in services | 3 | 1 to 2 | An experienced operator contacted by the user (the user has not operated the jib); questions in `docs/operator_questions.md`. The footage shows only the parked pose | Open |
| F-07 | Control-room setup: switcher/streaming software (vMix, ATEM, OBS), Companion use, network access at the jib position | 9 | Now | User describes it | Open |
| F-08 | Budget envelope for the kit | 3 (drive choice) | Now | User stated "relatively affordable for a church that can afford a jib" (Phase 0); numeric ceiling in O16 | Open (qualitative given) |
| F-09 | Lead times and availability of the candidate drives/motors in the user's country | 3, 10 | 3 | Supplier checks | Open |
| F-10 | GitHub account and whether `gh` may be installed | 0 | Now | User approved installing `gh` and a public repo (Phase 0) | Gathered (Phase 0) |
| F-11 | Test equipment on hand (multimeter, bench PSU, scope) | 8 | Now | User lists it | Open |

### 11. Assumptions register

| ID | Assumption | Why assumed | If wrong | Verified in | State |
|---|---|---|---|---|---|
| A-01 | iPhone XR main camera at 4K60 with standard stabilisation; intrinsics roughly constant within a short span | Metadata shows an iPhone XR; stabilisation crop varies slightly | Triangulation residuals grow; use shorter spans or per-frame intrinsics | 2 | Open |
| A-02 | The jib configuration (segments, counterweight) is identical across all clips | All clips are within 3 min on one evening `[measured: ffprobe]` | Per-clip dimensions disagree; treat clips separately | 1, 2 | Open |
| A-03 | The boom is statically balanced within ±80 N·m across the tilt range (B-P2-13); superseded for sizing by the pendulum torque (B-P3-08) and the hand-operable bound ≤ 165 N·m (B-P3-11) | Typical operation of counterweighted jibs | Larger tilt torque; motor resize; brake decision changes | 3, 11 | Open |
| A-04 | Head + camera ≈ 10 kg | Typical for an L-shaped broadcast remote head with a camcorder | Inertia and torque change proportionally | 2, 3 | Open |
| A-05 | Counterweight ≈ 50 kg at $L_r$ ≈ 1.5 m; $L_f$ ≈ 5 m | Rough read of the footage | Sizing changes | 2 | **Closed** (B-P2-02): superseded by measurement, $L_f$ 9.72 m (C), $L_r$ 2.34 m (C), counterweight 60 to 120 kg (D) |
| A-06 | The leveling is a cable parallelogram with equal pulleys at the fulcrum and the nose | Visible parallel cables with swaged ends | Leveling model and virtual link change | 2, 4 | Open |
| A-07 | The rotating part above the tripod's pan bearing offers a clampable cylindrical or prismatic band | Common jib pan-head design | Pan drive concept changes (e.g. a friction wheel or a ring on the bowl) | 2 (O1), 3 (CP2) | Open, partly verified (B-P2-03): Ø163 mm disc about 35 mm tall at 1.65 to 1.68 m (D); alternative is the rotating upright (80 × ≥140 mm box) |
| A-08 | Existing bolt holes at the boom fulcrum section can take a sector clamp | Hole rows visible near the fulcrum | Sector uses a clamp saddle instead | 2 (O2) | **Refuted** for the boom at F (B-P2-04). Tilt motor bracket on the existing 3-hole column of the yoke upright; sector clamped to the boom with an adjustable saddle |
| A-09 | Mains power is available at the jib position | Extension sockets on the boom | Battery option needed | 3 | Open: reviewed with O18 in P3-6 |
| A-10 | An operator is always at the jib when the kit is armed | Live service practice | Remote-only operation would need far stronger safeguards | 3, 11 | Open |
| A-11 | The sockets on the boom are BS 1363 type, usable as a scale reference | Visual: three rectangular pins and the faceplate shape | Drop that reference | 2 | Open |

### 12. Glossary

- **SfM (structure from motion):** recovering 3D points and camera positions from overlapping photos. **COLMAP** is a widely used SfM program.
- **Triangulation:** finding a 3D point from its pixel position in two or more images whose camera poses are known.
- **Scale reference:** an object of known size in the scene. SfM alone gives shape but not size.
- **STEP AP214:** a neutral CAD exchange format that carries solids, names and colours.
- **FeatureWorks:** the SolidWorks add-in that turns an imported solid back into editable features (extrudes, holes, fillets).
- **FOC (field-oriented control):** a way of driving a brushless motor that gives smooth, quiet torque, including at very low speed.
- **STO (safe torque off):** a drive input that removes the motor's ability to produce torque, independently of the drive's software.
- **Omega drive:** a belt fixed at both ends that wraps around a driven pulley between two idlers, forming an Ω. It gives limited-angle motion with no backlash.
- **Backdrivable:** able to be moved by pushing on the output, with the motor turned by the load.
- **Jerk:** the rate of change of acceleration. Limiting it makes starts and stops look smooth on camera.
- **Kingpost and stays:** the mast above the fulcrum and the tensioned cables from it that stop the boom sagging.
- **Leveling parallelogram:** the linkage (here cables) that keeps the head platform level as the boom tilts.
- **VISCA-over-IP:** Sony's PTZ camera control protocol carried over UDP; most switchers and Companion can send it.
- **OSC (Open Sound Control):** a simple network message format common in show control.

---

## PART II: LIVING STATE

### L1. Revision log

| Rev | Date | Summary | Diffs applied | Gates rerun |
|---|---|---|---|---|
| 1.0 | 2026-12-21 | First version, from the approved plan and the user's decisions | None | None |
| 1.1 | 2026-12-21 | User answers: SW Motion and FeatureWorks available; affordability goal; head/camera unknown; no on-site measurement possible; public repo; `gh` installed | B-P0-01 to B-P0-06 | None |
| 1.2 | 2026-12-21 | Front truss sections recorded; strictness confirmed | B-P1-01 | None |
| 1.3 | 2026-12-21 | CP1 review: measured arm lengths and load budget, interface design-arounds, R17, O17; register accepted, gate held for option A | B-P2-01 to B-P2-12 | None (Phase 3 not started) |
| 1.4 | 2026-12-21 | CP1 signed off: register rev 3 (50 of 56); tilt imbalance ±80 N·m; pan J range 2,030 to 2,600 kg·m², design point 160 N·m; F_height 2029 mm; O17 closed (two-sided yoke) | B-P2-13 to B-P2-15 | None (Phase 3 not started) |
| 1.5 | 2026-12-21 | Phase 3 P3-1 to P3-5: skeleton, envelope −9.0/+38.4° (soft −5/+33°), mass model ($J_\psi$ ≈ 3,300 kg·m², pendulum tilt torque), tilt sized on the hand-operable bound, all-belt S1 + D6374 drive at 24 V, contactor + phase-short E-stop (no STO). CP2 decisions recorded as provisional; P3-6 hardware review added; no STEP files until CP2 | B-P3-01 to B-P3-16 | Yes: `CLAUDE.md` decisions summary, user profile and sync note |

### L2. Blueprint diff register

| ID | Section | Old | New | Reason | Affects custom instructions? | State |
|---|---|---|---|---|---|---|
| B-P0-01 | §1 goals; L3 D-06, D-10; L4 O16 | No cost goal | G7 affordability; cost weighted at CP2; O16 budget ceiling, default USD 1,500 `[assumed]` | User: "relatively affordable for a church that can afford a jib" | No | Applied |
| B-P0-02 | §10 F-02; L4 O7 | Open | Gathered / Closed: Motion and FeatureWorks available | User confirmed | No | Applied |
| B-P0-03 | §10 F-03 | Ask the church about the head | Identify from frames, else size for 6 to 15 kg `[assumed]` | User does not know the camera or head | No | Applied |
| B-P0-04 | §10 F-05 | Optional site measurement | Not needed (unavailable) | User cannot get anyone to measure | No | Applied |
| B-P0-05 | L3 D-17 | Private GitHub remote (default) | Public GitHub remote (decided) | User chose public | No | Applied |
| B-P0-06 | §10 F-10; L4 O8 | `gh` missing | `gh` 2.108.0 installed; auth pending | User approved install | No | Applied |
| B-P1-01 | §8.1 SA3 Boom row; §5.1 SA3 | "Lighter labelled front sections" | "Front sections are a light-coloured (aluminium-look) lattice truss; rear and fulcrum are grey faceted box sections" `[measured: video, grade C]` | P1-5 observation (IMG_4257 f00420 to f00535) | No | Applied |
| B-P2-01 | §5.5; L3 D-14 | J ≈ 510 kg·m²; ≈ 100 N·m; ω ≤ 0.2 rad/s | J ≈ 2,300 kg·m²; ≈ 150 N·m peak; ω ≤ 0.10 rad/s; D-14 wording 2,300 | Measured arm lengths and counterweight | No | Applied |
| B-P2-02 | §11 A-05 | Open | Closed, superseded by measurement | P2 results | No | Applied |
| B-P2-03 | §11 A-07 | Open | Partly verified (Ø163 disc / rotating upright) | P2 results | No | Applied |
| B-P2-04 | §11 A-08 | Open | Refuted at F; yoke hole column + boom saddle | P2 results | No | Applied |
| B-P2-05 | §7 IF-05; L4 O1 | BLOCKER | Design-around; choose at CP2 | P2 results | No | Applied |
| B-P2-06 | §7 IF-06; L4 O2 | BLOCKER | Design-around; boom section at F open | P2 results | No | Applied |
| B-P2-07 | §9 Phase 2 exit 4; P2-6 | Balance within 15 % | Bounded check; 15 % test at P3-3 | Front masses not observable | No | Applied |
| B-P2-08 | §9 Phase 2 exit 1 | Every needed entry filled | Kept (option A chosen by the user) | 37 empty entries at review | No | Applied |
| B-P2-09 | L5 | n/a | R17 jib motion during clips | IMG_4255 | No | Applied |
| B-P2-10 | L4 | n/a | O17 single upright or yoke | Far side unseen | No | Applied |
| B-P2-11 | L6 | n/a | P1-3, P2-1 to P2-7 rows | Gate record | No | Applied |
| B-P2-12 | Header; L1 | Rev 1.2 | Rev 1.3, CP1 held | Gate record | No | Applied |
| B-P2-13 | §5.5 tilt; A-03; SA62 row | Static imbalance ±30 N·m `[assumed]` | ±80 N·m `[assumed]`: one 1.25 kg plate step at 2.34 m (29 N·m) plus 0.5 kg head-side error at 9.72 m (48 N·m) | A crew balances in plate steps; ±30 N·m is finer than achievable | No | Applied |
| B-P2-14 | §5.5 pan sizing and power | J range 2,170 to 2,500 kg·m²; design point 150 N·m; L_f grade C; 15 W | J range 2,030 to 2,600 kg·m²; design point 160 N·m; L_f grade D (±0.8 m); 16 W | L_f nose-tip ray angle 0.48° fails the 5° gate; the upper J gives 153 N·m | No | Applied |
| B-P2-15 | Header; L1; phase table; L6 | Rev 1.3, CP1 held | Rev 1.4, CP1 passed | Gate record (user sign-off) | No | Applied |
| B-P3-01 | L4 O5 | 50 kg at 1.5 m `[assumed]` | 60 to 120 kg at 2.34 m `[measured: video, grade D]` | Phase 2 | No | Applied |
| B-P3-02 | L3 D-08 reason | Uses existing holes | Sector clamps on (no usable holes at F) | Phase 2 finding | No | Applied |
| B-P3-03 | Phase 3 P3-2 | Ranges from the footage | Ranges from the operator (C1); footage shows the parked pose only | Footage has no range | No | Applied |
| B-P3-04 | L4 O6; operating range | θ −30° to +45° | Envelope −9.0° to +38.4°; soft limits −5° to +33° (user) | Default geometrically impossible | No | Applied |
| B-P3-05 | L5 | n/a | R18 counterweight crush | P3-2 | No | Applied |
| B-P3-06 | dimensions.yaml note; L4 | Disc = levelling pulley | Disc = tilt lock (C2); O19 levelling geometry | C2 answer | No | Applied |
| B-P3-07 | §5.5 pan | J 2,030–2,600; 160 N·m | J ≈ 3,300 (2,700–4,000); design 267–339 N·m | P3-3 mass model | No | Applied |
| B-P3-08 | §5.5 tilt; A-03; SA62 | ±80 N·m | Pendulum $\tau_g$ −53..+331 N·m plus ±80 N·m | Hanging counterweight | No | Applied |
| B-P3-09 | L5; O9 | n/a | R19 power-off swing | P3-3 | No | Applied |
| B-P3-10 | F-06 | The user operates it | An experienced operator contacted by the user | User has not operated the jib | Yes | Applied |
| B-P3-11 | §5.5 tilt basis; Phase 10 entry | n/a | Hand-operable bound ≤ 165 N·m; gate before Phase 10 | 174 N hold not plausible | No | Applied |
| B-P3-12 | §5.8; SA64; D-14; IF-13 | E-stop → STO | Contactor on the 24 V bus + NC phase-short relays | S1 has no STO | No | Applied |
| B-P3-13 | L3 D-06 to D-14 | Default (open) | Decided (user), provisional until P3-6; D-11 24 V | CP2 answers | Yes | Applied |
| B-P3-14 | §9.0; Phase 3, 4, 5 entry | CP2 on the P3-5 memo; SA1 before CP2 | P3-6 hardware review; no STEP files until CP2 | User request | No | Applied |
| B-P3-15 | L4; A-09 | n/a | O18 power source | User raised batteries | No | Applied |
| B-P3-16 | L4 O4, O5, O6, O9, O16; L5 R5, R6, R10 | Pre-P3 values | P3 results | Phase 3 results | No | Applied |

### L3. Decision register

| ID | Decision | Options | Reason | Closes in | State |
|---|---|---|---|---|---|
| D-01 | Dimensions come from the video only; no further site access | Site measurements / re-shoot / video only | User stated: no more access | n/a | Decided |
| D-02 | Scope: motorise boom pan and tilt only; the remote head is kept untouched | Boom only / boom + head / + dolly | User stated | n/a | Decided |
| D-03 | Control modes: smoothed joystick, presets and keyframes (incl. teach-by-hand), manual override, network control | Any subset | User stated (all four) | n/a | Decided |
| D-04 | CAD in CadQuery → STEP AP214, built for SolidWorks FeatureWorks rebuild and SolidWorks Motion | n/a | User stated | n/a | Decided |
| D-05 | No transcoding for analysis; frames extracted directly from the .mov files; proxies for viewing only | Transcode to MP4 / extract directly | Avoid generation loss (approved plan) | n/a | Decided |
| D-06 | Actuator: BLDC + FOC, all-belt. Per axis an ODrive S1 drive + D6374 motor, two 4:1 belt stages and an 8M GT2 30 mm final stage (tilt sector r ≈ 300 mm, N ≈ 171; pan ring r ≈ 200 mm, N ≈ 114); no planetary | All-belt S1 + D6374; NEMA 34 servo + 10:1 planetary + belts (B′); integrated AK80-64; closed-loop stepper; worm | Cheapest that meets both axes (≈ US$1,000–1,100 both axes), no gear backlash, back-drive ≈ 10 N·m (`out/sizing/P3_sizing.md` P3-4/5) | 3 | Decided (user, 2026-12-21; provisional until P3-6) |
| D-07 | Pan drive: split timing-belt ring (r ≈ 200 mm `[assumed]`) clamped to the rotating pan part, motor on the stationary tripod top, quick-release tensioner | Belt ring / friction wheel / gear ring | Clamp-on, zero backlash, manual release | 3 | Decided (user, 2026-12-21; provisional until P3-6) |
| D-08 | Tilt drive: clamped sector (r ≈ 300 mm `[assumed]`) on the +x side, clear of the tilt lock and kingpost, with an open-ended belt omega drive; motor on the yoke 3-hole column | Omega belt / capstan cable / linear actuator / gear sector | Zero backlash, quiet; the sector clamps on (no usable holes at F, A-08 refuted) | 3 | Decided (user, 2026-12-21; provisional until P3-6) |
| D-09 | Absolute output encoder on each axis, plus motor encoders | Motor encoder only / output encoder | True position at power-up; belt compliance | 3 | Decided (user, 2026-12-21; provisional until P3-6) |
| D-10 | Motion MCU Teensy 4.1; host Raspberry Pi 5 | STM32 / ESP32-S3 / Teensy; Pi 5 / Pi 4 / Pi Zero 2 W / no separate host (ESP32 with web UI) | CAN-FD, speed, ecosystem. Cost weighted (G7) | 8 | Default (open) |
| D-11 | Power: **24 V** DC bus (was 48 V); the source (mains PSU, battery or both) is O18, closed in P3-6 | 24 V / 48 V; mains PSU / battery / both | At 24 V the S1 can give its 80 A peak (to verify); SELV; 2,800 rpm headroom against 168 rpm needed | 3 | Decided (user, 2026-12-21; provisional until P3-6) |
| D-12 | No power-off holding brake on tilt; NC phase-short relays (passive braking), the existing tilt lock when parked, and a top soft limit | Spring brake / none + passive measures | A spring brake blocks manual override with power off; phase shorting limits a limp boom to ≈ 0.8 m/s at the nose `[calculated, ±50 %]` | 3 | Decided (user, 2026-12-21; provisional until P3-6) |
| D-13 | Pan range ±170° with a cable service loop; no slip ring | Slip ring / limited range | Simpler, cheaper; to be confirmed by the operator `[assumed]` | 3 | Decided (user, 2026-12-21; provisional until P3-6) |
| D-14 | Stop behaviour: the hardwired E-stop opens the 24 V motor-bus contactor and NC relays short the motor phases (B-P3-12); faults and link loss give a controlled stop (decelerate then disable), with a hardware timer forcing torque-off if not done in 1 s `[assumed]` | Immediate torque-off / controlled stop | No STO on the S1; a coasting boom is worse than a controlled stop | 8 | Decided as concept (user, 2026-12-21); proven in Phase 8 |
| D-15 | Network: VISCA-over-IP subset + OSC + HTTP/WebSocket UI, token auth, isolated network | Any subset | Works with common switchers and Companion | 9 | Default (open) |
| D-16 | Strictness: Standard with Pushback = Strict and Independent verification = Strict for safety items | Light / Standard / Strict | Moving, mains-powered machine near people; CAD phases are low risk | 0 | Decided (user, rev 1.2) |
| D-17 | Repository: local git with a **public** GitHub remote | Local only / private remote / public | User chose public (Phase 0). Nothing confidential, church-identifying or credential-bearing is committed | 0 | Decided |
| D-18 | Dolly frame: one STEP part per structural member plus a frame sub-assembly | Multi-body weldment STEP / per-member parts | Single-body rule; easy SolidWorks weldment rebuild | 4 | Default (open) |
| D-19 | Leveling cables modelled as a rigid virtual link for Motion; cables shown as cosmetic bodies | Virtual link / omit | Motion cannot simulate cables | 4 | Default (open) |

### L4. Open items

| ID | Item | Default | Owner phase | Resolution | State |
|---|---|---|---|---|---|
| O1 | IF-05 pan-drive interface geometry (clamp band on the rotating pan part) | Design around a clamp band with ±10 mm adjustment | 2 (measure), 3 (CP2 choice), 5 (design) | Phase 2: Ø174 flange / Ø163 disc / rotating upright measured (B-P2-05) | Partly resolved (design-around); open until P5-1 |
| O2 | IF-06 tilt-sector interface (boom section, hole pattern at the fulcrum) | Saddle clamp if the holes are not usable | 2, 4, 5 | Phase 2: no boom hole row at F; yoke-upright hole column found; boom section at F not measured (B-P2-06) | Partly resolved (design-around); open until P5-2 |
| O3 | Jib and head make/model | Unknown; estimate from the video | 1 | Not identified in P1-5: the lettering is unreadable at 4K (`work/measure/identification.md`) | Deferred (trigger: any new evidence of make/model) |
| O4 | Head + camera mass | 10 kg (6 to 15 kg band) `[assumed]` | 2, 3 | Not identifiable from video; sized for 10 kg with the band (C3); waiting on the operator (`docs/operator_questions.md`) | Open |
| O5 | Counterweight mass and position | 60 to 120 kg at $L_r$ 2.34 m `[measured: video, grade D]` (90 kg used) | 2 | Phase 2 (B-P3-01); level balance needs ≈ 127 kg in the mass model | Closed (P3) |
| O6 | Pan and tilt ranges and speeds used | Pan ±170°; tilt soft limits −5° to +33° inside the geometric envelope −9.0° to +38.4° `[calculated: skeleton.py]`; nose speed ≤ 1 m/s | 2, 3 | User choice (C1, B-P3-04); confirmation by the operator | Partly resolved |
| O7 | SolidWorks licence includes Motion and FeatureWorks | Assume yes | 0 (F-02) | User confirmed both available (B-P0-02) | Closed (Phase 0) |
| O8 | `gh` not installed; the GitHub remote needs install and auth or the web UI | Install `gh` with user approval | 0 | `gh` 2.108.0 installed to `~/.local/bin` (checksum verified); authenticated; public remote created and pushed | Closed (Phase 0) |
| O9 | **Safety-critical**: manual override versus holding and stopping. Backdrive torque, stop category, and behaviour when power fails mid-move | D-12 + D-14 defaults; backdrive ≤ 30 N·m `[assumed]` | 3 (design), 8 (prove) | Design closed by D-12/D-14: back-drive ≈ 10 N·m at the tilt output, phase-short drift ≈ 0.8 m/s at the nose `[calculated, ±50 %]`; proof in Phases 8 and 11 | Partly resolved |
| O10 | **Safety-critical**: operating policy with people under the boom. Who may arm; hold-to-run for playback; no-go zones; speed caps in services | Operator always present; hold-to-run; no-go zones over aisles; service speed cap at 50 % of $v_{max}$ `[assumed]` | 3 (policy), 11 (prove), 12 (procedure) | | Open |
| O11 | **Safety-critical**: mains wiring of the PSU/enclosure by a qualified person, earthing, RCD | A certified enclosed PSU; a qualified electrician wires and checks it | 8 | | Open |
| O12 | Network security of the control API | Isolated production network + token; no internet exposure | 9 | | Open |
| O13 | Confirm the strictness profile | D-16 default | 0 | User kept the default (rev 1.2) | Closed (Phase 1) |
| O14 | **BLOCKER**: IF-10 MCU ↔ host message set undefined | Define in M6 | 8 | | Open |
| O15 | Effect of iPhone stabilisation on intrinsics | Short spans; check residuals | 1, 2 | | Open |
| O16 | Numeric budget ceiling for the kit hardware | USD 1,500 `[assumed]`, excluding labour | 3 (CP2) | User: 1,500 for the drive hardware of both axes (currency taken as US$) | Closed (P3) |
| O17 | Single upright or two-sided yoke at F (far side never seen) | The kit mounts on the near side only; SA2 modelled with a single upright and flagged | 4 (P4-3) | Two-sided yoke: far cheek seen through the gap below the boom (IMG_4258 f01040 to f01068, f01139); inner gap 149 mm, centred within 3 mm, boom 145 mm (`[measured: video, grade C]`, P2 report Update 6) | Closed (CP1) |
| O18 | Power source for the 24 V bus: mains PSU, battery, or mains + battery buffer (ride-through and a controlled stop on mains loss) | Enclosed certified 24 V mains PSU `[assumed]` | 3 (P3-6) | | Open |
| O19 | Levelling geometry at F (pulley size, cable offsets); the ~150 mm disc is the tilt lock, not the pulley (C2) | Unmeasured; parallelogram assumed | 4 (SA5) | | Open |

### L5. Risk register

| ID | Risk | Symptom or first check | Mitigation | Phase | State |
|---|---|---|---|---|---|
| R1 | COLMAP fails to register the boom-against-ceiling clips | Few registered images, high reprojection error | Single-view metrology, bolt-hole pitch counting, standard sizes; grade C | 2 | Open |
| R2 | Scale error propagates to every dimension | Scale references disagree > 3 % | ≥ 3 independent references; F-05 anchor if possible | 2 | Open |
| R3 | The jib moves during a clip, corrupting triangulation | Large residuals on jib points but not on floor points | Triangulate only over static spans (P1-4) | 1, 2 | Open |
| R4 | Kit does not fit the real jib | Fit check at install | Adjustable slots ±10 mm; positive engagement; mock-interface pre-assembly; adjustable parts made last | 5, 10, 11 | Open |
| R5 | Inertia or friction underestimated, so drives are undersized | P7 Motion torque > P3 estimate | 40 % margin plus +12 % (tilt) and +27 % (pan) motor headroom on D-06; P3-3 J ≈ 3,300 kg·m²; recheck at P7 | 3, 7 | Open |
| R6 | Belt compliance and boom flex cause oscillation or a wobbly shot | Ringing after stops in encoder logs | Output-encoder loop, jerk limits, notch filter at the measured mode; all-belt train (D-06) has no gear backlash but more compliance | 8, 11 | Open |
| R7 | Lateral boom sway at the nose during fast pans | Visible in the shot | Lower $a_{max}$ on pan; S-curves | 11 | Open |
| R8 | Audible noise during services | Subjective test in an empty hall | Belts, FOC, low speeds, damping mounts | 11 | Open |
| R9 | Boom strikes a person or object | Near-miss reports | O10 policy, no-go zones, collision detection, hold-to-run, E-stop | 8, 11, 12 | Open |
| R10 | Manual override too stiff (gear backdrive) or unsafe (sudden free boom) | Backdrive torque test | D-06 back-drives at ≈ 10 N·m (≈ 4 N at the rear handle); quick-release belt; phase-short relays limit a free boom (D-12) | 3, 8 | Open |
| R11 | Cables snag or break at pan | Cable tension at range ends | Service loop, ±170° limit, strain relief | 5, 11 | Open |
| R12 | WSL 7 GB RAM limits COLMAP | Out-of-memory kill | Downscale to 2000 px, one clip at a time, raise the `.wslconfig` limit | 0, 2 | Open |
| R13 | FeatureWorks fails on some imported geometry | Recognition table at P7-1 | Simple feature build order; avoid swept or lofted bodies where an extrude works | 4, 7 | Open |
| R14 | Motion study misrepresents the cable leveling | Head-level check differs from CAD | Virtual rigid link with the same kinematics; documented | 6, 7 | Open |
| R15 | Mains or PSU fault | Inspection | O11; certified PSU; RCD; fuse on the 24 V bus | 8 | Open |
| R16 | A network client commands an unsafe move | Adversarial test P9-4 | Limits enforced in the MCU and drives; auth; isolated network | 9 | Open |
| R17 | The jib moved during a clip, so multi-view triangulation of moving parts is invalid | Residual > 4 px with good picks | Residual and ray-angle (≥ 5°) gates; use a static clip; flag in the clip map (IMG_4255 boom) | 2, 4 | Open |
| R18 | Counterweight crush at the rear: at the +33° soft limit the 60–120 kg plates come down to 147 mm above the floor | Rear clearance at the top limit | Rear keep-out marking, speed limit near the top of the range, stall current limit, Phase 11 test | 3, 11 | Open |
| R19 | Power-off swing: a limp tilt drive at +33° lets the boom swing at up to ≈ 2.3 m/s at the nose | Phase 8 power-cut test | NC phase-short relays (≈ 0.8 m/s, D-12), tilt lock when parked, top soft limit | 3, 8, 11 | Open |

### L6. Gate and results log

| Gate or stage | Date | Result | Evidence | Deviations |
|---|---|---|---|---|
| P0-1 | 2026-12-21 | Passed | Commit c220b7c; `git check-ignore` confirms the videos are ignored | None |
| P0-2 | 2026-12-21 | Passed | Public remote https://github.com/EricBabatunde/camera-jib-motion-kit, `main` tracking `origin/main` | Commits keep the user's normal email (user choice) |
| P0-3 | 2026-12-21 | Passed | `~/.venvs/photo`: opencv-python-headless 5.1.0, pycolmap 4.2.1, numpy 2.5.5, scipy 1.18.1, PyYAML, matplotlib `[docs: pip]`; ffmpeg 6.1.1-3ubuntu5 | None |
| P0-4 | 2026-12-21 | Passed | CadQuery 2.8.0 XCAF export: FILE_SCHEMA AUTOMOTIVE_DESIGN (AP214), 1 valid solid, product name kept, bbox 40×30×10 mm | None |
| G0 | 2026-12-21 | Passed | P0-1 to P0-4 | Strictness profile (D-16/O13) still awaiting user confirmation |
| P1-1 | 2026-12-21 | Passed | 10 proxies in `work/proxies/` (1080p H.264, 96 MB) | None |
| P1-2 | 2026-12-21 | Passed | 407 SfM frames, full-res 2160×3840 upright, sharpest per 12-frame window (`work/tools/extract_frames.py`, `work/frames/index.csv`, 367 MB, gitignored). IMG_4262 sharpness median 101 against 393 to 681 for the others `[measured]` | None |
| P1-3 | 2026-12-21 | Deferred to Phase 2 | Close-up ranges identified in the clip map | Detail frames are extracted on demand per measurement, not in bulk |
| P1-4 | 2026-12-21 | Passed | `work/measure/clip_map.md` | Jib-static status confirmed in Phase 2 |
| P1-5 | 2026-12-21 | Passed (negative) | `work/measure/identification.md`: make/model not identified; front sections found to be lattice truss | O3 deferred |
| G1 | 2026-12-21 | Passed | P1-1, P1-2, P1-4, P1-5 | P1-3 deferred (see above) |
| P1-3 | 2026-12-21 | Closed in Phase 2 | Detail frames extracted on demand, incl. the IMG_4258 bridge set (54 frames, `work/frames/IMG_4258/bridge/`) | None |
| P2-1 | 2026-12-21 | Passed | 56 entries in `cad/params/dimensions.yaml` with target grades and clips | Keys added in Phase 2: `yoke_hole_pattern` |
| P2-2 | 2026-12-21 | Passed | 9 of 10 clips reconstructed (1.2 to 1.4 px); IMG_4258 bridge model 106/106 at 1.31 px; IMG_4262 failed | IMG_4257 valid to f00365 only; IMG_4259 floor invalid |
| P2-3 | 2026-12-21 | Passed | Joint scale via the dolly link; phone ×2, woman and the 25 mm bar agree within 2.7 % (`work/measure/scales.json`, `work/tools/fuse_link.py`) | Chairs rejected (floor level) |
| P2-4 | 2026-12-21 | Passed with gates | Residual and ray-angle gates; IMG_4255 boom motion found (R17) | 4256 scale link invalid (1.1° ray angle) |
| P2-5 | 2026-12-21 | Passed | Edge-line, ray-to-plane and silhouette-cylinder methods (`work/tools/silhouette_cyl.py`) | None |
| P2-6 | 2026-12-21 | Bounded only | CW moment 140 to 280 kg·m against ≈ 220 kg·m front `[assumed]` | Quantitative test moved to P3-3 (B-P2-07) |
| P2-7 | 2026-12-21 | Register accepted by the user | `docs/CP1_review.md`; diffs B-P2-01 to B-P2-12 approved | CP1 held until the measurable SA1/SA2 entries are filled (option A) |
| CP1 | 2026-12-21 | **Passed** (user sign-off) | Register rev 3: 50 of 56 filled (`work/measure/results/*.json`, P2 report Updates 6 and 7, `docs/CP1_review.md` §7); IF-06: no bolt pattern near F, sector clamps on; O17: two-sided yoke, gap 149 mm; IMG_4258 m0 orbit bend (up to 6.7°) found, bridge local floor adopted; F_height 1920 → 2029 mm (user decision) | 6 entries null with reason and bound (not measurable from video: head_mass, tilt_shaft_dia, level_cable_offset, box_front_length, truss_segment_lengths, end_plate_size); most values grade C/D below target |
| P3-1 | 2026-12-21 | Passed | `cad/params/skeleton.py`, `out/sizing/skeleton_sheet.png`, `skeleton.step` (layout reference); `build()` has no jib literals (AST scan) | New key `kingpost_foot_s` (189 mm, grade C) |
| P3-2 | 2026-12-21 | Passed | `cad/sizing/kinematics.py`, `P3_kinematics.json`: envelope −9.0°/+38.4°, ω 0.103 rad/s, levelling ratio tolerance ±1.52 % | Ranges from the user, not the footage (B-P3-03) |
| P3-3 | 2026-12-21 | Passed | `cad/sizing/mass_model.py`: 209.6 kg moving, $J_\theta$ 3,349, $J_\psi$ 3,321 kg·m², CoG 296 mm below the axis; hand check within 4 % | Level balance needs 127 kg, above the measured 60–120 kg |
| P3-4 | 2026-12-21 | Passed (hand-operable basis) | `requirements.py`, `drivetrain.py`: pan 339 N·m design; tilt 575 peak / 185 continuous; D-06 A margins +12 % tilt, +27 % pan; back-drive ≈ 10 N·m | Raw mass-model tilt case gated before Phase 10 (B-P3-11); S1 80 A at 24 V to verify |
| P3-5 | 2026-12-21 | Passed | `out/sizing/P3_sizing.md` CP2 memo; user decisions recorded (B-P3-13) | Provisional until P3-6 |
| CP2 | 2026-12-21 | **Held** | Decisions recorded as provisional; the user asked for a full hardware review first | P3-6 added; no STEP files until CP2 (B-P3-14) |

### L7. Change-impact matrix

| If you change | Rerun |
|---|---|
| Any value in `dimensions.yaml` | Affected part scripts → verify → sub-assemblies → P6-2 sweep → P6-3 reprojection; if mass or arm related, also P3-3, P3-4 and P7-2 |
| $L_f$, $L_r$, head mass or counterweight | P3-3, P3-4 (sizing) → if the margin is broken, reopen D-06 → P5, P6, P7-2 |
| Drive, motor or gearbox choice | P3-4, P5-1, P5-2, P5-5, P6, P7-2; M2 to M4 if after Phase 8 |
| IF-05 / IF-06 geometry | P5-1/P5-2, P5-5, P6, P10 (if ordered: check the slots first) |
| Limits, speeds, jerk or stop behaviour in firmware | M4, P9-4, P11-2 |
| IF-10 message set | M6, P9-1, P9-4 |
| Pan range (D-13) | IF-15 cable loop, P5, P6-2 sweep, firmware limits |
