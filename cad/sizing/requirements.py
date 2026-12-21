"""P3-4 part 1: axis requirements (output side) for pan and tilt, from the P3-3 mass model.

tau_peak = J alpha + tau_f + |tau_g|max + tau_step     (tilt; pan has no gravity term)
tau_cont = |tau_g|max + tau_step + tau_f               (holding at the soft limit; pan: tau_f)
Design torque = tau_peak x (1 + margin), margin 40 % [assumed] (BLUEPRINT Phase 3 exit criteria).
Power = tau_peak x omega_max. Manual-override hand force = tau / r_handle (rear end, L_r).
Cases: base (mass model, balanced level) and upper band (L_f +800, head 15 kg, CW hang 460 mm).
"""
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad/sizing"))
sys.path.insert(0, str(ROOT / "cad/params"))
import mass_model as MM  # noqa: E402
import skeleton as S  # noqa: E402

OPS = yaml.safe_load((ROOT / "cad/params/operating.yaml").read_text())
A = yaml.safe_load((ROOT / "cad/params/mass_model.yaml").read_text())
TAU_F = 20.0        # N m per axis [assumed] blueprint 5.5 (bearing + cable drag); unmeasured
HAND_BOUND = 165.0  # N m, tilt gravity + plate step cap [assumed: user decision 2026-12-21, "hand-operable bound": <= ~70 N hold at the rear handle]; gate before Phase 10
MARGIN = 0.40       # [assumed] Phase 3 exit criterion
G = 9.81


def case(name, hand_bound=False, **kw):
    g = S.build(0)
    L_f = (kw.get("L_f") or g["L_f"]) / 1000
    w = OPS["tip_speed_m_s"]["value"] / L_f
    al = OPS["tip_accel_m_s2"]["value"] / L_f
    cw = MM.balance_cw(**kw)
    p = MM.props(cw, **kw)
    step = G * MM.val(A, "counterweight.plate_step_kg") * g["a_mm"] / 1000      # one plate step at the CW
    head_err = G * 0.5 * L_f                                                     # 0.5 kg head-side error (B-P2-13)
    t_imb = step + head_err
    tg = np.abs(p["tau"]).max()
    if hand_bound:
        tg, t_imb = HAND_BOUND - t_imb, t_imb   # cap gravity + step at the hand-operable bound
    pan_pk = p["J_psi"].max() * al + TAU_F
    tilt_pk = p["J_theta"] * al + TAU_F + tg + t_imb
    r_h = g["L_r"] / 1000
    return {"case": name, "omega": w, "alpha": al, "J_psi": float(p["J_psi"].max()), "J_theta": p["J_theta"],
            "tau_g_max": float(tg), "tau_imb_step": t_imb,
            "pan": {"peak": pan_pk, "cont": TAU_F, "design": pan_pk * (1 + MARGIN), "power_W": pan_pk * w,
                    "hand_N_peak": pan_pk / r_h},
            "tilt": {"peak": tilt_pk, "cont": tg + t_imb + TAU_F, "design": tilt_pk * (1 + MARGIN), "power_W": tilt_pk * w,
                     "hand_N_hold": (tg + t_imb) / r_h}}


def main():
    g = S.build(0)
    up = dict(L_f=g["L_f"] + 800, head_kg=15.0, h_scale=460 / g["h_mm"])
    rows = [case("base (model)"), case("upper band (model)", **up),
            case("SIZING: hand-bound, base J", hand_bound=True), case("SIZING: hand-bound, upper-band J", hand_bound=True, **up)]
    for r in rows:
        print(f"[{r['case']}] omega {r['omega']:.3f} rad/s ({r['omega']*60/2/np.pi:.2f} rpm), alpha {r['alpha']:.4f} rad/s2; "
              f"J_psi {r['J_psi']:.0f}, J_theta {r['J_theta']:.0f}; tau_g max {r['tau_g_max']:.0f}, step+head {r['tau_imb_step']:.0f}")
        for ax in ("pan", "tilt"):
            d = r[ax]
            extra = f"hand {d.get('hand_N_peak', d.get('hand_N_hold')):.0f} N"
            print(f"   {ax:4s}: peak {d['peak']:.0f} N m, continuous {d['cont']:.0f}, design (+40 %) {d['design']:.0f}, "
                  f"power {d['power_W']:.0f} W, {extra}")
    (ROOT / "out/sizing/P3_requirements.json").write_text(json.dumps(rows, indent=1, default=float))


if __name__ == "__main__":
    main()
