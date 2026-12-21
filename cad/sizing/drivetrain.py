"""P3-4 part 2: candidate drive trains checked against the axis requirements (P3_requirements.json).

Sources (tag each figure):
  ODrive S1: 12-50.5 V, 40 A continuous with heat spreader, peak 40-80 A depending on bus voltage, no STO input,
      $149  [docs: docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html; shop page]
  D6374 150KV: Kt 0.055 Nm/A, 39 mOhm, 50 A cont free air, 90 A peak 3 s, ~2.756 Nm continuous, ~4.96 Nm peak (model),
      $119  [docs: odrive-motors.html; shop]
  ODrive NEMA 34 servo N3401-AMT21: KV 87, rated 2.0 Nm / 20 A, 14 mm shaft, 4 kg, $249  [shop page]; Kt 0.095, 40 A peak 3 s [docs]
  StepperOnline EG34-G10-D13: 10:1, max permissible 39 Nm, backlash 15 arcmin, efficiency 96 % (vendor), $94.79  [vendor page]
  CubeMars AK80-64: 48 Nm rated, 120 Nm peak, ~$890-1,240  [retailer listings; verify against datasheet]
  Belt working tension per 25.4 mm width: 5M GT2 712 N, 8M GT2 1690 N, 8M HTD 792 N  [SDP/SI Synchronous Belt Data Summary
      17611-T 3/07 p.1; basis: near-minimum pulleys, < 300 rpm; proportion directly with width]
Verified (P3-6, 2026-12-22): 8MGT minimum 22 grooves at 20/30 mm width (28 at 50 mm)  [Gates PowerGrip GT2
      Belt Drive Design Manual, 8M power rating tables p.46-47]; S1 peak 80 A flat up to a
      dc_bus_overvoltage_trip_level of 36 V, falling to 40 A at 51 V  [ODrive S1 datasheet, current-vs-voltage chart].
Assumed: belt stage efficiency 0.95.
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
REQ = json.loads((ROOT / "out/sizing/P3_requirements.json").read_text())
design = {r["case"]: r for r in REQ}
R = design["SIZING: hand-bound, upper-band J"]
TARGET = {"pan": {"peak": R["pan"]["design"], "cont": R["pan"]["cont"]},
          "tilt": {"peak": R["tilt"]["design"], "cont": R["tilt"]["cont"]}}
OMEGA = max(r["omega"] for r in REQ)             # rad/s at the output
ETA_BELT = 0.95                                   # [assumed]
GT8_N_PER_MM = 1690 / 25.4                        # [SDP/SI p.1]
P8 = 8.0                                          # mm pitch
Z_MIN_8M = 22                                     # [datasheet: Gates GT2 manual p.46, 8MGT 30 mm min 22 grooves]
r_p8 = Z_MIN_8M * P8 / (2 * np.pi)                # pitch radius of the 22T 8M pulley, mm

MOTORS = {  # Kt [Nm/A], continuous torque [Nm], peak torque [Nm] usable on an S1 at a 24 V bus (80 A cap)
    "D6374 150KV": {"Kt": 0.055, "cont": 2.756, "peak": min(4.96, 0.055 * 80), "price": 119, "drag_Nm": 0.05},
    "NEMA34 servo": {"Kt": 0.095, "cont": 2.0, "peak": 0.095 * 40, "price": 249, "drag_Nm": 0.08},
}
AXES = {"tilt": {"r_out_mm": 300.0}, "pan": {"r_out_mm": 200.0}}   # sector radius / pan ring radius [assumed, P5 to confirm]


def chain(axis, motor, pre):
    """pre: list of (ratio, efficiency) stages before the final 8M GT2 stage."""
    r_out = AXES[axis]["r_out_mm"]
    i_final = r_out / r_p8
    N = i_final * np.prod([p[0] for p in pre])
    eta = ETA_BELT * np.prod([p[1] for p in pre])
    m = MOTORS[motor]
    T = TARGET[axis]
    t_peak_m = T["peak"] / (N * eta)
    t_cont_m = T["cont"] / (N * eta)
    tension = T["peak"] / (r_out / 1000)
    width = tension / GT8_N_PER_MM
    back = m["drag_Nm"] * N / eta            # rough backdrive torque at the output [assumed drag]
    gb_out = None
    if pre and pre[0][0] == 10:                                   # gearbox is the first stage: torque at its output
        after = pre[1:]
        gb_out = T["peak"] / (i_final * ETA_BELT * np.prod([p[0] * p[1] for p in after]))
    return {"axis": axis, "motor": motor, "stages": pre, "i_final": i_final, "N": N, "eta": eta,
            "motor_peak_req": t_peak_m, "motor_peak_avail": m["peak"], "peak_margin": m["peak"] / t_peak_m - 1,
            "motor_cont_req": t_cont_m, "motor_cont_avail": m["cont"], "cont_margin": m["cont"] / t_cont_m - 1,
            "motor_rpm": OMEGA * N * 60 / (2 * np.pi), "belt_tension_N": tension, "belt_width_mm": width,
            "backdrive_out_Nm": back, "gearbox_out_peak_Nm": gb_out}


def main():
    cands = [
        ("A all-belt", "D6374 150KV", [(4, ETA_BELT), (4, ETA_BELT)]),
        ("B NEMA34 + EG34 10:1 + belt", "NEMA34 servo", [(10, 0.96)]),
        ("B' NEMA34 + EG34 10:1 + 3:1 belt", "NEMA34 servo", [(10, 0.96), (3, ETA_BELT)]),
    ]
    out = []
    print(f"targets (design, +40 %): pan {TARGET['pan']['peak']:.0f} peak, tilt {TARGET['tilt']['peak']:.0f} peak / "
          f"{TARGET['tilt']['cont']:.0f} cont N m; omega {OMEGA:.3f} rad/s; 8M 22T pitch radius {r_p8:.1f} mm")
    for name, motor, pre in cands:
        for ax in ("tilt", "pan"):
            c = chain(ax, motor, pre); c["name"] = name; out.append(c)
            gb = f", gearbox out {c['gearbox_out_peak_Nm']:.0f} Nm (max 39)" if c["gearbox_out_peak_Nm"] else ""
            print(f"{name:34s} {ax:4s}: N {c['N']:6.1f}; motor peak {c['motor_peak_req']:.2f}/{c['motor_peak_avail']:.2f} "
                  f"({c['peak_margin']*100:+.0f} %), cont {c['motor_cont_req']:.2f}/{c['motor_cont_avail']:.2f} "
                  f"({c['cont_margin']*100:+.0f} %); {c['motor_rpm']:.0f} rpm; belt {c['belt_tension_N']:.0f} N -> "
                  f"{c['belt_width_mm']:.0f} mm 8MGT; backdrive ~{c['backdrive_out_Nm']:.0f} Nm{gb}")
    (ROOT / "out/sizing/P3_drivetrain.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
