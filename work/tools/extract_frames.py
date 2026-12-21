"""Phase 1 frame extraction (BLUEPRINT.md Phase 1, stages P1-1 and P1-2; interface IF-01).

For each source clip:
  1. Score every frame for sharpness (variance of the Laplacian on a 540x960
     greyscale decode, upright after the rotation metadata is applied).
  2. Split the clip into windows of WINDOW frames (12 frames = 0.2 s at 60 fps)
     and keep the sharpest frame in each window (the SfM set).
  3. Extract the kept frames at full resolution straight from the .mov
     (no transcode; decision D-05) as high-quality JPEG.
  4. Write a 1080p H.264 proxy for scrubbing only (never measure on proxies).
  5. Write a contact sheet of the kept frames.
Appends rows to work/frames/index.csv: clip, frame, t_s, sharpness, set, file.

Usage:  ~/.venvs/photo/bin/python -I work/tools/extract_frames.py [clip ...]
        (no args = every .mov in "camera jib videos/")
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "camera jib videos"
FRAMES = ROOT / "work" / "frames"
PROXIES = ROOT / "work" / "proxies"
INDEX = FRAMES / "index.csv"

WINDOW = 12             # frames per window (0.2 s at 60 fps)  [assumed, P1-2]
SCORE_W, SCORE_H = 540, 960   # portrait scoring resolution
JPEG_Q = 2              # ffmpeg -q:v (2 = near-lossless JPEG)


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
         "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets:stream_side_data=rotation",
         "-show_entries", "format=duration", "-of", "json", str(path)],
        check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def score_frames(path: Path) -> np.ndarray:
    """Variance of Laplacian for every decoded frame, in decode order."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0",
           "-fps_mode", "passthrough",
           "-vf", f"scale={SCORE_W}:{SCORE_H}", "-pix_fmt", "gray",
           "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n_bytes = SCORE_W * SCORE_H
    scores = []
    while True:
        buf = proc.stdout.read(n_bytes)
        if len(buf) < n_bytes:
            break
        img = np.frombuffer(buf, np.uint8).reshape(SCORE_H, SCORE_W)
        scores.append(cv2.Laplacian(img, cv2.CV_64F).var())
    proc.wait()
    if proc.returncode:
        raise RuntimeError(f"ffmpeg scoring failed for {path.name}")
    return np.asarray(scores)


def pick_sharpest(scores: np.ndarray, window: int) -> list[int]:
    picks = []
    for start in range(0, len(scores), window):
        seg = scores[start:start + window]
        if len(seg) < window // 2:      # drop a tiny tail window
            break
        picks.append(start + int(np.argmax(seg)))
    return picks


def extract(path: Path, frames: list[int], out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    expr = "+".join(f"eq(n\\,{n})" for n in frames)
    tmp_pattern = out_dir / "_tmp_%05d.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-map", "0:v:0",
                    "-vf", f"select='{expr}'", "-fps_mode", "passthrough",
                    "-q:v", str(JPEG_Q), str(tmp_pattern)], check=True)
    tmp = sorted(out_dir.glob("_tmp_*.jpg"))
    if len(tmp) != len(frames):
        raise RuntimeError(f"{path.name}: expected {len(frames)} frames, got {len(tmp)}")
    files = []
    for f, n in zip(tmp, frames):
        dst = out_dir / f"{path.stem}_f{n:05d}.jpg"
        f.replace(dst)
        files.append(dst)
    return files


def proxy(path: Path) -> Path:
    PROXIES.mkdir(parents=True, exist_ok=True)
    dst = PROXIES / f"{path.stem}_1080p.mp4"
    if not dst.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-map", "0:v:0",
                        "-vf", "scale=-2:1920", "-c:v", "libx264", "-crf", "23",
                        "-preset", "veryfast", "-an", str(dst)], check=True)
    return dst


def contact_sheet(files: list[Path], dst: Path, cols: int = 10, thumb_w: int = 216) -> None:
    thumbs = []
    for f in files:
        img = cv2.imread(str(f))
        h = int(img.shape[0] * thumb_w / img.shape[1])
        t = cv2.resize(img, (thumb_w, h), interpolation=cv2.INTER_AREA)
        cv2.putText(t, f.stem.split("_f")[-1], (4, 18), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, (0, 255, 255), 2, cv2.LINE_AA)
        thumbs.append(t)
    th, tw = thumbs[0].shape[:2]
    rows = (len(thumbs) + cols - 1) // cols
    sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for i, t in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet[r * th:r * th + t.shape[0], c * tw:c * tw + t.shape[1]] = t
    cv2.imwrite(str(dst), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])


def main(argv: list[str]) -> None:
    clips = [SRC / a for a in argv] if argv else sorted(SRC.glob("*.mov"))
    FRAMES.mkdir(parents=True, exist_ok=True)
    rows = []
    if INDEX.exists():   # keep rows of clips not being redone
        names = {c.stem for c in clips}
        with INDEX.open() as fh:
            rows = [r for r in csv.DictReader(fh) if r["clip"] not in names]
    for clip in clips:
        info = probe(clip)
        num, den = map(int, info["streams"][0]["r_frame_rate"].split("/"))
        fps = num / den
        scores = score_frames(clip)
        picks = pick_sharpest(scores, WINDOW)
        out_dir = FRAMES / clip.stem / "sfm"
        files = extract(clip, picks, out_dir)
        proxy(clip)
        contact_sheet(files, FRAMES / clip.stem / "contact_sfm.jpg")
        np.save(FRAMES / clip.stem / "sharpness.npy", scores)
        for n, f in zip(picks, files):
            rows.append({"clip": clip.stem, "frame": n, "t_s": f"{n / fps:.3f}",
                         "sharpness": f"{scores[n]:.1f}", "set": "sfm",
                         "file": str(f.relative_to(ROOT))})
        print(f"{clip.stem}: {len(scores)} frames scored, {len(picks)} kept, "
              f"sharpness median {np.median(scores):.0f} (kept median "
              f"{np.median(scores[picks]):.0f})", flush=True)
    with INDEX.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["clip", "frame", "t_s", "sharpness", "set", "file"])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1:])
