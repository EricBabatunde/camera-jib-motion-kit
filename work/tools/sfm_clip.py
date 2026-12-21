"""Phase 2, stage P2-2: COLMAP sparse reconstruction of one clip's SfM frame set.

One SIMPLE_RADIAL camera per clip (A-01), SIFT on images downscaled to
MAX_SIZE px (RAM limit, R12), sequential matching (video order), incremental
mapping. Writes work/colmap/<clip>/{database.db, sparse/<k>/, summary.json}.

Usage: ~/.venvs/photo/bin/python -I work/tools/sfm_clip.py IMG_4258 [--max-size 2000] [--set bridge]
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
import pycolmap

ROOT = Path(__file__).resolve().parents[2]


def run(clip: str, max_size: int, overlap: int, threads: int = 6, frame_set: str = "sfm") -> dict:
    """frame_set: sub-folder of work/frames/<clip>/; a set other than "sfm" writes to
    work/colmap/<clip>_<set>/ (e.g. "bridge": extra frames that join two models)."""
    images = ROOT / "work" / "frames" / clip / frame_set
    out = ROOT / "work" / "colmap" / (clip if frame_set == "sfm" else f"{clip}_{frame_set}")
    if out.exists():
        shutil.rmtree(out)
    (out / "sparse").mkdir(parents=True)
    db = out / "database.db"

    reader = pycolmap.ImageReaderOptions()
    reader.camera_model = "SIMPLE_RADIAL"
    ext = pycolmap.FeatureExtractionOptions()
    ext.max_image_size = max_size
    ext.sift.max_num_features = 8192
    ext.num_threads = threads   # caps peak RAM (R12): 12 threads peaked at 7.25 GB
    pycolmap.extract_features(db, images, camera_mode=pycolmap.CameraMode.SINGLE,
                              reader_options=reader, extraction_options=ext,
                              device=pycolmap.Device.cpu)

    pair = pycolmap.SequentialPairingOptions()
    pair.overlap = overlap
    pair.quadratic_overlap = True
    pycolmap.match_sequential(db, pairing_options=pair, device=pycolmap.Device.cpu)

    opts = pycolmap.IncrementalPipelineOptions()
    opts.random_seed = 1
    recs = pycolmap.incremental_mapping(db, images, out / "sparse", options=opts)

    n_images = len(list(images.glob("*.jpg")))
    models = []
    for k, rec in sorted(recs.items(), key=lambda kv: -kv[1].num_reg_images()):
        cam = next(iter(rec.cameras.values()))
        models.append({
            "model": k,
            "registered": rec.num_reg_images(),
            "points3D": rec.num_points3D(),
            "mean_reproj_px": round(rec.compute_mean_reprojection_error(), 3),
            "mean_track_len": round(rec.compute_mean_track_length(), 2),
            "camera": {"model": cam.model.name, "width": cam.width, "height": cam.height,
                       "params": [round(float(x), 5) for x in cam.params]},
            "images": sorted(img.name for img in rec.images.values()),
        })
    summary = {"clip": clip, "frame_set": frame_set, "frames": n_images, "max_image_size": max_size,
               "overlap": overlap, "models": models}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--max-size", type=int, default=2000)
    ap.add_argument("--overlap", type=int, default=15)
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--set", default="sfm", help="frame sub-folder (default sfm)")
    a = ap.parse_args()
    s = run(a.clip, a.max_size, a.overlap, a.threads, a.set)
    print(f"{s['clip']}: {s['frames']} frames, {len(s['models'])} model(s)")
    for m in s["models"]:
        print(f"  model {m['model']}: {m['registered']} registered, {m['points3D']} pts, "
              f"reproj {m['mean_reproj_px']} px, track {m['mean_track_len']}, cam {m['camera']['params']}")
