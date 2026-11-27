"""Nuclio serverless function wrapping PointPillars for CVAT 3D cuboid auto-annotation."""

from __future__ import annotations

import base64
import json
import math
from dataclasses import replace

import numpy as np

from vf_pp.core import VF_NAMES, Config, Detector

_LOG_51 = math.log1p(50.0)


def _invert_intensity_gray(gray: np.ndarray) -> np.ndarray:
    """Invert vf_common.intensity_gray: 40 -> 0.0, 40..255 -> log-scale 0..50."""
    g = gray.astype(np.float32)
    frac = np.clip((g - 40.0) / 215.0, 0.0, 1.0)
    inten = np.expm1(frac * _LOG_51)
    inten[g <= 40.0] = 0.0
    return inten.astype(np.float32)


def parse_pcd(raw: bytes) -> np.ndarray:
    """Parse binary or ASCII PCD (x y z rgb) into float32 (N, 4) [x, y, z, intensity]."""
    marker = b"DATA binary\n"
    idx = raw.find(marker)
    if idx != -1:
        header_text = raw[:idx].decode("ascii", errors="ignore")
        body = raw[idx + len(marker):]
        n_pts = None
        for line in header_text.splitlines():
            if line.startswith("POINTS "):
                n_pts = int(line.split()[1])
                break
        if n_pts is None:
            n_pts = len(body) // 16
        dt = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("rgb", "<u4")])
        arr = np.frombuffer(body[: n_pts * 16], dtype=dt)
        gray = arr["rgb"] & np.uint32(0xFF)
        inten = _invert_intensity_gray(gray)
        return np.column_stack((arr["x"], arr["y"], arr["z"], inten)).astype(np.float32)

    ascii_marker = b"DATA ascii\n"
    idx = raw.find(ascii_marker)
    if idx != -1:
        lines = raw[idx + len(ascii_marker):].decode("ascii", errors="ignore").splitlines()
        rows = []
        for line in lines:
            parts = line.split()
            if len(parts) >= 4:
                x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
                rgb = int(float(parts[3]))
                g = rgb & 0xFF
                inten = 0.0 if g <= 40 else math.expm1(min(1.0, (g - 40.0) / 215.0) * _LOG_51)
                rows.append((x, y, z, inten))
        return np.array(rows, dtype=np.float32) if rows else np.zeros((0, 4), dtype=np.float32)

    raise ValueError("Unsupported PCD format: missing DATA binary / DATA ascii header")


def init_context(context):
    context.logger.info("Loading PointPillars model...")
    context.user_data.base_cfg = Config()
    context.user_data.detector = Detector(context.user_data.base_cfg)
    context.logger.info("PointPillars model ready.")


def handler(context, event):
    body = event.body if isinstance(event.body, dict) else json.loads(event.body)
    threshold = body.get("threshold")
    cfg = context.user_data.base_cfg
    if threshold is not None:
        cfg = replace(cfg, score_thr=float(threshold))
    context.user_data.detector.set_config(cfg)

    pcd_bytes = base64.b64decode(body["image"])
    points = parse_pcd(pcd_bytes)
    boxes = context.user_data.detector.detect(points)

    results = [
        {
            "type": "cuboid",
            "label": VF_NAMES.get(box["label"], str(box["label"])),
            "confidence": f"{box.get('score', 0.0):.4f}",
            "points": [
                float(box["x"]),
                float(box["y"]),
                float(box["z"]),
                0.0,
                0.0,
                float(box["yaw"]),
                float(box["length"]),
                float(box["width"]),
                float(box["height"]),
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
            ],
        }
        for box in boxes
    ]
    return context.Response(
        body=json.dumps(results),
        headers={},
        content_type="application/json",
        status_code=200,
    )
