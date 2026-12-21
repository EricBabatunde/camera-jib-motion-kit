"""P3-2 kinematics: ranges, heights, clearances, speeds and a levelling sensitivity, from skeleton.py.

Inputs: cad/params/dimensions.yaml (via skeleton.build) and cad/params/operating.yaml. No jib dimension typed here.
Outputs: out/sizing/P3_kinematics.json, out/sizing/levelling_sensitivity.png (printed table for P3_sizing.md).

Levelling: the levelling pulley/link size is unmeasured (C2: the 150 mm disc is the tilt lock). For a cable
levelling with effective radii r_F (fulcrum) and r_N (nose), the head pitch error relative to the levelled
reference theta_0 is  e(theta) = (theta - theta_0) (1 - r_F / r_N).  A parallelogram with equal links gives e = 0.
The plot shows the tolerance on r_F/r_N that keeps |e| <= 0.5 deg [assumed] over the soft range.
"""
import json
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad/params"))
import skeleton as S  # noqa: E402

D = yaml.safe_load((ROOT / "cad/params/dimensions.yaml").read_text())
O = yaml.safe_load((ROOT / "cad/params/operating.yaml").read_text())
HEAD_H = D["sa5_head"]["head_envelope"]["value"]["H"]
PLATE_R = D["sa4_counterweight"]["plate_od"]["value"]["large"] / 2
TMIN, TMAX = O["tilt_min_deg"]["value"], O["tilt_max_deg"]["value"]
PAN = O["pan_half_range_deg"]["value"]
V_TIP, A_TIP = O["tip_speed_m_s"]["value"], O["tip_accel_m_s2"]["value"]
LEVEL_TOL_DEG = 0.5  # [assumed] blueprint P3-2 acceptance (head level within 0.5 deg)


def heights(th):
    g = S.build(th)
    return {"theta": th, "nose_z": g["N"][2], "head_bottom_z": g["N"][2] - HEAD_H,
            "cw_lower_plate_bottom_z": g["CW_lower"][2] - PLATE_R, "cw_upper_plate_bottom_z": g["CW_upper"][2] - PLATE_R,
            "kingpost_top_z": g["K_top"][2], "rear_end_z": g["B_rear"][2]}


def main():
    g = S.build()
    geo_min = brentq(lambda t: heights(t)["head_bottom_z"], -60, 0)
    geo_max = brentq(lambda t: heights(t)["cw_lower_plate_bottom_z"], 0, 80)
    L_f, L_r = g["L_f"] / 1000, g["L_r"] / 1000
    w = V_TIP / L_f
    rows = [heights(t) for t in (geo_min, TMIN, 0.0, g["theta_parked_deg"], TMAX, geo_max)]
    res = {
        "geometric_tilt_min_deg": geo_min, "geometric_tilt_max_deg": geo_max, "soft_tilt": [TMIN, TMAX],
        "margin_to_geometric_deg": [TMIN - geo_min, geo_max - TMAX], "pan_half_range_deg": PAN,
        "omega_max_rad_s": w, "omega_max_deg_s": np.degrees(w), "alpha_rad_s2": A_TIP / L_f,
        "hand_speed_at_rear_m_s": w * L_r, "tilt_sweep_time_s": (TMAX - TMIN) / np.degrees(w),
        "pan_sweep_time_s": 2 * PAN / np.degrees(w), "rows": rows,
        "level_ratio_tol_pct": 100 * LEVEL_TOL_DEG / max(abs(TMIN), abs(TMAX)),
    }
    (ROOT / "out/sizing").mkdir(parents=True, exist_ok=True)
    (ROOT / "out/sizing/P3_kinematics.json").write_text(json.dumps(res, indent=1, default=float))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    th = np.linspace(TMIN, TMAX, 200)
    fig, ax = plt.subplots(figsize=(9, 5))
    for k in (0.005, 0.01, 0.015, 0.02, 0.03):
        ax.plot(th, th * k, label=f"r_F/r_N mismatch {k*100:.1f} %")
    ax.axhspan(-LEVEL_TOL_DEG, LEVEL_TOL_DEG, color="g", alpha=0.15, label="±0.5° target [assumed]")
    ax.axhline(0, color="k", lw=0.8, label="parallelogram / equal pulleys: 0")
    ax.set_xlabel("boom tilt θ [deg] (soft range, levelled at θ0 = 0)"); ax.set_ylabel("head pitch error [deg]")
    ax.set_title("Levelling sensitivity (levelling geometry unmeasured)"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(ROOT / "out/sizing/levelling_sensitivity.png", dpi=110)

    print(f"geometric envelope {geo_min:.1f} .. {geo_max:.1f} deg; soft {TMIN} .. {TMAX}; margins {TMIN-geo_min:.1f} / {geo_max-TMAX:.1f} deg")
    print(f"omega max {w:.3f} rad/s = {np.degrees(w):.2f} deg/s; alpha {A_TIP/L_f:.4f} rad/s2; hand speed at rear {w*L_r:.2f} m/s")
    print(f"full tilt sweep {res['tilt_sweep_time_s']:.1f} s; full pan sweep {res['pan_sweep_time_s']:.0f} s; level ratio tol {res['level_ratio_tol_pct']:.2f} %")
    print("theta | nose z | head bottom | CW lower plate bottom | CW upper plate bottom | kingpost top | rear end")
    for r in rows:
        print(f"{r['theta']:6.2f} | {r['nose_z']:6.0f} | {r['head_bottom_z']:6.0f} | {r['cw_lower_plate_bottom_z']:6.0f} | "
              f"{r['cw_upper_plate_bottom_z']:6.0f} | {r['kingpost_top_z']:6.0f} | {r['rear_end_z']:6.0f}")


if __name__ == "__main__":
    main()
