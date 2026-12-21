# P3-6 Full hardware review (before CP2)

Opened 2026-12-22 under B-P3-14. CP2 is signed only after this review, and no STEP file is built before CP2. Decisions D-06 to D-14 are provisional until it closes.

## 1. Open verifications (closed)

| Item | Result | Source | Effect |
|---|---|---|---|
| S1 peak current at 24 V | **80 A available.** The firmware limits peak current against `dc_bus_overvoltage_trip_level`: flat 80 A up to 36 V, linear down to 40 A at 51 V. On a 24 V bus the trip level can sit at ≤ 36 V, so the full 80 A is usable | `[datasheet: ODrive S1 datasheet, "current vs voltage" chart, docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html]` | D-11 (24 V) confirmed; tilt motor margin +12 % stands. At 48 V the peak would be ≈ 55 A and tilt would fail, so 24 V is required, not just preferred |
| 8M GT2 minimum pulley | **22 grooves** (pitch Ø 2.206 in = 56.0 mm) for 20 and 30 mm widths; 28 grooves for 50 mm | `[datasheet: Gates PowerGrip GT2 Belt Drive Design Manual, 8M power rating tables p.46-47; sprocket P22-8MGT-20 p.103]` | `drivetrain.py` assumption confirmed |
| 8M GT2 30 mm rating at our speed | 22T at 10 rpm: 0.10 hp (74.6 W) → 71 N·m → **2,540 N** effective pull. Gates service factor 1.2 (servo, intermittent, light duty) + 0.3 (small sprocket ≤ 200 rpm) = 1.5. Tilt: 411 N·m peak × 1.5 / 0.300 m = 2,055 N; pan: 242 × 1.5 / 0.200 = 1,815 N. Both inside 2,540 N | `[datasheet: Gates GT2 manual p.15 service factors, p.46 30 mm table]` | 30 mm width confirmed. Note: Gates lists load reversal (our case) as an "unusual condition" for specialist review, so the omega drive tension is re-checked in P5 |
| S1 encoder inputs | Separate `load_encoder` and `commutation_encoder` are supported (dual-encoder gearbox configuration). Onboard MA702 for commutation; external load encoder over SPI (AMS protocol: **AS5047P, AS5048A**; CUI: AMT23x) or RS-485 (**AMT212B**, ODrive OA1). SPI and RS-485 cannot be used together on an S1 | `[docs: ODrive manual, Hardware Configuration → Encoders, Gearbox Configuration: Dual-Encoder; S1 datasheet notes]` | D-09 works as planned, but the MT6835 named in SA63 is **not** on the supported list (finding H-1) |

## 2. New findings

| ID | Finding | Proposed handling |
|---|---|---|
| H-1 | Supported output encoders are 14-bit (AS5047P/AS5048A, AMT212B). At the 9.72 m nose, 14 bits resolve 2π/16384 × 9.72 m ≈ 3.7 mm, against the ≥ 18-bit (0.12 mm) target in SA63 `[calculated]` | Discuss: 14-bit on the drive is enough for preset repeatability (≈ 4 mm at the nose, invisible in a wide shot), or read a higher-resolution encoder on the MCU and close the outer loop there |
| H-2 | Each S1 needs **its own brake resistor** (supplied: 2 Ω, 50 W) | Two resistors in the enclosure, with heat path and guard |
| H-3 | The S1 accepts an optional separate **12 V logic supply** (10–14 V hard limit), so the drives keep talking when the E-stop opens the 24 V motor bus | Adopt: logic stays alive, faults stay readable after an E-stop |
| H-4 | **Phase-short relays must never close while a drive is powering the motor** (that is a dead short on the drive outputs). They must close only after the bus contactor has opened and the drive is disabled | Interlock: one E-stop loop drives both; relays de-energise (close) after a short delay (≈ 50–100 ms `[assumed]`), and the drive enable is dropped first. Proven on the bench in Phase 8 |
| H-5 | The S1 shop page showed **"Sold out"** on 2026-12-22 | Availability risk: check lead time; the ODrive Pro or moteus-x1 is the fallback (re-check margins) |
| H-6 | DC input is not reverse-polarity tolerant; USB and DC input must not be connected together without a USB isolator | Keyed connectors, polarity check in the bring-up procedure; USB isolator for bench work |

## 3. Review agenda

To go through with the user, one topic at a time:

1. **Power**: mains PSU, battery, or mains plus battery buffer (O18); 24 V supply size; 12 V logic supply; fusing; RCD; the qualified electrician (O11).
2. **Drives and motors**: S1 + D6374 per axis; thermal; brake resistors; availability (H-5).
3. **Sensing**: output encoders (H-1), limit switches, end stops.
4. **Safety chain**: E-stop loop, bus contactor, phase-short relays (H-4), arm/disarm, watchdog, link loss.
5. **Control electronics**: MCU (D-10), host, CAN, handset, network.
6. **Mechanisms**: belt stages, pulleys, bearings, tilt sector, pan ring, tensioners and quick release, guards.
7. **Cabling and enclosure**: pan cable loop, strain relief, mounting.
8. **Cost roll-up** against US$1,500 (O16).

## 4. Topic 1: Power (decided 2026-12-22)

**User decision:** mains only (O18 closed). One enclosed, certified 24 V mains supply. The 12 V drive-logic supply (H-3) and the 5 V for the host and MCU are **DC-DC step-down converters tapped from the 24 V output before the E-stop contactor** (the user's proposal). The E-stop still removes motor power while the drives, MCU and host stay alive and keep reporting. A mains failure removes everything at once and behaves like an E-stop (phase-short braking, D-12).

```
mains --[RCD, fuse, qualified electrician (O11)]--> 24 V PSU (enclosed, certified)
                                                        |
                                    +-------------------+--------------------+
                                    | logic tap (before contactor)           | motor bus
                                    |                                         |
                        fuse -> buck 24->12 V -> S1 "12V in" x2       E-stop contactor (NO)
                        fuse -> buck 24->5 V  -> host, MCU, encoders          |
                                                              +---------------+---------------+
                                                         fuse -> S1 pan DC+          fuse -> S1 tilt DC+
                                                              (+ own brake resistor)  (+ own brake resistor)
```

Converter requirements: input rated ≥ 40 V (the bus can rise towards the 36 V over-voltage trip during braking); 12 V output regulated within the S1's **10–14 V hard limit, with inrush and over-voltage protection** `[datasheet: S1 notes]`; common DC− reference (the S1 12 V input is referenced to DC−).

**Load budget** `[calculated; motor data: ODrive motors page, D6374 R = 39 mΩ phase-neutral, Kt 0.055 N·m/A]`. Copper loss $P_{cu} = \tfrac{3}{2} I_q^2 R$:

| Case | Tilt motor | Pan motor | Bus power, both |
|---|---|---|---|
| Real peak (no margin), 2 s accel | 2.79 N·m → 51 A → 152 W copper + 49 W shaft ≈ 200 W | ≈ 150 W | ≈ 350 W (15 A) |
| Design peak (×1.4) | 3.91 N·m → 71 A → 295 W + 69 W ≈ 365 W | ≈ 280 W | ≈ 650 W (27 A) |
| Continuous (hold at the hand bound) | 1.26 N·m → 23 A → 31 W | < 5 W | ≈ 35 W |
| Logic (host ≤ 25 W `[docs: Raspberry Pi 5, verify]`, MCU, 2 × S1 logic, encoders) | | | ≈ 35 W `[assumed]` |

**Proposed:** a 24 V, ≈ 600 W enclosed supply `[assumed; model chosen in Phase 8]`, with the S1 bus-current limits (`I_bus_soft_max`, the "active power limit") set so the two drives together cannot exceed it. The design peak is a 2 s event.

New finding **H-7:** the tilt drive's continuous phase current (≈ 23 A) is above the S1's **20 A free-air** rating; the 40 A rating needs the **heat-spreader plate** `[datasheet: S1 operating motor current table]`. The S1 must be bolted to an aluminium plate.

New finding **H-8:** the D6374 has a built-in **NTC 10 k, B 3435** thermistor `[docs: ODrive motors page]`; wire it to the S1 THERMISTOR input for motor over-temperature limiting.

## 5. Topic 2: Drives and motors (decided 2026-12-22)

**User decisions:**
- Each S1 is mounted **on the back of its motor**, using its onboard MA702 absolute encoder for commutation (a diametric magnet on the motor shaft). Commutation is calibrated once on the bench and saved, so there is no calibration motion at power-up with the boom loaded. The output encoder is the S1's second (load) encoder. Each motor position gets a 24 V, 12 V, CAN and E-stop/relay cable; the **phase-short relays sit at the motor** (H-4). The S1 is bolted to an aluminium plate on the motor bracket (H-7).
- The D6374's **NTC thermistor is wired to the S1** THERMISTOR input (H-8).
- **A fallback drive is sized now** (H-5).

### Fallback drives

The D6374 itself is the peak limit for both fallbacks: 90 A for 3 s → 4.95 N·m `[docs: ODrive motors page]`. The tilt accel phase lasts ω/α ≈ 2 s, inside the 3 s rating.

| | ODrive S1 (chosen) | ODrive Pro (fallback 1) | moteus-x1 (fallback 2) |
|---|---|---|---|
| Bus voltage | 12–50.5 V | 15–58 V | 10–54 V (nominal 24 V) |
| Phase current | 20 A free air / 40 A heat spreader; peak 80 A to 36 V trip | 20 A free air / 80 A active cooling; 100 A peak 3 s | 120 A peak; power ≤ 1,000 W at ≤ 36 V |
| Tilt peak margin with D6374 (on top of the 40 % design margin) | +12 % (4.40 / 3.91 N·m) | **+27 %** (motor-limited, 4.95 / 3.91) | **+27 %** (motor-limited) |
| Continuous (tilt 23 A) | Needs heat spreader (H-7) | Needs a fan (above 20 A free air) | Within the power rating; thermal check in Phase 8 |
| Onboard rotor encoder | MA702, absolute | **None**: an external absolute motor encoder would be needed | AS5047P, absolute (on-axis) |
| Output encoder | SPI (AS5047P/AS5048A) or RS-485 (AMT212B), not both | SPI, RS-485, incremental, SSI/BiSS | SPI (AS5047), RS-485 AMT21x via the onboard RS-422 transceiver |
| Regen handling | Onboard brake chopper + its own 2 Ω 50 W resistor | **No brake chopper**: needs an external regen clamp (a mains PSU cannot absorb regen) | Power limit applies in regen too, but **no brake resistor**: needs an external regen clamp |
| STO | None | None in the datasheet text | None |
| Firmware and API | ODrive (CAN) | Same as the S1: no software change | mjbots moteus (CAN-FD): different Phase 8 software |
| Price | US$149 `[docs: shop, 2026-12-22]`; sold out | Not retrieved (shop rate-limited) `[verify]` | Not retrieved (shop rate-limited) `[verify]` |

Sources: `[datasheet: docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html]`, `[docs: github.com/mjbots/moteus docs/reference/hardware.md, encoders.md]`.

**Ranking:**
1. **moteus-x1** is the closer drop-in for the chosen layout: it has an absolute rotor encoder onboard, mounts on the motor and gives more peak. It needs an external regen clamp and different drive software.
2. **ODrive Pro** keeps the same software, but it needs an extra absolute encoder on each motor, a fan and a regen clamp.

Either way, the sizing still closes, and the mechanical layout (drive on the motor) is unchanged. Re-check prices and stock at CP2.

## 6. Topic 3: Sensing (decided 2026-12-22)

**User decisions:**
1. **Output encoders are 14-bit, read by the drive** (AS5048A over SPI or AMT212B over RS-485; H-1 closed). The output encoder gives absolute position at power-up and detects belt slip. Fine control uses the motor encoder through the 114–171:1 reduction.
2. **Pan absolute position:** an on-axis magnet and AS5048A at the pan-axis centre if it is reachable. Otherwise a coarse absolute sensor (a pot or coarse encoder geared from the ring, ±0.5° `[assumed]`) combined with the fine motor encoder. There is no homing move in either case. Decided in Phase 5; the operator photo list now asks for the tripod top.
3. **Hardware limits (approved):**
   - End-of-travel limit switches on both axes, beyond the soft limits, wired into the hardwired E-stop chain.
   - A buffered mechanical hard stop on pan at about ±180° to protect the cable loop.
   - The tilt output encoder rides on an idler of the omega belt. Because the belt is anchored to the sector, it cannot slip there.

**Tilt encoder idler** `[calculated]`: an 8M 40-tooth idler (pitch radius 50.9 mm) against the 300 mm sector gives 5.89:1. The envelope (47.4°) maps to 279° of idler rotation, under 360°, so the encoder stays absolute. Resolution at the nose is 2π/16384/5.89 × 9.72 m ≈ 0.63 mm.

New finding **H-9:** a limit switch that opens the E-stop loop also stops the boom from being driven back out. A **hold-to-run recovery mode** is needed: a key switch that allows slow motion away from the limit only, at a reduced current limit. This is specified in topic 4 and proven in Phase 8.

## 7. Topic 4: Safety chain (decided 2026-12-22)

**Finding H-10:** with the CP2 wording (E-stop opens the contactor at once, stop category 0), the boom only coasts against the phase-short damping $b_{out} \approx (K_t^2/R)N^2\eta$ `[calculated, ±50 %]`:

| Axis | $b_{out}$ (N·m·s/rad) | Time constant $J/b$ | Coast from 0.103 rad/s |
|---|---|---|---|
| Pan (N 114, J 3,300) | ≈ 870 | ≈ 3.8 s | ≈ 22°, **≈ 3.8 m at the nose** |
| Tilt (N 171, J 3,350) | ≈ 1,950 | ≈ 1.7 s | ≈ 10°, ≈ 1.7 m at the nose |

A controlled stop (category 1) at the pan design torque (339 N·m → α ≈ 0.10 rad/s²) stops pan in ≈ 1.0 s over ≈ 3° (≈ 0.5 m at the nose). The blueprint's original D-14 already intended a controlled stop for the E-stop; the wording applied with B-P3-12 lost it.

**User decisions:**
1. **E-stop is stop category 1.** The safety relay's instant output tells the MCU and drives to brake at the E-stop current limit. Its **delayed outputs (1 s `[assumed]`)** then drop the drive enables, open the 24 V motor-bus contactor and de-energise the phase-short relays (shorting the windings) whatever the firmware state. Phase 8 checks the delay against the measured stopping time: at the design torque, pan needs ≈ 1.0 s, so the delay may have to be 1.5 s.
2. **E-stop buttons:** on the handset, on the enclosure, and at the **jib base** (dolly or tripod), all in one loop.
3. **A monitored dual-channel safety relay** with manual reset and delayed outputs. Two contacts per button, cross-monitored, so a welded contact or a broken wire is detected.
4. **Key arming with hold-to-run recovery (H-9):**
   - A key switch on the enclosure: OFF / ARM / RECOVER.
   - In RECOVER, a held button allows slow, low-current motion **away from a tripped limit only**.

```
 E-stop handset --+
 E-stop enclosure-+-- dual-channel NC loop --+-- limit switches (pan +/-, tilt top/bottom; bypassed only in RECOVER, away-direction)
 E-stop jib base -+                          |
                                    MONITORED SAFETY RELAY (manual reset)
                          instant output |                         | delayed outputs (1 s, to verify in Phase 8)
                                         v                         v
                 MCU + drives: controlled stop at the     drive enables dropped -> bus contactor opens
                 E-stop current limit                     -> phase-short relays de-energise (windings shorted)
                                                             (relays close only after the contactor is open: H-4)
 Key switch OFF/ARM/RECOVER -> arm request to the MCU; RECOVER = hold-to-run, reduced current, away from the limit only
 Watchdogs (unchanged): host heartbeat 250 ms -> controlled stop; handset link loss -> controlled stop, then disarm
```

## 8. Blueprint diffs collected so far (applied at P3-6 close, with CP2)

| ID | Section | Change | Source |
|---|---|---|---|
| B-P3-17 | L3 D-14; §5.8; B-P3-12 wording | E-stop is **stop category 1**: monitored safety relay, controlled stop, then delayed (1 s, verify in Phase 8) drive-enable drop, bus contactor open and phase-short relays closed. Buttons on the handset, enclosure and jib base. Key OFF/ARM/RECOVER with hold-to-run recovery | Topic 4, H-9, H-10 |
| B-P3-18 | L4 O18; A-09; IF-14; SA64 | O18 closed: mains only. One 24 V ≈ 600 W enclosed PSU; 12 V and 5 V bucks tapped before the contactor; S1 bus-current limits share the PSU | Topic 1 |
| B-P3-19 | SA61, SA62, SA64; IF-09 | Each drive mounted on its motor (onboard absolute rotor encoder), on an aluminium heat-spreader plate; its own brake resistor; motor NTC wired to the drive; phase-short relays at each motor | Topic 2, H-2, H-7, H-8 |
| B-P3-20 | SA63; D-09 | Output encoders are 14-bit on the drive (AS5048A/AMT212B; the MT6835 is not supported). Tilt: 40T idler on the omega belt (5.89:1, absolute over the envelope). Pan: on-axis if reachable, else coarse + fine; no homing move | Topic 3, H-1 |
| B-P3-21 | §5.8; L5 | Limit switches on both axes in the E-stop chain; buffered pan hard stop at ≈ ±180° | Topic 3 |
| B-P3-22 | L5 | New risk: S1 availability (sold out 2026-12-22). Fallbacks sized: moteus-x1 (preferred), ODrive Pro | Topic 2, H-5 |
