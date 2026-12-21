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
