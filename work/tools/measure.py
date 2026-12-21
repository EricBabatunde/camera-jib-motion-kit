"""Phase 2 measurement helpers (P2-3, P2-4): view frames with pixel grids, triangulate
picked keypoints with COLMAP poses, and measure distances in model units.

Picks live in work/measure/picks/<clip>_m<model>.json:
  {"point_name": {"<frame file name>": [x, y], ...}, ...}     (full-res pixels)

CLI:
  grid  <clip> <frame> [x0 y0 x1 y1] [--step N] [--out file]  render frame (or crop) with a labelled grid
  tri   <clip> <model>                                        triangulate all picks, print residuals
  proj  <clip> <model> <frame> [--out file]                   draw reprojected picks on a frame (check)
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import cv2
import numpy as np
import pycolmap

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(os.environ.get("MEASURE_SCRATCH", "/tmp/claude-1000/s/754203149986/scratchpad"))
SCRATCH.mkdir(parents=True, exist_ok=True)


def frame_path(clip: str, frame: str) -> Path:
    """clip may name a frame set, e.g. IMG_4258_bridge -> work/frames/IMG_4258/bridge/."""
    base, _, fset = clip.partition("_bridge")
    folder = "bridge" if _ else "sfm"
    name = frame if frame.endswith(".jpg") else f"{base}_f{int(frame):05d}.jpg"
    return ROOT / "work" / "frames" / base / folder / name


def load_rec(clip: str, model: int) -> pycolmap.Reconstruction:
    return pycolmap.Reconstruction(str(ROOT / "work" / "colmap" / clip / "sparse" / str(model)))


def picks_path(clip: str, model: int) -> Path:
    """PICKS_TAG=<name> gives each parallel worker its own picks file: <clip>_m<model>_<tag>.json."""
    tag = os.environ.get("PICKS_TAG")
    return ROOT / "work" / "measure" / "picks" / f"{clip}_m{model}{'_' + tag if tag else ''}.json"


def grid(clip, frame, box=None, step=None, out=None, max_w=1400):
    img = cv2.imread(str(frame_path(clip, frame)))
    x0, y0, x1, y1 = box if box else (0, 0, img.shape[1], img.shape[0])
    crop = img[y0:y1, x0:x1].copy()
    if step is None:
        step = max(10, int(round((x1 - x0) / 10 / 10)) * 10)
    s = min(1.0, max_w / crop.shape[1], max_w / crop.shape[0])
    view = cv2.resize(crop, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    if s < 1 and (x1 - x0) < 900:   # small crops: upscale for reading
        pass
    for gx in range((x0 // step + 1) * step, x1, step):
        X = int((gx - x0) * s)
        cv2.line(view, (X, 0), (X, view.shape[0]), (0, 255, 255), 1)
        cv2.putText(view, str(gx), (X + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
    for gy in range((y0 // step + 1) * step, y1, step):
        Y = int((gy - y0) * s)
        cv2.line(view, (0, Y), (view.shape[1], Y), (255, 255, 0), 1)
        cv2.putText(view, str(gy), (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 0), 1, cv2.LINE_AA)
    out = Path(out) if out else SCRATCH / f"grid_{clip}_{frame}.jpg"
    cv2.imwrite(str(out), view, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return out


def _image_by_name(rec):
    return {img.name: img for img in rec.images.values()}


def triangulate(rec, obs: dict[str, list[float]]):
    """Linear DLT then Gauss-Newton refinement. Returns xyz, per-view residuals (px)."""
    by = _image_by_name(rec)
    Ps, uv, cams, poses = [], [], [], []
    for name, (x, y) in obs.items():
        if name not in by:
            continue
        img = by[name]
        cam = rec.cameras[img.camera_id]
        T = img.cam_from_world().matrix()          # 3x4
        # undistort the pixel to normalised coords
        n = cam.cam_from_img(np.array([x, y], float))
        Ps.append(T)
        uv.append(n)
        cams.append(cam)
        poses.append((img, x, y))
    if len(Ps) < 2:
        return None, None
    A = []
    for T, (u, v) in zip(Ps, uv):
        A.append(u * T[2] - T[0])
        A.append(v * T[2] - T[1])
    _, _, Vt = np.linalg.svd(np.asarray(A))
    X = Vt[-1][:3] / Vt[-1][3]
    for _ in range(10):        # refine in normalised coords
        J, r = [], []
        for T, (u, v) in zip(Ps, uv):
            p = T[:, :3] @ X + T[:, 3]
            r += [p[0] / p[2] - u, p[1] / p[2] - v]
            J.append((T[0, :3] * p[2] - T[2, :3] * p[0]) / p[2] ** 2)
            J.append((T[1, :3] * p[2] - T[2, :3] * p[1]) / p[2] ** 2)
        J, r = np.asarray(J), np.asarray(r)
        X = X - np.linalg.lstsq(J, r, rcond=None)[0]
    res = []
    for (img, x, y), cam, T in zip(poses, cams, Ps):
        p = T[:, :3] @ X + T[:, 3]
        q = cam.img_from_cam(p) if p[2] > 0 else None
        # behind the camera or outside the distortion model: flag with a huge residual
        res.append(float(np.hypot(q[0] - x, q[1] - y)) if q is not None else 1e6)
    return X, res


def tri_all(clip, model):
    rec = load_rec(clip, model)
    picks = json.loads(picks_path(clip, model).read_text())
    out = {}
    for name, obs in picks.items():
        if name.startswith("_"):
            continue
        X, res = triangulate(rec, obs)
        if X is not None:
            out[name] = (X, res)
    return out


def proj(clip, model, frame, out=None):
    rec = load_rec(clip, model)
    by = _image_by_name(rec)
    fname = frame_path(clip, frame).name
    img_c = by[fname]
    cam = rec.cameras[img_c.camera_id]
    T = img_c.cam_from_world().matrix()
    view = cv2.imread(str(frame_path(clip, frame)))
    for name, (X, res) in tri_all(clip, model).items():
        p = T[:, :3] @ X + T[:, 3]
        if p[2] <= 0:
            continue
        q = cam.img_from_cam(p)
        cv2.drawMarker(view, (int(q[0]), int(q[1])), (0, 0, 255), cv2.MARKER_CROSS, 40, 3)
        cv2.putText(view, name, (int(q[0]) + 10, int(q[1]) - 10), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
    s = 1400 / max(view.shape[:2])
    view = cv2.resize(view, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    out = Path(out) if out else SCRATCH / f"proj_{clip}_{frame}.jpg"
    cv2.imwrite(str(out), view)
    return out


def _gray(clip, name, cache={}):
    key = (clip, name)
    if key not in cache:
        cache.clear()
        cache[key] = cv2.imread(str(frame_path(clip, name)), cv2.IMREAD_GRAYSCALE)
    return cache[key]


def seed_from_depth(rec, fname, xy, r=40):
    """3D point for a single pick: back-project at the median depth of SfM points seen near it."""
    img = _image_by_name(rec)[fname]; cam = rec.cameras[img.camera_id]; T = img.cam_from_world().matrix()
    ds = []
    for p2 in img.points2D:
        if p2.has_point3D() and np.hypot(*(np.asarray(p2.xy) - xy)) < r:
            Xw = rec.points3D[p2.point3D_id].xyz
            ds.append((T[:, :3] @ Xw + T[:, 3])[2])
    if len(ds) < 3:
        return None, len(ds)
    z = float(np.median(ds))
    n = cam.cam_from_img(np.asarray(xy, float))
    Xc = np.array([n[0] * z, n[1] * z, z])
    R, t = T[:, :3], T[:, 3]
    return R.T @ (Xc - t), len(ds)


def refine(clip, model, half=31, search=90, min_score=0.75, max_res=4.0):
    """Project each triangulated pick into every registered frame, template-match a patch
    from the closest manual view, re-triangulate with inliers. Writes <picks>_auto.json."""
    rec = load_rec(clip, model)
    by = _image_by_name(rec)
    picks = json.loads(picks_path(clip, model).read_text())
    # "_max_frame": ignore frames after this index (e.g. where SfM poses drift; see P2 report)
    maxf = picks.get("_max_frame")
    if maxf is not None:
        by = {k: v for k, v in by.items() if int(k.rsplit("_f", 1)[1][:5]) <= maxf}
    order = sorted(by)                       # frame names sort in time order
    auto = {}
    for name, obs in picks.items():
        if name.startswith("_") or not obs:
            continue
        if len(obs) == 1:
            (f1, xy1), = obs.items()
            X, nd = seed_from_depth(rec, f1, np.asarray(xy1, float))
            if X is None:
                print(f"{name}: no SfM points near the pick in {f1} ({nd}); add a second manual pick")
                continue
        else:
            X, res = triangulate(rec, obs)
        allobs = dict(obs)
        for fname in order:
            if fname in obs:
                continue
            img = by[fname]; cam = rec.cameras[img.camera_id]; T = img.cam_from_world().matrix()
            p = T[:, :3] @ X + T[:, 3]
            if p[2] <= 0:
                continue
            u, v = cam.img_from_cam(p)
            # reference = manual view nearest in time
            ref = min(obs, key=lambda r: abs(order.index(r) - order.index(fname)) if r in order else 1e9)
            rx, ry = map(int, obs[ref])
            G0 = _gray(clip, ref)
            if not (half <= rx < G0.shape[1] - half and half <= ry < G0.shape[0] - half):
                continue
            patch = G0[ry - half:ry + half + 1, rx - half:rx + half + 1].copy()
            G = _gray(clip, fname)
            x0, y0 = int(u) - search - half, int(v) - search - half
            x1, y1 = int(u) + search + half + 1, int(v) + search + half + 1
            if x0 < 0 or y0 < 0 or x1 > G.shape[1] or y1 > G.shape[0]:
                continue
            r = cv2.matchTemplate(G[y0:y1, x0:x1], patch, cv2.TM_CCOEFF_NORMED)
            _, sc, _, loc = cv2.minMaxLoc(r)
            if sc >= min_score:
                allobs[fname] = [x0 + loc[0] + half, y0 + loc[1] + half]
        # robust re-triangulation: drop worst until all residuals < max_res (manual picks kept)
        while True:
            X2, res2 = triangulate(rec, allobs)
            names = [n for n in allobs if n in by]
            worst = int(np.argmax(res2))
            if res2[worst] < max_res or len(allobs) <= 2:
                break
            if names[worst] in obs and all(res2[i] < max_res for i, n in enumerate(names) if n not in obs):
                break
            cand = [i for i, n in enumerate(names) if n not in obs]
            if not cand:
                break
            del allobs[names[max(cand, key=lambda i: res2[i])]]
        auto[name] = {"xyz": [float(c) for c in X2], "n": len(allobs), "n_manual": len(obs),
                      "res_max": float(max(res2)), "res_mean": float(np.mean(res2)), "obs": allobs}
    outp = picks_path(clip, model).with_name(picks_path(clip, model).stem + "_auto.json")
    outp.write_text(json.dumps(auto, indent=1))
    return auto


# ---------- single-view metrology on the floor plane (P2-5) ----------

def floor_plane(rec, thresh_frac=0.01, iters=3000, seed=0):
    """RANSAC floor plane (n, d) with n pointing toward the cameras; returns n, d, inlier count."""
    P = np.array([p.xyz for p in rec.points3D.values() if p.error < 2 and p.track.length() >= 3])
    cams = np.array([im.projection_center() for im in rec.images.values()])
    rng = np.random.default_rng(seed)
    scale = np.median(np.linalg.norm(P - np.median(P, 0), axis=1))
    best = (0, None, None)
    for _ in range(iters):
        s = P[rng.choice(len(P), 3, replace=False)]
        n = np.cross(s[1] - s[0], s[2] - s[0])
        if np.linalg.norm(n) < 1e-12:
            continue
        n /= np.linalg.norm(n); d = -n @ s[0]
        c = int((np.abs(P @ n + d) < thresh_frac * scale).sum())
        if c > best[0]:
            best = (c, n, d)
    c, n, d = best
    inl = np.abs(P @ n + d) < thresh_frac * scale           # least-squares polish
    Q = P[inl]; m = Q.mean(0); n = np.linalg.svd(Q - m, full_matrices=False)[2][-1]; d = -n @ m
    if np.median(cams @ n + d) < 0:
        n, d = -n, -d
    return n, d, int(inl.sum())


def ray(rec, fname, xy):
    img = _image_by_name(rec)[fname]; cam = rec.cameras[img.camera_id]
    T = img.cam_from_world().matrix(); R, t = T[:, :3], T[:, 3]
    q = cam.cam_from_img(np.asarray(xy, float))
    C = -R.T @ t; v = R.T @ np.array([q[0], q[1], 1.0])
    return C, v / np.linalg.norm(v)


def on_floor(rec, plane, fname, xy, h=0.0):
    """Intersect the pixel ray with the plane parallel to the floor at height h (model units)."""
    n, d = plane; C, v = ray(rec, fname, xy)
    lam = (h - (n @ C + d)) / (n @ v)
    return C + lam * v


def above(rec, plane, fname, base, xy):
    """Point on the vertical through floor point `base` closest to the pixel ray: returns (xyz, height)."""
    n, d = plane; C, v = ray(rec, fname, xy)
    # minimise |base + s n - (C + l v)|
    A = np.array([[n @ n, -(n @ v)], [n @ v, -(v @ v)]]); b = np.array([n @ (C - base), v @ (C - base)])
    s, l = np.linalg.solve(A, b)
    return base + s * n, s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("grid"); g.add_argument("clip"); g.add_argument("frame")
    g.add_argument("box", nargs="*", type=int); g.add_argument("--step", type=int); g.add_argument("--out")
    t = sub.add_parser("tri"); t.add_argument("clip"); t.add_argument("model", type=int)
    pr = sub.add_parser("proj"); pr.add_argument("clip"); pr.add_argument("model", type=int)
    pr.add_argument("frame"); pr.add_argument("--out")
    rf = sub.add_parser("refine"); rf.add_argument("clip"); rf.add_argument("model", type=int)
    a = ap.parse_args()
    if a.cmd == "grid":
        print(grid(a.clip, a.frame, a.box or None, a.step, a.out))
    elif a.cmd == "tri":
        for name, (X, res) in tri_all(a.clip, a.model).items():
            print(f"{name:24s} xyz={np.round(X, 4)}  n={len(res)}  res_px max={max(res):.1f} mean={np.mean(res):.1f}")
    elif a.cmd == "refine":
        for name, d in refine(a.clip, a.model).items():
            print(f"{name:24s} n={d['n']:2d} (manual {d['n_manual']})  res max={d['res_max']:.1f} mean={d['res_mean']:.1f}px  xyz={np.round(d['xyz'], 4)}")
    elif a.cmd == "proj":
        print(proj(a.clip, a.model, a.frame, a.out))
