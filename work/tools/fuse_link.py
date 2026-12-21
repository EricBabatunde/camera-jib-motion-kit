"""Phase 2 (P2-4): joint scale for IMG_4255 m0 and IMG_4258 m0 through a rigid shared object.

The dolly frame is rigid and seen in both clips. Its corner-stud spacing is measured in each
model by intersecting single-view rays with the plane of the stud tops (h = 0.42 m, which is
insensitive to +-0.02 m); triangulation was ill-conditioned (camera moved along the line of sight).
The link fixes the ratio of the two scales; the absolute scale then comes from a weighted
log-mean of the references of both clips, in 4255 units.

Chairs (4258) are excluded: the seating floor appears to be lower than the jib floor
(people in 4257 measured ~0.25 m short), which biases a single-view chair height by
H/(H+delta) ~ 0.87. They are reported as a check instead.

Usage: ~/.venvs/photo/bin/python -I work/tools/fuse_link.py [--write]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SC = ROOT / "work" / "measure" / "scales.json"

# Dolly stud spacing (mm at each model's rev-2 scale), plane method, h = 0.42 m.
D55 = {"short": 938, "long": 983, "frame": "IMG_4255_f00531", "angle_deg": 93.8}
D58 = {"short": (1027 + 1049) / 2, "long": (1102 + 1079) / 2, "frame": "IMG_4258_f00001"}
LINK_SIGMA = 0.02          # side-to-side and pick spread


def main(write: bool) -> None:
    S = json.loads(SC.read_text())
    if "links" in S:
        sys.exit("scales.json already carries the dolly link; restore the rev-1 scales before re-running")
    s55, s58 = S["scales"]["IMG_4255"]["m_per_u"], S["scales"]["IMG_4258"]["m_per_u"]
    # Same physical side in model units -> u55 per u58
    r_short = (D55["short"] / s55) / (D58["short"] / s58)
    r_long = (D55["long"] / s55) / (D58["long"] / s58)
    c = float(np.sqrt(r_short * r_long))
    refs = [  # (name, model units in u55, true metres, rel sigma)
        ("phone 4255", S["scales"]["IMG_4255"]["cam_h_u"], 1.52, 0.066),
        ("phone 4258", S["scales"]["IMG_4258"]["cam_h_u"] * c, 1.52, float(np.hypot(0.066, LINK_SIGMA))),
        ("woman 4255", 9.009, 1.62, 0.059),
    ]
    logs = np.array([np.log(m / u) for _, u, m, _ in refs]); w = np.array([1 / r[3] ** 2 for r in refs])
    new55 = float(np.exp((w * logs).sum() / w.sum())); sig = float(1 / np.sqrt(w.sum()))
    new58 = new55 * c
    print(f"link u55/u58: short {r_short:.4f}, long {r_long:.4f} -> c = {c:.4f}")
    for (n, u, m, rs), lg in zip(refs, logs):
        print(f"  {n:11s} {np.exp(lg):.5f} m/u55 (+-{rs:.1%})")
    print(f"IMG_4255: {s55:.5f} -> {new55:.5f} m/u (+-{sig:.1%})")
    print(f"IMG_4258: {s58:.5f} -> {new58:.5f} m/u (+-{np.hypot(sig, LINK_SIGMA):.1%}), factor {new58 / s58:.4f}")
    chair_u58 = (1.094 + 1.084) / 2
    print(f"check: 4258 chair cushion = {chair_u58 * new58:.3f} m (assumed 0.46 on the jib floor level)")
    print(f"check: dolly sides = {D58['short'] * new58 / s58:.0f} x {D58['long'] * new58 / s58:.0f} mm (4258), "
          f"{D55['short'] * new55 / s55:.0f} x {D55['long'] * new55 / s55:.0f} mm (4255)")
    if write:
        S["scales"]["IMG_4255"].update(m_per_u=round(new55, 5), rel_sigma=round(sig, 3),
                                       basis="phone 1.52+-0.10 m (4255 and 4258 via dolly link) + woman 1.62 m")
        S["scales"]["IMG_4258"].update(m_per_u=round(new58, 5), rel_sigma=round(float(np.hypot(sig, LINK_SIGMA)), 3),
                                       basis="IMG_4255 joint scale x dolly-stud link (c = %.4f u55/u58); chairs excluded (floor level)" % c)
        S["links"] = {"dolly_4255_4258": {"u55_per_u58": round(c, 4), "D55_mm_rev1": D55, "D58_mm_rev1": D58,
                                          "sigma": LINK_SIGMA, "method": "corner-stud tops, single-view ray to plane h=0.42 m"}}
        SC.write_text(json.dumps(S, indent=1))
        print("written", SC)


if __name__ == "__main__":
    main("--write" in sys.argv)
