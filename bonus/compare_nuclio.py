"""Compare CVAT Nuclio auto-annotations against offline pred_*.json (Bonus Hướng 2).

Usage:
    python bonus/compare_nuclio.py --host http://localhost:8080 --user <user> \
        --job <job_id> --frames d14_087/frames_A.txt --offline d14_087/pred_A.json
"""

from __future__ import annotations

import argparse
import getpass
import json
import math
import os
import urllib.request
from base64 import b64encode
from pathlib import Path


def _fetch_json(url: str, user: str, password: str) -> dict:
    token = b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(url, headers={"Authorization": f"Basic {token}"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _read_frames(path: Path) -> list[str]:
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def _match_centers(cvat_boxes: list[dict], off_boxes: list[dict], max_dist: float = 0.5) -> int:
    used = set()
    matched = 0
    for cb in cvat_boxes:
        best_j, best_d = None, max_dist + 1.0
        for j, ob in enumerate(off_boxes):
            if j in used or ob["label"] != cb["label"]:
                continue
            d = math.dist((cb["x"], cb["y"], cb["z"]), (ob["x"], ob["y"], ob["z"]))
            if d <= max_dist and d < best_d:
                best_j, best_d = j, d
        if best_j is not None:
            used.add(best_j)
            matched += 1
    return matched


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--host", default="http://localhost:8080")
    ap.add_argument("--user", required=True)
    ap.add_argument("--job", type=int, required=True, help="CVAT job ID")
    ap.add_argument("--frames", type=Path, required=True, help="frames_A.txt hoặc frames_B.txt")
    ap.add_argument("--offline", type=Path, required=True, help="pred_A.json hoặc pred_B.json")
    ap.add_argument("--max-dist", type=float, default=0.5, help="ngưỡng trùng tâm (m)")
    args = ap.parse_args()

    password = os.environ.get("CVAT_PASSWORD") or getpass.getpass("CVAT password: ")
    base = args.host.rstrip("/")
    job_info = _fetch_json(f"{base}/api/jobs/{args.job}", args.user, password)
    task_id = job_info["task_id"]
    labels_resp = _fetch_json(f"{base}/api/labels?task_id={task_id}&page_size=100", args.user, password)
    label_map = {item["id"]: item["name"] for item in labels_resp.get("results", [])}
    ann = _fetch_json(f"{base}/api/jobs/{args.job}/annotations", args.user, password)

    frames = _read_frames(args.frames)
    offline = json.loads(args.offline.read_text(encoding="utf-8"))["frames"]

    by_frame: dict[int, list[dict]] = {i: [] for i in range(len(frames))}
    for shape in ann.get("shapes", []):
        if shape.get("type") != "cuboid":
            continue
        pts = shape.get("points", [])
        if len(pts) < 9:
            continue
        fi = shape["frame"]
        if fi in by_frame:
            by_frame[fi].append({
                "label": label_map.get(shape["label_id"], str(shape["label_id"])),
                "x": pts[0], "y": pts[1], "z": pts[2],
            })

    print("| Frame | Box CVAT | Box offline | Trùng tâm ≤ 0,5 m | Ghi chú |")
    print("|---|---:|---:|---:|---|")
    tot_c = tot_o = tot_m = 0
    for idx, fname in enumerate(frames):
        cb = by_frame.get(idx, [])
        ob = offline.get(fname, [])
        m = _match_centers(cb, ob, args.max_dist)
        tot_c += len(cb)
        tot_o += len(ob)
        tot_m += m
        print(f"| {fname} | {len(cb)} | {len(ob)} | {m} | |")
    print(f"| **Tổng** | **{tot_c}** | **{tot_o}** | **{tot_m}** | |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
