#!/usr/bin/env python3
"""Local line-art reference index lookup & OpenCV stroke vectorization helper for sumi MCP.

Subcommands:
  catalog     Show distilled category map, 38-angle camera decoder & measured stroke sizes (works anywhere).
  search      Find matching reference images in a local 人体线稿 folder for `sumi`'s `set_reference`.
  vectorize   Extract simplified strokes/pen_paths from any line-art image into `sumi` `apply_commands` JSON.

Examples:
  python scripts/lineart_ref.py catalog
  python scripts/lineart_ref.py search --tag fist --limit 5
  python scripts/lineart_ref.py search --group turntable --elevation low --azimuth 60 --limit 5
  python scripts/lineart_ref.py vectorize path/to/hand.jpg --width 1200 --height 1200 --layer 3 --mode sketch
"""

import argparse
import json
import math
import os
import pathlib
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
ATLAS_PATH = SCRIPT_DIR.parent / "references" / "lineart-atlas-index.json"


def load_atlas() -> Dict[str, Any]:
    return json.loads(ATLAS_PATH.read_text(encoding="utf-8"))


def find_ref_root(explicit: Optional[str]) -> Optional[pathlib.Path]:
    candidates = []
    if explicit:
        candidates.append(pathlib.Path(explicit))
    if os.environ.get("SUMI_REF_DIR"):
        candidates.append(pathlib.Path(os.environ["SUMI_REF_DIR"]))
    candidates.extend([
        SCRIPT_DIR.parent / "20000张高清线稿" / "人体线稿",
        pathlib.Path.cwd() / "20000张高清线稿" / "人体线稿",
    ])
    for c in candidates:
        if c.exists() and c.is_dir():
            return c.resolve()
    return None


def turntable_index(elevation: Optional[str], azimuth: Optional[int]) -> Optional[int]:
    if not elevation:
        return None
    if elevation == "top":
        return 37
    if elevation == "bottom":
        return 38
    base = {"eye": 1, "high": 13, "low": 25}.get(elevation)
    if base is None:
        return None
    az = 0 if azimuth is None else (azimuth % 360)
    step = round(az / 30.0) % 12
    return base + step


def natural_key(p: pathlib.Path) -> List[Any]:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.stem)]


def cmd_catalog(args: argparse.Namespace) -> None:
    atlas = load_atlas()
    print(json.dumps(atlas, indent=2, ensure_ascii=False))


def cmd_search(args: argparse.Namespace) -> None:
    atlas = load_atlas()
    root = find_ref_root(args.root)
    if root is None:
        sys.exit(
            "Local reference folder not found. Pass --root <path-to-人体线稿> or set SUMI_REF_DIR."
        )

    matched_cats = []
    for cat in atlas["categories"]:
        if args.group and cat["group"] != args.group:
            continue
        if args.category and cat["id"] != args.category:
            continue
        if args.tag:
            t = args.tag.lower()
            hay = " ".join(cat["tags"] + [cat["id"], cat["group"], cat["rel_dir"]]).lower()
            if t not in hay:
                continue
        matched_cats.append(cat)

    if not matched_cats:
        sys.exit("No matching categories. Run `catalog` to see available groups/tags.")

    view_idx = turntable_index(args.elevation, args.azimuth)
    results = []
    for cat in matched_cats:
        cdir = root / pathlib.Path(*cat["rel_dir"].split("/"))
        if not cdir.exists():
            continue
        if cat.get("turntable_38") and view_idx is not None:
            # Find subcode files matching _<view_idx>.jpg or _<view_idx>a.jpg
            subdirs = [d for d in sorted(cdir.iterdir()) if d.is_dir()]
            if args.subcode:
                subdirs = [d for d in subdirs if d.name.lower() == args.subcode.lower()]
            for sd in subdirs:
                for p in sorted(sd.iterdir(), key=natural_key):
                    m = re.search(r"_(\d+)[a-z]?$", p.stem, re.I)
                    if m and int(m.group(1)) == view_idx:
                        results.append({
                            "category": cat["id"],
                            "subcode": sd.name,
                            "view_index": view_idx,
                            "elevation": args.elevation,
                            "azimuth_deg": args.azimuth,
                            "recommended_stroke_px_per_1000": cat["recommended_stroke_px_per_1000"],
                            "path": str(p.resolve()),
                        })
                        break
        else:
            files = [
                p for p in sorted(cdir.rglob("*"), key=natural_key)
                if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
            ]
            if not files:
                continue
            step = max(1, len(files) // max(1, args.limit))
            for p in files[::step][: args.limit]:
                results.append({
                    "category": cat["id"],
                    "recommended_stroke_px_per_1000": cat["recommended_stroke_px_per_1000"],
                    "path": str(p.resolve()),
                })

    out = {
        "root": str(root),
        "view_index": view_idx,
        "count": min(len(results), args.limit),
        "matches": results[: args.limit],
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))


def _zhang_suen_thin(binary_01):
    """Fast vectorized Zhang-Suen thinning returning a 1-pixel medial skeleton."""
    import numpy as np

    img = binary_01.astype(np.uint8).copy()
    # Pad by 1 pixel so 3x3 slices stay in bounds
    img = np.pad(img, 1, mode="constant", constant_values=0)
    while True:
        changed = False
        for step in (0, 1):
            p2 = img[0:-2, 1:-1]
            p3 = img[0:-2, 2:]
            p4 = img[1:-1, 2:]
            p5 = img[2:, 2:]
            p6 = img[2:, 1:-1]
            p7 = img[2:, 0:-2]
            p8 = img[1:-1, 0:-2]
            p9 = img[0:-2, 0:-2]
            core = img[1:-1, 1:-1]

            nb = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9
            transitions = (
                ((p2 == 0) & (p3 == 1)).astype(np.uint8)
                + ((p3 == 0) & (p4 == 1)).astype(np.uint8)
                + ((p4 == 0) & (p5 == 1)).astype(np.uint8)
                + ((p5 == 0) & (p6 == 1)).astype(np.uint8)
                + ((p6 == 0) & (p7 == 1)).astype(np.uint8)
                + ((p7 == 0) & (p8 == 1)).astype(np.uint8)
                + ((p8 == 0) & (p9 == 1)).astype(np.uint8)
                + ((p9 == 0) & (p2 == 1)).astype(np.uint8)
            )
            if step == 0:
                cond = (core == 1) & (nb >= 2) & (nb <= 6) & (transitions == 1) & ((p2 * p4 * p6) == 0) & ((p4 * p6 * p8) == 0)
            else:
                cond = (core == 1) & (nb >= 2) & (nb <= 6) & (transitions == 1) & ((p2 * p4 * p8) == 0) & ((p2 * p6 * p8) == 0)
            if np.any(cond):
                core[cond] = 0
                changed = True
        if not changed:
            break
    return img[1:-1, 1:-1]


def _trace_skeleton_paths(skel):
    """Trace 1-pixel skeleton into long continuous single-centerline polylines.

    Prunes redundant diagonal staircase edges (where a 4-neighbor path exists),
    then walks greedily following the smoothest tangent direction across T-junctions.
    """
    import numpy as np

    ys, xs = np.nonzero(skel)
    pixels = set(zip(xs.tolist(), ys.tolist()))
    if not pixels:
        return []

    # Build minimal 8-connected graph: omit diagonal (dx,dy) if either orthogonal step exists
    adj = {}
    for x, y in pixels:
        nbs = []
        ortho = set()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) in pixels:
                nbs.append((x + dx, y + dy))
                ortho.add((dx, dy))
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            if (x + dx, y + dy) in pixels:
                if (dx, 0) not in ortho and (0, dy) not in ortho:
                    nbs.append((x + dx, y + dy))
        adj[(x, y)] = nbs

    visited_edges = set()
    paths = []

    def edge_key(a, b):
        return (a, b) if a <= b else (b, a)

    def walk_from(start, first_nxt):
        visited_edges.add(edge_key(start, first_nxt))
        chain = [start, first_nxt]
        cur = first_nxt
        while True:
            cands = [n for n in adj[cur] if edge_key(cur, n) not in visited_edges]
            if not cands:
                break
            if len(cands) == 1:
                nxt = cands[0]
            else:
                # Pick smoothest continuation matching recent tangent vector
                ref = chain[max(0, len(chain) - 4)]
                vx, vy = cur[0] - ref[0], cur[1] - ref[1]
                vlen = math.hypot(vx, vy) or 1.0
                best, best_dot = cands[0], -2.0
                for n in cands:
                    dx, dy = n[0] - cur[0], n[1] - cur[1]
                    d = (vx * dx + vy * dy) / (vlen * (math.hypot(dx, dy) or 1.0))
                    if d > best_dot:
                        best_dot, best = d, n
                nxt = best
            visited_edges.add(edge_key(cur, nxt))
            chain.append(nxt)
            cur = nxt
        return chain

    # Start from true endpoints (deg == 1), then junctions (deg >= 3), then closed loops (deg == 2)
    for group in (
        [p for p, nbs in adj.items() if len(nbs) == 1],
        [p for p, nbs in adj.items() if len(nbs) >= 3],
        [p for p, nbs in adj.items() if len(nbs) == 2],
    ):
        for s in group:
            for nxt in adj[s]:
                if edge_key(s, nxt) in visited_edges:
                    continue
                paths.append(walk_from(s, nxt))

    return paths


def cmd_vectorize(args: argparse.Namespace) -> None:
    try:
        import cv2
        import numpy as np
    except ImportError:
        sys.exit("vectorize requires opencv-python and numpy (`pip install opencv-python numpy`).")

    img_path = pathlib.Path(args.image)
    if not img_path.exists():
        sys.exit(f"Image not found: {img_path}")

    data = np.fromfile(str(img_path), dtype=np.uint8)
    gray = cv2.imdecode(data, cv2.IMREAD_GRAYSCALE)
    if gray is None:
        sys.exit(f"Failed to decode image: {img_path}")

    ih, iw = gray.shape
    ink = (gray < args.threshold).astype(np.uint8)
    if int(ink.sum()) < 20:
        sys.exit("No dark ink pixels detected; try raising --threshold.")

    # Measure local stroke radius via distance transform for pressure estimation
    dist = cv2.distanceTransform(ink, cv2.DIST_L2, 3)
    positive = dist[dist > 0.5]
    med_r = float(np.median(positive)) if len(positive) else 1.5

    # Tight bounding box around ink so artwork frames cleanly inside target box
    ys, xs = np.nonzero(ink)
    ix0, ix1 = int(xs.min()), int(xs.max())
    iy0, iy1 = int(ys.min()), int(ys.max())
    ibw, ibh = max(1, ix1 - ix0), max(1, iy1 - iy0)

    if args.box:
        bx0, by0, bx1, by1 = [float(p) for p in args.box.split(",")]
    else:
        margin = 0.06
        bx0, by0 = args.width * margin, args.height * margin
        bx1, by1 = args.width * (1 - margin), args.height * (1 - margin)

    # Fit preserving aspect ratio
    scale = min((bx1 - bx0) / ibw, (by1 - by0) / ibh)
    ox = bx0 + ((bx1 - bx0) - ibw * scale) * 0.5
    oy = by0 + ((by1 - by0) - ibh * scale) * 0.5

    # Downscale tight crop to <=900px for instant single-centerline thinning
    crop_ink = ink[iy0 : iy1 + 1, ix0 : ix1 + 1]
    crop_dist = dist[iy0 : iy1 + 1, ix0 : ix1 + 1]
    max_side = max(ibw, ibh)
    work_scale = min(1.0, 900.0 / max_side)
    if work_scale < 1.0:
        nw, nh = max(2, int(ibw * work_scale)), max(2, int(ibh * work_scale))
        work_ink = (cv2.resize(crop_ink, (nw, nh), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8)
    else:
        work_ink = crop_ink

    skel = _zhang_suen_thin(work_ink)
    raw_paths = _trace_skeleton_paths(skel)
    # Sort longest strokes first
    raw_paths.sort(key=len, reverse=True)

    commands = []
    eps_work = args.epsilon * work_scale
    min_len_work = max(3.0, args.min_length * work_scale)
    for chain in raw_paths:
        if len(commands) >= args.max_strokes:
            break
        if len(chain) < min_len_work:
            continue
        arr = np.array(chain, dtype=np.float32).reshape(-1, 1, 2)
        approx = cv2.approxPolyDP(arr, eps_work, False).reshape(-1, 2)
        if len(approx) < 2:
            continue

        mapped = []
        for wx, wy in approx:
            sx = float(wx) / work_scale
            sy = float(wy) / work_scale
            cx = round(ox + sx * scale, 1)
            cy = round(oy + sy * scale, 1)
            rx = min(ibw - 1, max(0, int(round(sx))))
            ry = min(ibh - 1, max(0, int(round(sy))))
            r_local = float(crop_dist[ry, rx])
            pr = max(0.35, min(1.25, (r_local / max(0.5, med_r)) * 0.90))
            mapped.append((cx, cy, round(pr, 3)))

        if args.mode == "pen":
            nodes = [{"x": x, "y": y, "pressure": p} for x, y, p in mapped]
            commands.append({
                "op": "pen_path",
                "layer": args.layer,
                "nodes": nodes,
                "curve": "normal",
                "closed": False,
                "style": {
                    "color": args.color,
                    "size": round(max(1.2, args.height * 0.0024), 2),
                    "density": 1.0,
                    "hardness": 4,
                },
            })
        else:
            points = [{"x": x, "y": y, "pressure": p} for x, y, p in mapped]
            commands.append({
                "op": "stroke",
                "layer": args.layer,
                "brush": {"base": "trace"},
                "points": points,
            })

    payload: Dict[str, Any] = {"commands": commands, "preview": "auto"}
    if args.mode == "sketch":
        payload["brushes"] = {
            "trace": {
                "tool": "pencil",
                "size": round(max(1.2, args.height * 0.0022), 2),
                "color": args.color,
                "density": 0.65,
                "hardness": 0.85,
                "size_by_pressure": True,
                "min_size": 0.35,
            }
        }
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def main() -> None:
    ap = argparse.ArgumentParser(description="Line-art reference atlas lookup & vectorization helper for sumi MCP.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cat = sub.add_parser("catalog", help="Print the distilled line-art atlas metadata & 38-angle spec.")
    p_cat.set_defaults(func=cmd_catalog)

    p_src = sub.add_parser("search", help="Search local 人体线稿 folder for reference image paths.")
    p_src.add_argument("--root", type=str, default=None, help="Path to local 人体线稿 folder.")
    p_src.add_argument("--group", choices=["hands", "action", "character", "anatomy", "turntable"], default=None)
    p_src.add_argument("--category", type=str, default=None, help="Exact category ID from catalog.")
    p_src.add_argument("--tag", type=str, default=None, help="Keyword tag (e.g., fist, sword, gun, run, couple).")
    p_src.add_argument("--subcode", type=str, default=None, help="Turntable subcode (e.g., hd, ck, hr).")
    p_src.add_argument("--elevation", choices=["eye", "high", "low", "top", "bottom"], default=None)
    p_src.add_argument("--azimuth", type=int, default=None, help="Camera azimuth in degrees (0..330, 30-deg steps).")
    p_src.add_argument("--limit", type=int, default=6, help="Max results to return.")
    p_src.set_defaults(func=cmd_search)

    p_vec = sub.add_parser("vectorize", help="Extract simplified strokes/pen_paths from a line-art image.")
    p_vec.add_argument("image", type=str, help="Path to input line-art image.")
    p_vec.add_argument("--width", type=int, default=1200, help="Target sumi canvas width.")
    p_vec.add_argument("--height", type=int, default=1600, help="Target sumi canvas height.")
    p_vec.add_argument("--box", type=str, default=None, help="Optional target box x0,y0,x1,y1.")
    p_vec.add_argument("--layer", type=int, default=2, help="Target sumi layer ID.")
    p_vec.add_argument("--mode", choices=["sketch", "pen"], default="sketch", help="Output raster strokes or pen_path.")
    p_vec.add_argument("--color", type=str, default="#4a6fa5", help="Stroke hex color.")
    p_vec.add_argument("--threshold", type=int, default=190, help="Grayscale ink threshold (0..255).")
    p_vec.add_argument("--epsilon", type=float, default=2.2, help="Douglas-Peucker simplification epsilon in source px.")
    p_vec.add_argument("--min-length", type=float, default=18.0, help="Minimum source contour arc length in px.")
    p_vec.add_argument("--max-strokes", type=int, default=160, help="Maximum strokes to emit.")
    p_vec.set_defaults(func=cmd_vectorize)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
