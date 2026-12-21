"""Master layout (skeleton) of the camera jib, Phase 3 stage P3-1.

Every jib dimension is read from cad/params/dimensions.yaml; operating ranges come from
cad/params/operating.yaml. No jib dimension is typed in this file.

World frame W (BLUEPRINT section 3.2): Z up, X toward the camera at pan 0, origin on the floor under the pan axis.
Boom frame at tilt theta (nose-up positive): u = (cos theta, 0, sin theta) along the boom toward the nose,
n = (-sin theta, 0, cos theta) normal to the boom (up at theta = 0), y lateral.

Values used (yaml key, grade):
  skeleton.F_height            2029 mm  C   floor to F (tilt axis on the pan axis), local floor (CP1 decision)
  skeleton.L_f                 9720 mm  D   F to the head mounting axis (ray-angle gate failed, +-800)
  skeleton.L_r                 2335 mm  C   F to the upper counterweight bar centre (straight-line distance)
  skeleton.tilt_pan_offset       23 mm  D   miss distance of the tilt and pan axes; direction unknown, NOT modelled (axes intersect)
  skeleton.kingpost_foot_s      189 mm  C   kingpost foot forward of F
  skeleton.kingpost_height     1007 mm  C   kingpost head-block centre above the boom axis, along the kingpost (normal to boom)
  skeleton.spreader_from_F      225 mm  C   near-F spreader bar along the boom
  skeleton.spreader_half_span   680 mm  C   boom centreline to spreader end eye
  skeleton.tilt_range       32.5-35 deg C   parked attitude in all clips (used to convert the bar drop to the boom frame)
  skeleton.level_cable_offset  null         gap: levelling geometry not drawn
  sa4_counterweight.bar_positions  upper bar 1505 below F (vertical, at the parked attitude), upper to lower 293  D
  sa4_counterweight.bar_length  796 mm  D
  sa3_boom.box_h_at_F           152 mm  C   boom box height at F
  sa2_fulcrum.pan_rot_band_height 1779 mm D; pan_rot_band_dia 163 D; pan_base_dia 174 C
  sa1_tripod.crown_height      1701 mm  D;  sa1_tripod.foot_radius 505 C
  sa1_dolly.frame_top_height    362 mm  C;  frame_length 992 C; frame_width 944 C (stud spacing)
  operating.yaml: tilt -30..+45 deg, pan +-170 deg [assumed: operator account]

Derived (calculated, logged here):
  The upper bar is at distance L_r from F and drops 1505 mm vertically at the parked angle theta_p (mean of tilt_range).
  With the F->bar vector = -a u - h n:  L_r sin(theta_p + phi) = drop,  a = L_r cos phi,  h = L_r sin phi.
  The lower bar is placed 293 mm further along -n [assumed: the end plate is normal to the boom].

Run: ~/.venvs/cad/bin/python cad/params/skeleton.py   -> out/sizing/skeleton_sheet.png, out/sizing/skeleton.step
"""
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
MM = 1.0  # geometry in mm


def _load():
    dims = yaml.safe_load((ROOT / "cad/params/dimensions.yaml").read_text())
    ops = yaml.safe_load((ROOT / "cad/params/operating.yaml").read_text())
    return dims, ops


def v(dims, key):
    sec, k = key.split(".", 1)
    val = dims[sec][k]["value"]
    if val is None:
        raise ValueError(f"{key} is null in dimensions.yaml")
    return val


def boom_frame(theta_deg):
    t = np.radians(theta_deg)
    u = np.array([np.cos(t), 0.0, np.sin(t)])
    n = np.array([-np.sin(t), 0.0, np.cos(t)])
    return u, n


def build(theta_deg=None):
    """Return the layout as a dict of named points (mm, frame W) and scalars, at boom tilt theta_deg."""
    dims, ops = _load()
    tr = v(dims, "skeleton.tilt_range")
    theta_p = (tr["min"] + tr["max"]) / 2
    theta = theta_p if theta_deg is None else theta_deg
    u, n = boom_frame(theta)
    y = np.array([0.0, 1.0, 0.0])
    z = np.array([0.0, 0.0, 1.0])

    F = v(dims, "skeleton.F_height") * z
    L_f, L_r = v(dims, "skeleton.L_f"), v(dims, "skeleton.L_r")
    bp = v(dims, "sa4_counterweight.bar_positions")
    drop = bp["upper_bar_below_F"]
    phi = np.arcsin(drop / L_r) - np.radians(theta_p)
    a, h = L_r * np.cos(phi), L_r * np.sin(phi)

    s_k = v(dims, "skeleton.kingpost_foot_s")
    box_h = v(dims, "sa3_boom.box_h_at_F")
    K_foot = F + s_k * u + (box_h / 2) * n
    K_top = F + s_k * u + v(dims, "skeleton.kingpost_height") * n
    S_c = F + v(dims, "skeleton.spreader_from_F") * u + (box_h / 2) * n
    half = v(dims, "skeleton.spreader_half_span")
    bar_half = v(dims, "sa4_counterweight.bar_length") / 2
    CW_u = F - a * u - h * n
    CW_l = CW_u - bp["upper_to_lower_bar"] * n

    return {
        "theta_deg": theta, "theta_parked_deg": theta_p, "phi_deg": np.degrees(phi), "a_mm": a, "h_mm": h,
        "O": np.zeros(3), "F": F, "N": F + L_f * u, "B_rear": F - a * u,
        "K_foot": K_foot, "K_top": K_top,
        "S_c": S_c, "S_L": S_c + half * y, "S_R": S_c - half * y,
        "CW_upper": CW_u, "CW_lower": CW_l, "CW_upper_ends": (CW_u - bar_half * y, CW_u + bar_half * y),
        "CW_lower_ends": (CW_l - bar_half * y, CW_l + bar_half * y),
        "pan_band": v(dims, "sa2_fulcrum.pan_rot_band_height") * z,
        "pan_band_dia": v(dims, "sa2_fulcrum.pan_rot_band_dia"),
        "pan_base_dia": v(dims, "sa2_fulcrum.pan_base_dia"),
        "crown": v(dims, "sa1_tripod.crown_height") * z,
        "foot_radius": v(dims, "sa1_tripod.foot_radius"),
        "frame_top": v(dims, "sa1_dolly.frame_top_height"),
        "frame_L": v(dims, "sa1_dolly.frame_length"), "frame_W": v(dims, "sa1_dolly.frame_width"),
        "L_f": L_f, "L_r": L_r,
        "tilt_min": ops["tilt_min_deg"]["value"], "tilt_max": ops["tilt_max_deg"]["value"],
        "pan_half": ops["pan_half_range_deg"]["value"],
    }


# ---------------------------------------------------------------- outputs (drawing styling numbers below are not jib dimensions)

def sheet(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    G = build()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10), gridspec_kw={"width_ratios": [1.5, 1]})

    def seg(ax, p, q, c="k", lw=2, ls="-", plan=False):
        i, j = (0, 1) if plan else (0, 2)
        ax.plot([p[i], q[i]], [p[j], q[j]], color=c, lw=lw, ls=ls)

    # side view
    ax1.axhline(0, color="0.5", lw=1)
    for th, c, ls in ((G["tilt_min"], "tab:blue", "--"), (G["tilt_max"], "tab:red", "--"), (None, "k", "-")):
        g = build(th)
        seg(ax1, g["B_rear"], g["N"], c, 2.5 if th is None else 1.2, ls)
        seg(ax1, g["B_rear"], g["CW_lower"], c, 1.2, ls)
        seg(ax1, g["K_foot"], g["K_top"], c, 1.2, ls)
        seg(ax1, g["K_top"], g["N"], c, 0.6, ":")
        seg(ax1, g["K_top"], g["B_rear"], c, 0.6, ":")
        ax1.plot(*g["N"][[0, 2]], "o", color=c)
        ax1.annotate(f"nose θ={g['theta_deg']:.1f}°\nz={g['N'][2]:.0f}", g["N"][[0, 2]], color=c,
                     textcoords="offset points", xytext=(6, 4), fontsize=8)
    seg(ax1, G["CW_upper"], G["CW_lower"], "k", 1.2)
    ax1.plot(*G["CW_upper"][[0, 2]], "s", color="0.3", ms=9); ax1.plot(*G["CW_lower"][[0, 2]], "s", color="0.3", ms=9)
    seg(ax1, G["O"], G["F"], "0.4", 1, "-.")
    ax1.plot(*G["F"][[0, 2]], "ko"); ax1.annotate(f"F  skeleton.F_height={G['F'][2]:.0f}", G["F"][[0, 2]],
                                                   textcoords="offset points", xytext=(8, -14), fontsize=9)
    ax1.annotate(f"kingpost top: kingpost_height {np.linalg.norm(G['K_top']-G['F']-(G['K_top']-G['F'])@(G['N']-G['F'])/np.linalg.norm(G['N']-G['F'])**2*(G['N']-G['F'])):.0f}\nabove the boom axis, foot at kingpost_foot_s",
                 G["K_top"][[0, 2]], textcoords="offset points", xytext=(6, 6), fontsize=8)
    ax1.annotate(f"CW bars: L_r={G['L_r']:.0f}, drop 1505 at θp={G['theta_parked_deg']:.2f}°\n→ along -u {G['a_mm']:.0f}, below axis {G['h_mm']:.0f}",
                 G["CW_lower"][[0, 2]], textcoords="offset points", xytext=(-30, -38), fontsize=8)
    fw = G["frame_L"] / 2
    ax1.plot([-fw, fw], [G["frame_top"]] * 2, color="tab:brown", lw=4)
    for r in (G["foot_radius"], -G["foot_radius"]):
        ax1.plot([r, 0], [G["frame_top"], G["crown"][2]], color="0.3", lw=1.5)
    ax1.plot([-G["pan_band_dia"] / 2, G["pan_band_dia"] / 2], [G["pan_band"][2]] * 2, color="tab:green", lw=4)
    ax1.set_aspect("equal"); ax1.grid(alpha=0.3)
    ax1.set_title(f"SIDE (W x-z, pan 0). Black: parked θ={G['theta_deg']:.2f}° (tilt_range). "
                  f"Blue/red: operating limits {G['tilt_min']}°/{G['tilt_max']}° (operating.yaml)", fontsize=10)
    ax1.set_xlabel("x [mm]"); ax1.set_ylabel("z [mm]")

    # plan view, boom horizontal (theta = 0)
    g0 = build(0)
    for ang in (-G["pan_half"], G["pan_half"]):
        R = np.radians(ang)
        Rz = np.array([[np.cos(R), -np.sin(R), 0], [np.sin(R), np.cos(R), 0], [0, 0, 1]])
        seg(ax2, Rz @ g0["B_rear"], Rz @ g0["N"], "0.6", 0.8, "--", plan=True)
    th = np.radians(np.linspace(-G["pan_half"], G["pan_half"], 200))
    ax2.plot(G["L_f"] * np.cos(th), G["L_f"] * np.sin(th), color="tab:red", lw=0.8)
    seg(ax2, g0["B_rear"], g0["N"], "k", 2.5, plan=True)
    seg(ax2, g0["S_L"], g0["S_R"], "tab:purple", 2, plan=True)
    seg(ax2, g0["S_L"], g0["N"], "tab:purple", 0.6, ":", plan=True); seg(ax2, g0["S_R"], g0["N"], "tab:purple", 0.6, ":", plan=True)
    for e in (g0["CW_upper_ends"], g0["CW_lower_ends"]):
        seg(ax2, e[0], e[1], "0.3", 3, plan=True)
    fl, fw2 = G["frame_L"] / 2, G["frame_W"] / 2
    ax2.plot([-fl, fl, fl, -fl, -fl], [-fw2, -fw2, fw2, fw2, -fw2], color="tab:brown", lw=2)
    c = plt.Circle((0, 0), G["foot_radius"], fill=False, ls="--", color="0.3"); ax2.add_patch(c)
    ax2.annotate(f"spreader half span {G['S_L'][1]:.0f}", g0["S_L"][[0, 1]], textcoords="offset points", xytext=(4, 4), fontsize=8)
    ax2.annotate(f"pan ±{G['pan_half']}°, nose arc r=L_f={G['L_f']:.0f}", (0, -G["L_f"]), fontsize=8)
    ax2.set_aspect("equal"); ax2.grid(alpha=0.3)
    ax2.set_title("PLAN (W x-y, θ = 0). Dolly stud rectangle, tripod foot circle, spreader near F", fontsize=10)
    ax2.set_xlabel("x [mm]"); ax2.set_ylabel("y [mm]")

    fig.suptitle("JIB skeleton (P3-1) from cad/params/dimensions.yaml rev 3. Gaps: levelling offsets (null), "
                 "tilt/pan axis miss 23 mm (D) not modelled", fontsize=11)
    fig.tight_layout(); fig.savefig(path, dpi=110)


def step(path):
    """Reference layout as thin rods at theta = 0 (a sketch aid for SolidWorks, not a part)."""
    import cadquery as cq
    g = build(0)
    rod = v(yaml.safe_load((ROOT / "cad/params/dimensions.yaml").read_text()), "sa4_counterweight.bar_dia") / 2

    def cyl(p, q, r):
        p, q = np.asarray(p, float), np.asarray(q, float)
        d = q - p
        return cq.Solid.makeCylinder(r, float(np.linalg.norm(d)), cq.Vector(*p), cq.Vector(*d))

    parts = [cyl(g["O"], g["F"], rod), cyl(g["B_rear"], g["N"], rod), cyl(g["B_rear"], g["CW_lower"], rod), cyl(g["K_foot"], g["K_top"], rod),
             cyl(g["S_L"], g["S_R"], rod), cyl(*g["CW_upper_ends"], rod), cyl(*g["CW_lower_ends"], rod),
             ]
    comp = cq.Compound.makeCompound(parts)
    cq.exporters.export(cq.Workplane().add(comp), str(path), exportType="STEP")


if __name__ == "__main__":
    out = ROOT / "out/sizing"; out.mkdir(parents=True, exist_ok=True)
    G = build()
    for k in ("theta_deg", "phi_deg", "a_mm", "h_mm"):
        print(k, round(float(G[k]), 1))
    for k in ("F", "N", "K_foot", "K_top", "S_c", "CW_upper", "CW_lower"):
        print(k, np.round(G[k]).astype(int))
    for th in (G["tilt_min"], G["tilt_max"]):
        print(f"nose height at theta {th}: {build(th)['N'][2]:.0f} mm")
    sheet(out / "skeleton_sheet.png"); step(out / "skeleton.step")
    print("written", out / "skeleton_sheet.png", out / "skeleton.step")
