"""Phase 2 (P2-3): diameter and axis of a vertical cylinder (pan head / tripod crown) from
silhouette tangents in many registered views.

For each view the cylinder's left and right silhouette edges are found on the image row of a
chosen band height h (mm above the floor): starting from the projected axis guess, walk outward
until the pixels turn bright or saturated (background) for `run` px in a row. Each edge pixel
gives a vertical tangent plane through the camera centre; cut at height h, that is a tangent line
in the horizontal plane. A circle (centre, radius) is fitted to all tangent lines by robust
least squares. Overlays of every detection are written for visual checking.

Usage: ~/.venvs/photo/bin/python -I work/tools/silhouette_cyl.py <h_mm> <axis_pick> [--frames a,b,..]
  clip/model fixed to the IMG_4258 bridge model (floor + scale in work/measure/planes.json).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure as M  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CLIP, MODEL = "IMG_4258_bridge", 0


def basis(n):
    e1 = np.cross(n, [1.0, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
    return e1, e2


def edge_scan(img, x0, y, direction, dark_v=55, run=12, max_px=700, band=6):
    hsv = cv2.cvtColor(img[y - band:y + band + 1], cv2.COLOR_BGR2HSV)
    v = hsv[..., 2].mean(0); s = hsv[..., 1].mean(0)
    bright = (v > dark_v) | ((s > 110) & (v > 40))
    x = int(x0); cnt = 0
    for k in range(max_px):
        xx = x + direction * k
        if xx < 0 or xx >= img.shape[1]:
            return None
        cnt = cnt + 1 if bright[xx] else 0
        if cnt >= run:
            return xx - direction * (run - 1)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("h_mm", type=float)
    ap.add_argument("axis_pick")
    ap.add_argument("--frames", default="")
    ap.add_argument("--dark", type=int, default=55)
    ap.add_argument("--out", default=str(M.SCRATCH / "sil"))
    ap.add_argument("--sides", default="LR", help="edges to use, e.g. R when the left side meets dark clutter")
    ap.add_argument("--seed", help="json from an earlier run: start the scans at its fitted centre")
    ap.add_argument("--plane", default=None, help="planes.json key to use instead of <clip>_m<model>, e.g. IMG_4258_bridge_m0_local")
    a = ap.parse_args()
    rec = M.load_rec(CLIP, MODEL)
    pl = json.loads((ROOT / "work/measure/planes.json").read_text())[a.plane or f"{CLIP}_m{MODEL}"]
    n, d, mpu = np.array(pl["n"]), pl["d"], pl["m_per_u"]
    P = json.loads((ROOT / f"work/measure/picks/{CLIP}_m{MODEL}_auto.json").read_text())
    A = np.array(P[a.axis_pick]["xyz"]); A = A - ((A @ n + d) - a.h_mm / 1000 / mpu) * n   # guess at band height
    e1, e2 = basis(n)
    if a.seed:
        uv = json.loads(Path(a.seed).read_text())["centre_floor_uv"]
        A = A - (A @ e1) * e1 - (A @ e2) * e2 + uv[0] * e1 + uv[1] * e2
    names = sorted(i.name for i in rec.images.values())
    if a.frames:
        want = set(a.frames.split(",")); names = [x for x in names if x[10:15] in want]
    by = M._image_by_name(rec)
    lines, tiles = [], []
    for nm in names:
        im = by[nm]; T = im.cam_from_world().matrix(); cam = rec.cameras[im.camera_id]
        p = T[:, :3] @ A + T[:, 3]
        if p[2] <= 0:
            continue
        q = cam.img_from_cam(p)
        if not (50 < q[0] < 2110 and 50 < q[1] < 3790):
            continue
        img = cv2.imread(str(M.frame_path(CLIP, nm)))
        y = int(round(q[1]))
        C = im.projection_center()
        for side, dirn in (("L", -1), ("R", 1)):
            if side not in a.sides:
                continue
            x = edge_scan(img, q[0], y, dirn, a.dark)
            if x is None:
                continue
            _, v = M.ray(rec, nm, [x, y])
            vh = v - (v @ n) * n; vh /= np.linalg.norm(vh)
            Ch = C - (C @ n + d) * n                       # camera foot on the floor plane
            lines.append((nm, side, np.array([Ch @ e1, Ch @ e2]), np.array([vh @ e1, vh @ e2]), dirn))
            cv2.circle(img, (x, y), 14, (0, 0, 255) if side == "R" else (255, 0, 0), 4)
        cv2.drawMarker(img, (int(q[0]), y), (0, 255, 0), cv2.MARKER_CROSS, 40, 3)
        x0, y0 = int(q[0]) - 500, y - 300
        crop = img[max(y0, 0):y0 + 600, max(x0, 0):x0 + 1000]
        crop = cv2.copyMakeBorder(crop, 0, 600 - crop.shape[0], 0, 1000 - crop.shape[1], cv2.BORDER_CONSTANT)
        cv2.putText(crop, nm[10:15], (10, 40), 0, 1.3, (0, 255, 255), 3)
        tiles.append(cv2.resize(crop, (333, 200)))
    if tiles:
        rows = [np.hstack(tiles[i:i + 6] + [np.zeros_like(tiles[0])] * (6 - len(tiles[i:i + 6])))
                for i in range(0, len(tiles), 6)]
        cv2.imwrite(a.out + ".jpg", np.vstack(rows))

    # Fit: signed distance from centre c to each tangent line = r, side known.
    def resid(x):
        c, r = x[:2], x[2]; out = []
        for _, side, p0, u, dirn in lines:
            nrm = np.array([-u[1], u[0]])                  # left normal of the viewing direction
            s = (c - p0) @ nrm
            # right-hand edge: centre lies to the left of the line (s > 0) ... sign fixed per side
            out.append((s if side == "R" else -s) - r)
        return np.array(out)

    a0 = np.array([A @ e1, A @ e2, 0.2])
    sol = least_squares(resid, a0, loss="soft_l1", f_scale=0.02)
    res = resid(sol.x) * mpu * 1000
    keep = np.abs(res) < 3 * np.median(np.abs(res)) + 5
    sol2 = least_squares(lambda x: resid(x)[keep], sol.x)
    res2 = resid(sol2.x) * mpu * 1000
    J = sol2.jac; cov = np.linalg.pinv(J.T @ J) * (res2[keep] ** 2).mean() / (mpu * 1000) ** 2 * len(J) / max(len(J) - 3, 1)
    r_mm = sol2.x[2] * mpu * 1000; sr = np.sqrt(cov[2, 2]) * mpu * 1000
    cen = sol2.x[0] * e1 + sol2.x[1] * e2
    off = (cen - (A - (A @ n) * n)) @ np.array([e1, e2]).T * mpu * 1000
    print(f"tangent lines {len(lines)}, kept {keep.sum()}; diameter {2 * r_mm:.0f} +- {2 * sr:.0f} mm (fit)"
          f"; rms {np.sqrt((res2[keep] ** 2).mean()):.1f} mm; centre offset from axis guess {np.round(off)} mm")
    for (nm, side, *_), rr, k in zip(lines, res2, keep):
        if not k:
            print(f"  rejected {nm[10:15]} {side} ({rr:+.0f} mm)")
    json.dump({"h_mm": a.h_mm, "residuals": [[l[0][10:15], l[1], round(float(r), 1), bool(k)] for l, r, k in zip(lines, res2, keep)], "diameter_mm": 2 * r_mm, "sigma_mm": 2 * sr, "n_lines": int(keep.sum()),
               "centre_floor_uv": sol2.x[:2].tolist()}, open(a.out + ".json", "w"), indent=1)


if __name__ == "__main__":
    main()
