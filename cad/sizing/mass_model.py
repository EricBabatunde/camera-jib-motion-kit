"""P3-3 mass model: masses, CoG, inertias about F and the gravity torque across tilt.

Geometry: cad/params/skeleton.py (dimensions.yaml). Assumptions: cad/params/mass_model.yaml (all tagged).
Operating range: cad/params/operating.yaml. No jib dimension typed here.

Boom frame: s along the boom from F (toward the nose positive), n normal to the boom (up at theta = 0), y lateral.
At tilt theta the horizontal arm of an element is x = s cos(theta) - n sin(theta), so the gravity torque about the
tilt axis is  tau(theta) = g [S1 cos(theta) - S2 sin(theta)],  S1 = sum m s,  S2 = sum m n  (positive = nose-down).
Pan inertia about the vertical through F: J_psi(theta) = sum m (x^2 + y^2).  Tilt inertia: J_theta = sum m (s^2 + n^2).
"""
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad/params"))
import skeleton as S  # noqa: E402

G_ACC = 9.81  # m/s^2
DIMS = yaml.safe_load((ROOT / "cad/params/dimensions.yaml").read_text())
A = yaml.safe_load((ROOT / "cad/params/mass_model.yaml").read_text())
OPS = yaml.safe_load((ROOT / "cad/params/operating.yaml").read_text())


def val(d, path):
    for p in path.split("."):
        d = d[p]
    return d["value"] if isinstance(d, dict) and "value" in d else d


def dv(key):
    return S.v(DIMS, key)


def line(p, q, mass, n_el=40):
    """Distribute mass uniformly along p->q (boom-frame mm). Returns (m, s, n, y) arrays."""
    t = (np.arange(n_el) + 0.5) / n_el
    P = np.outer(1 - t, p) + np.outer(t, q)
    return np.full(n_el, mass / n_el), P[:, 0], P[:, 1], P[:, 2]


def point(p, mass):
    return np.array([mass]), np.array([p[0]]), np.array([p[1]]), np.array([p[2]])


def bodies(L_f=None, head_kg=None, cw_kg=None, h_scale=1.0):
    """Mass elements by body. Lengths in mm, masses in kg. Overrides for sensitivity runs."""
    g = S.build(0.0)  # theta = 0: boom frame = world with s = x, n = z - F_height
    F = g["F"]

    def bf(P):  # world point at theta 0 -> boom frame (s, n, y)
        return np.array([P[0] - F[0], P[2] - F[2], P[1]])

    L_f0 = g["L_f"]
    L_f = L_f0 if L_f is None else L_f
    rho_al = val(A, "materials.rho_aluminium_kg_m3") * 1e-9   # kg/mm^3
    rho_st = val(A, "materials.rho_steel_kg_m3") * 1e-9
    a, h = g["a_mm"], g["h_mm"] * h_scale
    bw, bh = dv("sa3_boom.box_w_at_F"), dv("sa3_boom.box_h_at_F")
    fw = val(A, "boom.front_end_w_mm")
    tr, tf = val(A, "boom.wall_rear_mm"), val(A, "boom.wall_front_mm")
    out = {}

    # rear arm box: constant section, s = -a .. 0
    out["boom_rear"] = line([-a, 0, 0], [0, 0, 0], 2 * (bw + bh) * tr * rho_al * a)
    # front box: linear taper (bw,bh) -> (fw,fw), wall tf, s = 0 .. L_f
    n_el = 80
    t = (np.arange(n_el) + 0.5) / n_el
    per = 2 * ((bw + (fw - bw) * t) + (bh + (fw - bh) * t))
    m_el = per * tf * rho_al * (L_f / n_el)
    out["boom_front"] = (m_el, t * L_f, np.zeros(n_el), np.zeros(n_el))
    # kingpost: foot on the boom top to the head block, normal to the boom
    s_k = dv("skeleton.kingpost_foot_s")
    kh = dv("skeleton.kingpost_height")
    od, kw = dv("sa2_fulcrum.kingpost_od"), val(A, "kingpost.wall_mm")
    klen = kh - bh / 2
    out["kingpost"] = line([s_k, bh / 2, 0], [s_k, kh, 0], np.pi * (od - kw) * kw * rho_al * klen)
    # stays: kingpost top -> nose, kingpost top -> boom rear end (doubled ropes)
    rope = val(A, "stays.rope_kg_per_m") * val(A, "stays.n_ropes_each") / 1000
    Kt, N, R = np.array([s_k, kh, 0]), np.array([L_f, 0, 0]), np.array([-a, 0, 0])
    out["stay_front"] = line(Kt, N, rope * np.linalg.norm(N - Kt))
    out["stay_rear"] = line(Kt, R, rope * np.linalg.norm(R - Kt))
    # spreader near F, lateral; side stays to the nose
    ss, half = dv("skeleton.spreader_from_F"), dv("skeleton.spreader_half_span")
    sod, sw = dv("sa3_boom.spreader_od"), val(A, "spreader.wall_mm")
    out["spreader"] = line([ss, bh / 2, -half], [ss, bh / 2, half], np.pi * (sod - sw) * sw * rho_al * 2 * half)
    sk = val(A, "spreader.side_stay_kg_per_m") / 1000
    for side in (-1, 1):
        p = np.array([ss, bh / 2, side * half])
        out[f"spreader_stay_{side:+d}"] = line(p, N, sk * np.linalg.norm(N - p))
    # cables along the whole boom on its top face
    out["cables"] = line([-a, bh / 2, 0], [L_f, bh / 2, 0], val(A, "cables_kg_per_m") / 1000 * (a + L_f))
    # blue box, nose bracket, head
    out["blue_box"] = point([val(A, "blue_box.s_mm"), val(A, "blue_box.n_mm"), 0], val(A, "blue_box.mass_kg"))
    out["nose_bracket"] = point([L_f, 0, 0], val(A, "nose_bracket_kg"))
    hk = val(A, "head.mass_kg") if head_kg is None else head_kg
    out["head"] = point([L_f, -dv("sa5_head.head_envelope")["H"] * val(A, "head.cg_below_nose_frac_of_H"), 0], hk)
    # rear end plate and counterweight (bars + plates)
    bp = dv("sa4_counterweight.bar_positions")
    n_up = -h
    n_lo = n_up - bp["upper_to_lower_bar"]
    out["end_plate"] = point([-a, (0 + n_lo) / 2, 0], val(A, "end_plate_kg"))
    bl, bd = dv("sa4_counterweight.bar_length"), dv("sa4_counterweight.bar_dia")
    m_bar = np.pi / 4 * bd ** 2 * bl * rho_st
    out["cw_bar_upper"] = line([-a, n_up, -bl / 2], [-a, n_up, bl / 2], m_bar)
    out["cw_bar_lower"] = line([-a, n_lo, -bl / 2], [-a, n_lo, bl / 2], m_bar)
    if cw_kg is not None:
        share = val(A, "counterweight.upper_bar_share")
        out["cw_plates_upper"] = point([-a, n_up, 0], cw_kg * share)
        out["cw_plates_lower"] = point([-a, n_lo, 0], cw_kg * (1 - share))
    return out, {"a": a, "h": h, "n_up": n_up, "n_lo": n_lo}


def stack(bd):
    m = np.concatenate([b[0] for b in bd.values()])
    s, n, y = (np.concatenate([b[i] for b in bd.values()]) / 1000 for i in (1, 2, 3))  # -> m
    return m, s, n, y


def balance_cw(L_f=None, head_kg=None, h_scale=1.0, theta0=None):
    """Plate mass that makes tau(theta0) = 0."""
    th0 = np.radians(val(A, "balance.theta0_deg") if theta0 is None else theta0)
    bd, geo = bodies(L_f, head_kg, None, h_scale)
    m, s, n, y = stack(bd)
    S1, S2 = (m * s).sum(), (m * n).sum()
    share = val(A, "counterweight.upper_bar_share")
    sp = -geo["a"] / 1000
    np_ = (share * geo["n_up"] + (1 - share) * geo["n_lo"]) / 1000
    # tau ~ S1 cos - S2 sin ; plate unit mass contributes sp cos - np sin
    return -(S1 * np.cos(th0) - S2 * np.sin(th0)) / (sp * np.cos(th0) - np_ * np.sin(th0))


def props(cw_kg, L_f=None, head_kg=None, h_scale=1.0):
    bd, _ = bodies(L_f, head_kg, cw_kg, h_scale)
    m, s, n, y = stack(bd)
    S1, S2 = (m * s).sum(), (m * n).sum()
    th = np.radians(np.linspace(OPS["tilt_min_deg"]["value"], OPS["tilt_max_deg"]["value"], 77))
    tau = G_ACC * (S1 * np.cos(th) - S2 * np.sin(th))
    Jpsi = np.array([(m * ((s * np.cos(t) - n * np.sin(t)) ** 2 + y ** 2)).sum() for t in th])
    Jth = (m * (s ** 2 + n ** 2)).sum()
    per_body = {k: float(b[0].sum()) for k, b in bd.items()}
    return {"M": float(m.sum()), "S1": float(S1), "S2": float(S2), "cg_s": float(S1 / m.sum()), "cg_n": float(S2 / m.sum()),
            "theta_deg": np.degrees(th), "tau": tau, "J_psi": Jpsi, "J_theta": float(Jth), "bodies": per_body}


def main():
    cw_bal = balance_cw()
    lo, hi = val(A, "counterweight.plates_kg_range")
    P = props(cw_bal)
    print(f"plates for level balance: {cw_bal:.1f} kg  (measured range {lo}-{hi} kg, grade D)")
    print("body masses [kg]:", {k: round(v, 2) for k, v in P['bodies'].items()})
    print(f"total moving mass {P['M']:.1f} kg; CoG s={P['cg_s']*1000:.0f} mm, n={P['cg_n']*1000:.0f} mm (below the boom axis if negative)")
    print(f"J_theta = {P['J_theta']:.0f} kg m2; J_psi theta=0 {P['J_psi'][np.argmin(abs(P['theta_deg']))]:.0f}, max {P['J_psi'].max():.0f}, min {P['J_psi'].min():.0f}")
    print(f"gravity torque over soft range (balanced level): min {P['tau'].min():.0f} max {P['tau'].max():.0f} N m")
    step = val(A, "counterweight.plate_step_kg")
    print(f"one plate step adds {G_ACC*step*S.build(0)['a_mm']/1000:.0f} N m at theta 0")

    # sensitivity
    g = S.build(0)
    rows = []
    for name, kw in [("base", {}), ("L_f -800", {"L_f": g["L_f"] - 800}), ("L_f +800", {"L_f": g["L_f"] + 800}),
                     ("head 6 kg", {"head_kg": 6.0}), ("head 15 kg", {"head_kg": 15.0}),
                     ("CW hang x0.27 (h 70)", {"h_scale": 70 / g["h_mm"]}), ("CW hang x1.77 (h 460)", {"h_scale": 460 / g["h_mm"]})]:
        cw = balance_cw(**kw)
        p = props(cw, **kw)
        rows.append({"case": name, "cw_kg": cw, "M": p["M"], "J_psi_max": float(p["J_psi"].max()), "J_theta": p["J_theta"],
                     "tau_min": float(p["tau"].min()), "tau_max": float(p["tau"].max()), "S2": p["S2"]})
    # best balance angle (minimises the peak torque over the soft range) for the base case
    best = None
    for th0 in np.linspace(-5, 33, 77):
        cw = balance_cw(theta0=th0); p = props(cw)
        pk = max(abs(p["tau"].min()), abs(p["tau"].max()))
        if best is None or pk < best[0]:
            best = (pk, th0, cw)
    print("case | CW for level balance kg | M kg | J_psi max | J_theta | tau min..max N m | S2 kg m")
    for r in rows:
        print(f"{r['case']:22s} | {r['cw_kg']:6.1f} | {r['M']:6.1f} | {r['J_psi_max']:6.0f} | {r['J_theta']:6.0f} | "
              f"{r['tau_min']:6.0f} .. {r['tau_max']:5.0f} | {r['S2']:6.1f}")
    print(f"best balance angle {best[1]:.1f} deg (CW {best[2]:.1f} kg) gives peak |tau| {best[0]:.0f} N m over the soft range")
    res = {"cw_balance_level_kg": cw_bal, "measured_cw_range_kg": [lo, hi], "base": {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in P.items()},
           "sensitivity": rows, "best_balance": {"theta0_deg": best[1], "cw_kg": best[2], "peak_tau": best[0]}}
    (ROOT / "out/sizing/P3_mass_model.json").write_text(json.dumps(res, indent=1, default=float))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5))
    for name, kw in [("base", {}), ("L_f ±800", {"L_f": g["L_f"] + 800}), ("head 15 kg", {"head_kg": 15.0}),
                     ("CW hang h 460", {"h_scale": 460 / g["h_mm"]}), ("CW hang h 70", {"h_scale": 70 / g["h_mm"]})]:
        p = props(balance_cw(**kw), **kw)
        a1.plot(p["theta_deg"], p["tau"], label=name); a2.plot(p["theta_deg"], p["J_psi"], label=name)
    p = props(best[2]); a1.plot(p["theta_deg"], p["tau"], "k--", label=f"base, balanced at {best[1]:.0f}°")
    for v in (80, -80):
        a1.axhline(v, color="r", lw=0.8, ls=":")
    a1.set_title("Gravity torque at F (balanced level unless noted); ±80 N·m = B-P2-13"); a1.set_xlabel("θ [deg]"); a1.set_ylabel("τ [N·m] (+ nose-down)")
    a2.set_title("Pan inertia J_ψ about the pan axis"); a2.set_xlabel("θ [deg]"); a2.set_ylabel("kg·m²")
    for a in (a1, a2):
        a.grid(alpha=0.3); a.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(ROOT / "out/sizing/P3_mass_model.png", dpi=110)


if __name__ == "__main__":
    main()
