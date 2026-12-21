"""Print heights above the floor and pairwise distances (mm) of refined picks in the
IMG_4258 bridge model, using the floor plane and scale in work/measure/planes.json."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
pl = json.load(open(ROOT / "work/measure/planes.json"))["IMG_4258_bridge_m0"]
n, d, m = np.array(pl["n"]), pl["d"], pl["m_per_u"] * 1000
P = json.load(open(ROOT / "work/measure/picks/IMG_4258_bridge_m0_auto.json"))
names = sys.argv[1:] or list(P)
X = {k: np.array(P[k]["xyz"]) for k in names if k in P}
for k, x in X.items():
    print(f"{k:22s} h={((x @ n + d) * m):7.0f} mm  n={P[k]['n']:2d} res_mean={P[k]['res_mean']:.1f}px")
ks = list(X)
for i, a in enumerate(ks):
    for b in ks[i + 1:]:
        v = X[b] - X[a]; vh = v - (v @ n) * n
        print(f"  {a:>18s}-{b:<18s} {np.linalg.norm(v) * m:7.0f} mm  (horiz {np.linalg.norm(vh) * m:6.0f}, dz {(v @ n) * m:6.0f})")
