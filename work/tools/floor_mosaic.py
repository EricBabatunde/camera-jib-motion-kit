"""Floor orthomosaic for a COLMAP model (Phase 2 floor-plane metrology).
Usage: python -I floor_mosaic.py <clip> <model> <centre_point_name|x,y,z> <half_extent_u> <px_per_u> <out.png>
Axes: e1 = projection of world X on the floor, e2 = n x e1; centre at the floor foot of the given point.
Writes <out.png> and <out>.json (origin, e1, e2, n, d, ppu, half) for converting mosaic px back to model units.
"""
import json, sys
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).parent))
import measure as M

clip, model, centre, half, ppu, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
rec = M.load_rec(clip, model)
n, d, _ = M.floor_plane(rec)
if "," in centre:
    C = np.array([float(v) for v in centre.split(",")])
else:
    C = np.array(json.loads(M.picks_path(clip, model).with_name(M.picks_path(clip, model).stem + "_auto.json").read_text())[centre]["xyz"])
O = C - (C @ n + d) * n
e1 = np.array([1.0, 0, 0]) - n[0] * n; e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
W = int(2 * half * ppu)
gx, gy = np.meshgrid(np.arange(W), np.arange(W))
X = O + (gx.ravel() / ppu - half)[:, None] * e1 + (gy.ravel() / ppu - half)[:, None] * e2
acc = np.zeros((W, W, 3)); cnt = np.zeros((W, W))
for img in rec.images.values():
    cam = rec.cameras[img.camera_id]; T = img.cam_from_world().matrix()
    Pc = X @ T[:, :3].T + T[:, 3]; ok = Pc[:, 2] > 1e-3
    f, cx, cy, k = cam.params; x = Pc[:, 0] / Pc[:, 2]; y = Pc[:, 1] / Pc[:, 2]; dd = 1 + k * (x * x + y * y)
    mx = (f * x * dd + cx).astype(np.float32).reshape(W, W); my = (f * y * dd + cy).astype(np.float32).reshape(W, W)
    mx[~ok.reshape(W, W)] = -1
    src = cv2.imread(str(M.frame_path(clip, img.name)))
    o = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    v = (mx >= 0) & (mx < src.shape[1]) & (my >= 0) & (my < src.shape[0])
    acc[v] += o[v]; cnt[v] += 1
cv2.imwrite(out, (acc / np.maximum(cnt, 1)[..., None]).astype(np.uint8))
Path(out).with_suffix(".json").write_text(json.dumps({"origin": O.tolist(), "e1": e1.tolist(), "e2": e2.tolist(),
    "n": n.tolist(), "d": float(d), "ppu": ppu, "half": half}))
print(out, W)
