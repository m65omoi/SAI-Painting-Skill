#!/usr/bin/env python3
"""Parametric SAI/SAI2 figure and hand construction blueprint generator for sumi MCP.

Generates normalized, anatomically proportioned construction guides (head oval +
yaw/pitch crosshairs, ribcage/pelvis orientation, spine line of action, limb
volumes, ground-plane trapezoid, or palm-wedge + arched finger scaffolds) as
ready-to-execute `sumi` `apply_commands` JSON payloads.

Zero external dependencies (Python 3.9+ stdlib only).

Examples:
  python scripts/pose_blueprint.py --list
  python scripts/pose_blueprint.py --pose standing_neutral --width 1200 --height 1600 --layer 3
  python scripts/pose_blueprint.py --pose punch_foreshortened --width 1600 --height 1600 --camera low --layer 3
  python scripts/pose_blueprint.py --pose hand_open --width 1200 --height 1200 --box 700,600,1050,950 --layer 3
"""

import argparse
import json
import math
import sys
from typing import Any, Dict, List, Optional, Tuple

Point2 = Tuple[float, float]


def ellipse_pts(
    cx: float, cy: float, rx: float, ry: float, n: int = 24, angle_deg: float = 0.0
) -> List[Point2]:
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for i in range(n + 1):
        t = math.tau * i / n
        lx, ly = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    return pts


def quad_curve(p0: Point2, p1: Point2, p2: Point2, n: int = 10) -> List[Point2]:
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def limb_tube(
    a: Point2, b: Point2, ra: float, rb: float
) -> List[List[Point2]]:
    """Return two tapered side contour strokes plus centerline for a limb segment."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    if ln < 1e-5:
        return []
    nx, ny = -dy / ln, dx / ln
    left = [(a[0] + nx * ra, a[1] + ny * ra), (b[0] + nx * rb, b[1] + ny * rb)]
    right = [(a[0] - nx * ra, a[1] - ny * ra), (b[0] - nx * rb, b[1] - ny * rb)]
    return [left, right]


def joint_ring(c: Point2, r: float) -> List[Point2]:
    return ellipse_pts(c[0], c[1], r, r, n=12)


def build_figure(
    spec: Dict[str, Any], camera: str = "eye", aspect: float = 1.0
) -> List[Tuple[str, List[Point2]]]:
    """Build normalized (0..1, 0..1) construction strokes from joint landmarks.

    `aspect` is box_height / box_width so circles/heads stay isotropic on tall canvases.
    """
    strokes: List[Tuple[str, List[Point2]]] = []
    # Copy landmarks and apply subtle camera elevation perspective transform
    pts: Dict[str, Point2] = {}
    for k, v in spec["joints"].items():
        x, y = float(v[0]), float(v[1])
        if camera == "high":
            # High-angle (+30 deg): upper body expands, lower compresses vertically & narrows
            scale_x = 1.12 - 0.24 * y
            x = 0.5 + (x - 0.5) * scale_x
            y = 0.08 + 0.84 * (y ** 0.90)
        elif camera == "low":
            # Low-angle (-30 deg): lower body expands, upper tapers
            scale_x = 0.88 + 0.24 * y
            x = 0.5 + (x - 0.5) * scale_x
            y = 0.08 + 0.84 * (y ** 1.12)
        pts[k] = (x, y)

    head_c = pts["head"]
    hrx, hry = spec.get("head_r", (0.046 * aspect, 0.058))
    if camera == "high":
        hrx *= 1.14
        hry *= 1.10
    elif camera == "low":
        hrx *= 0.92
        hry *= 0.94
    yaw = spec.get("head_yaw", 0.0)
    tilt = spec.get("head_tilt", 0.0)
    pitch = spec.get("head_pitch", 0.0) + (0.28 if camera == "high" else (-0.28 if camera == "low" else 0.0))

    # 1. Head oval + yaw/pitch crosshairs
    strokes.append(("primary", ellipse_pts(head_c[0], head_c[1], hrx, hry, n=24, angle_deg=tilt)))
    # Vertical facial centerline
    strokes.append((
        "guide",
        quad_curve(
            (head_c[0], head_c[1] - hry),
            (head_c[0] + hrx * yaw * 0.9, head_c[1]),
            (head_c[0] + hrx * yaw * 0.25, head_c[1] + hry),
            n=10,
        ),
    ))
    # Horizontal brow/eye arc
    strokes.append((
        "guide",
        quad_curve(
            (head_c[0] - hrx, head_c[1] + hry * pitch * 0.35),
            (head_c[0], head_c[1] + hry * (0.05 + pitch * 0.85)),
            (head_c[0] + hrx, head_c[1] + hry * pitch * 0.35),
            n=10,
        ),
    ))

    # 2. Spine / Line of action
    strokes.append(("guide", quad_curve(pts["neck"], pts["waist"], pts["pelvis"], n=12)))

    # 3. Ribcage trapezoid & pelvis briefs wedge
    ls, rs = pts["l_shoulder"], pts["r_shoulder"]
    lh, rh = pts["l_hip"], pts["r_hip"]
    lw = (pts["waist"][0] - (rs[0] - ls[0]) * 0.33, pts["waist"][1])
    rw = (pts["waist"][0] + (rs[0] - ls[0]) * 0.33, pts["waist"][1])
    strokes.append(("primary", [ls, rs, rw, lw, ls]))
    strokes.append(("guide", [pts["neck"], pts["waist"]]))  # sternum centerline
    # Pelvis wedge
    crotch = ((lh[0] + rh[0]) * 0.5, max(lh[1], rh[1]) + 0.055)
    strokes.append(("primary", [lw, rw, rh, crotch, lh, lw]))

    # 4. Neck & Limb tubes + joint circles
    strokes.append(("primary", [
        (head_c[0] - hrx * 0.32, head_c[1] + hry * 0.85),
        (pts["neck"][0] - hrx * 0.35, pts["neck"][1]),
    ]))
    strokes.append(("primary", [
        (head_c[0] + hrx * 0.32, head_c[1] + hry * 0.85),
        (pts["neck"][0] + hrx * 0.35, pts["neck"][1]),
    ]))

    limb_defs = [
        ("l_shoulder", "l_elbow", 0.023, 0.018),
        ("l_elbow", "l_wrist", 0.018, 0.013),
        ("r_shoulder", "r_elbow", 0.023, 0.018),
        ("r_elbow", "r_wrist", 0.018, 0.013),
        ("l_hip", "l_knee", 0.036, 0.024),
        ("l_knee", "l_ankle", 0.023, 0.015),
        ("r_hip", "r_knee", 0.036, 0.024),
        ("r_knee", "r_ankle", 0.023, 0.015),
    ]
    scale_overrides = spec.get("limb_scale", {})
    for a_k, b_k, ra, rb in limb_defs:
        sa = scale_overrides.get(a_k, 1.0)
        sb = scale_overrides.get(b_k, 1.0)
        for seg in limb_tube(pts[a_k], pts[b_k], ra * sa, rb * sb):
            strokes.append(("primary", seg))
        strokes.append(("guide", [pts[a_k], pts[b_k]]))

    # Joint markers (shoulders, elbows, knees)
    for jk, jr in [
        ("l_shoulder", 0.014), ("r_shoulder", 0.014),
        ("l_elbow", 0.011), ("r_elbow", 0.011),
        ("l_knee", 0.015), ("r_knee", 0.015),
    ]:
        strokes.append(("guide", joint_ring(pts[jk], jr * scale_overrides.get(jk, 1.0))))

    # Hand mittens & foot wedges
    for wk, ek, hk in [("l_wrist", "l_elbow", "l_hand"), ("r_wrist", "r_elbow", "r_hand")]:
        w_p = pts[wk]
        h_p = pts.get(hk)
        if h_p is None:
            dx, dy = w_p[0] - pts[ek][0], w_p[1] - pts[ek][1]
            ln = max(1e-5, math.hypot(dx, dy))
            h_p = (w_p[0] + dx / ln * 0.055, w_p[1] + dy / ln * 0.055)
        sc = scale_overrides.get(wk, 1.0)
        strokes.append(("primary", ellipse_pts((w_p[0] + h_p[0]) * 0.5, (w_p[1] + h_p[1]) * 0.5, 0.022 * sc, 0.030 * sc, n=14)))

    for ak, fk in [("l_ankle", "l_toe"), ("r_ankle", "r_toe")]:
        ap = pts[ak]
        tp = pts.get(fk, (ap[0] + (0.04 if ak.startswith("r") else -0.04), ap[1] + 0.028))
        heel = (ap[0] - (tp[0] - ap[0]) * 0.25, ap[1] + 0.028)
        strokes.append(("primary", [ap, tp, heel, ap]))

    # Optional prop/weapon lines (sword, gun, bow)
    for prop_line in spec.get("props", []):
        mapped = []
        for x, y in prop_line:
            if camera == "high":
                x = 0.5 + (x - 0.5) * (1.12 - 0.24 * y)
                y = 0.08 + 0.84 * (y ** 0.90)
            elif camera == "low":
                x = 0.5 + (x - 0.5) * (0.88 + 0.24 * y)
                y = 0.08 + 0.84 * (y ** 1.12)
            mapped.append((x, y))
        strokes.append(("accent", mapped))

    # Ground plane trapezoid for low-angle or grounded poses
    if camera == "low" or spec.get("ground_plane", False):
        gy = max(pts["l_ankle"][1], pts["r_ankle"][1]) + 0.032
        gy = min(0.96, gy)
        strokes.append(("guide", [
            (0.28, gy - 0.045), (0.72, gy - 0.045),
            (0.80, gy + 0.035), (0.20, gy + 0.035), (0.28, gy - 0.045),
        ]))

    return strokes


def build_hand(spec: Dict[str, Any]) -> List[Tuple[str, List[Point2]]]:
    """Build normalized (0..1, 0..1) hand construction scaffold."""
    strokes: List[Tuple[str, List[Point2]]] = []
    # Wrist & palm trapezoid
    palm = spec["palm"]
    strokes.append(("primary", palm + [palm[0]]))
    if "wrist" in spec:
        for seg in spec["wrist"]:
            strokes.append(("primary", seg))
    # Knuckle arch guide
    if "knuckle_arch" in spec:
        strokes.append(("guide", spec["knuckle_arch"]))
    # Thumb saddle
    if "thumb_pad" in spec:
        strokes.append(("guide", spec["thumb_pad"]))
    # Optional held prop (pen, cylinder)
    for prop in spec.get("props", []):
        strokes.append(("accent", prop))
    # Fingers (each is a chain of joint points + width radius)
    for chain, width in spec["fingers"]:
        strokes.append(("guide", chain))
        for i in range(len(chain) - 1):
            ra = width * (1.0 - 0.14 * i)
            rb = width * (1.0 - 0.14 * (i + 1))
            for seg in limb_tube(chain[i], chain[i + 1], ra, rb):
                strokes.append(("primary", seg))
            strokes.append(("guide", joint_ring(chain[i], ra * 0.72)))
        tip = chain[-1]
        strokes.append(("primary", ellipse_pts(tip[0], tip[1], width * 0.62, width * 0.62, n=10)))
    return strokes


FIGURE_POSES: Dict[str, Dict[str, Any]] = {
    "standing_neutral": {
        "desc": "Modern anime 7-head contrapposto standing pose (weight on right leg)",
        "head_yaw": 0.18, "head_tilt": -3.0, "ground_plane": True,
        "joints": {
            "head": (0.50, 0.14), "neck": (0.50, 0.22), "waist": (0.51, 0.39), "pelvis": (0.51, 0.49),
            "l_shoulder": (0.41, 0.24), "r_shoulder": (0.59, 0.255),
            "l_elbow": (0.37, 0.39), "r_elbow": (0.62, 0.40),
            "l_wrist": (0.36, 0.53), "r_wrist": (0.63, 0.54),
            "l_hip": (0.44, 0.495), "r_hip": (0.57, 0.48),
            "l_knee": (0.42, 0.70), "r_knee": (0.57, 0.69),
            "l_ankle": (0.40, 0.90), "r_ankle": (0.56, 0.90),
            "l_toe": (0.36, 0.93), "r_toe": (0.60, 0.93),
        },
    },
    "walk_stride": {
        "desc": "3/4 forward walking stride with opposing arm-leg swing",
        "head_yaw": 0.30, "head_tilt": 2.0, "ground_plane": True,
        "joints": {
            "head": (0.52, 0.14), "neck": (0.51, 0.22), "waist": (0.49, 0.39), "pelvis": (0.48, 0.49),
            "l_shoulder": (0.43, 0.24), "r_shoulder": (0.58, 0.25),
            "l_elbow": (0.36, 0.37), "r_elbow": (0.64, 0.38),
            "l_wrist": (0.33, 0.49), "r_wrist": (0.69, 0.48),
            "l_hip": (0.43, 0.49), "r_hip": (0.54, 0.49),
            "l_knee": (0.57, 0.68), "r_knee": (0.40, 0.68),
            "l_ankle": (0.64, 0.89), "r_ankle": (0.31, 0.86),
            "l_toe": (0.70, 0.91), "r_toe": (0.35, 0.91),
        },
    },
    "run_sprint": {
        "desc": "Dynamic forward-leaning sprint with strong knee lift and 80-deg elbow drive",
        "head_yaw": 0.45, "head_tilt": 8.0,
        "joints": {
            "head": (0.60, 0.16), "neck": (0.56, 0.23), "waist": (0.48, 0.39), "pelvis": (0.45, 0.48),
            "l_shoulder": (0.49, 0.24), "r_shoulder": (0.61, 0.26),
            "l_elbow": (0.36, 0.33), "r_elbow": (0.66, 0.40),
            "l_wrist": (0.44, 0.41), "r_wrist": (0.76, 0.33),
            "l_hip": (0.41, 0.48), "r_hip": (0.50, 0.49),
            "l_knee": (0.64, 0.60), "r_knee": (0.31, 0.66),
            "l_ankle": (0.56, 0.81), "r_ankle": (0.16, 0.80),
            "l_toe": (0.62, 0.85), "r_toe": (0.19, 0.85),
        },
    },
    "jump_dynamic": {
        "desc": "Airborne C-curve leap with one tucked knee and trailing extended leg",
        "head_yaw": -0.25, "head_tilt": -10.0, "head_pitch": -0.20,
        "joints": {
            "head": (0.44, 0.19), "neck": (0.46, 0.27), "waist": (0.48, 0.43), "pelvis": (0.47, 0.53),
            "l_shoulder": (0.39, 0.29), "r_shoulder": (0.53, 0.27),
            "l_elbow": (0.31, 0.19), "r_elbow": (0.62, 0.17),
            "l_wrist": (0.26, 0.08), "r_wrist": (0.58, 0.07),
            "l_hip": (0.42, 0.54), "r_hip": (0.52, 0.53),
            "l_knee": (0.31, 0.63), "r_knee": (0.66, 0.68),
            "l_ankle": (0.19, 0.77), "r_ankle": (0.84, 0.79),
            "l_toe": (0.14, 0.82), "r_toe": (0.89, 0.83),
        },
    },
    "crouch_ready": {
        "desc": "Low athletic crouch ready to spring, weight forward over planted soles",
        "head_yaw": 0.20, "head_pitch": 0.15, "ground_plane": True,
        "joints": {
            "head": (0.52, 0.34), "neck": (0.49, 0.42), "waist": (0.42, 0.55), "pelvis": (0.38, 0.63),
            "l_shoulder": (0.41, 0.44), "r_shoulder": (0.56, 0.45),
            "l_elbow": (0.34, 0.58), "r_elbow": (0.64, 0.57),
            "l_wrist": (0.41, 0.72), "r_wrist": (0.71, 0.67),
            "l_hip": (0.34, 0.63), "r_hip": (0.44, 0.64),
            "l_knee": (0.53, 0.66), "r_knee": (0.62, 0.72),
            "l_ankle": (0.43, 0.86), "r_ankle": (0.61, 0.89),
            "l_toe": (0.49, 0.90), "r_toe": (0.67, 0.91),
        },
    },
    "punch_foreshortened": {
        "desc": "Combat straight punch thrusting toward viewer with enlarged foreground fist",
        "head_yaw": 0.25, "head_tilt": -5.0, "ground_plane": True,
        "limb_scale": {"r_wrist": 2.1, "r_elbow": 1.35, "r_shoulder": 1.15},
        "joints": {
            "head": (0.48, 0.18), "neck": (0.49, 0.26), "waist": (0.47, 0.43), "pelvis": (0.46, 0.53),
            "l_shoulder": (0.40, 0.28), "r_shoulder": (0.57, 0.27),
            "l_elbow": (0.36, 0.42), "r_elbow": (0.63, 0.31),
            "l_wrist": (0.45, 0.30), "r_wrist": (0.73, 0.33), "r_hand": (0.78, 0.34),
            "l_hip": (0.40, 0.53), "r_hip": (0.53, 0.53),
            "l_knee": (0.35, 0.71), "r_knee": (0.58, 0.72),
            "l_ankle": (0.29, 0.89), "r_ankle": (0.56, 0.91),
            "l_toe": (0.25, 0.92), "r_toe": (0.62, 0.93),
        },
    },
    "sword_slash": {
        "desc": "Two-handed diagonal sword/bat swing with torso twist and sweeping blade arc",
        "head_yaw": -0.25, "head_tilt": 6.0, "ground_plane": True,
        "joints": {
            "head": (0.47, 0.17), "neck": (0.48, 0.25), "waist": (0.49, 0.41), "pelvis": (0.48, 0.50),
            "l_shoulder": (0.40, 0.27), "r_shoulder": (0.56, 0.28),
            "l_elbow": (0.46, 0.41), "r_elbow": (0.62, 0.42),
            "l_wrist": (0.55, 0.47), "r_wrist": (0.58, 0.49),
            "l_hip": (0.43, 0.50), "r_hip": (0.54, 0.51),
            "l_knee": (0.37, 0.70), "r_knee": (0.60, 0.69),
            "l_ankle": (0.32, 0.89), "r_ankle": (0.67, 0.89),
            "l_toe": (0.27, 0.92), "r_toe": (0.72, 0.92),
        },
        "props": [
            [(0.59, 0.50), (0.16, 0.36)],  # blade/bat shaft
            quad_curve((0.16, 0.36), (0.34, 0.10), (0.74, 0.18), n=16),  # motion arc
        ],
    },
    "gun_aim": {
        "desc": "Two-handed firearm combat aim stance with aligned eye-to-barrel sightline",
        "head_yaw": 0.38, "head_tilt": 4.0, "ground_plane": True,
        "joints": {
            "head": (0.44, 0.17), "neck": (0.44, 0.25), "waist": (0.43, 0.42), "pelvis": (0.42, 0.52),
            "l_shoulder": (0.36, 0.27), "r_shoulder": (0.51, 0.26),
            "l_elbow": (0.48, 0.35), "r_elbow": (0.59, 0.30),
            "l_wrist": (0.66, 0.27), "r_wrist": (0.68, 0.27),
            "l_hip": (0.37, 0.52), "r_hip": (0.48, 0.52),
            "l_knee": (0.30, 0.71), "r_knee": (0.56, 0.70),
            "l_ankle": (0.23, 0.90), "r_ankle": (0.62, 0.90),
            "l_toe": (0.28, 0.93), "r_toe": (0.68, 0.93),
        },
        "props": [
            [(0.66, 0.26), (0.83, 0.24), (0.83, 0.275), (0.70, 0.285), (0.68, 0.34), (0.64, 0.34), (0.66, 0.26)],
            [(0.47, 0.18), (0.90, 0.235)],  # sightline
        ],
    },
}

HAND_POSES: Dict[str, Dict[str, Any]] = {
    "hand_open": {
        "desc": "Relaxed open right hand (back view) with arched knuckles & 1+2+1 finger grouping",
        "palm": [(0.36, 0.80), (0.62, 0.82), (0.68, 0.52), (0.54, 0.45), (0.34, 0.50)],
        "wrist": [[(0.36, 0.80), (0.34, 0.95)], [(0.62, 0.82), (0.64, 0.95)]],
        "knuckle_arch": [(0.34, 0.50), (0.46, 0.46), (0.56, 0.45), (0.68, 0.52)],
        "thumb_pad": [(0.36, 0.80), (0.24, 0.68), (0.34, 0.50)],
        "fingers": [
            ([(0.29, 0.69), (0.19, 0.56), (0.15, 0.44)], 0.036),  # thumb
            ([(0.36, 0.49), (0.31, 0.33), (0.28, 0.22), (0.26, 0.14)], 0.030),  # index (separate)
            ([(0.47, 0.45), (0.46, 0.27), (0.46, 0.16), (0.46, 0.08)], 0.031),  # middle (paired)
            ([(0.57, 0.46), (0.59, 0.29), (0.60, 0.19), (0.61, 0.12)], 0.029),  # ring (paired)
            ([(0.68, 0.52), (0.75, 0.39), (0.79, 0.31), (0.82, 0.25)], 0.025),  # pinky (stepped low)
        ],
    },
    "hand_fist": {
        "desc": "Tight combat fist with stepped knuckle plane & thumb locked across fingers",
        "palm": [(0.34, 0.78), (0.66, 0.78), (0.74, 0.46), (0.50, 0.36), (0.26, 0.42)],
        "wrist": [[(0.34, 0.78), (0.33, 0.95)], [(0.66, 0.78), (0.67, 0.95)]],
        "knuckle_arch": [(0.27, 0.42), (0.42, 0.38), (0.58, 0.40), (0.73, 0.46)],
        "fingers": [
            ([(0.27, 0.42), (0.28, 0.56), (0.34, 0.62)], 0.044),  # index folded
            ([(0.43, 0.39), (0.44, 0.55), (0.48, 0.62)], 0.045),  # middle folded
            ([(0.58, 0.41), (0.58, 0.57), (0.60, 0.63)], 0.042),  # ring folded
            ([(0.72, 0.47), (0.70, 0.61), (0.68, 0.66)], 0.036),  # pinky folded
            ([(0.24, 0.66), (0.34, 0.58), (0.50, 0.57)], 0.044),  # thumb locking outside
        ],
    },
    "hand_pen_grip": {
        "desc": "Tripod writing/stylus grip with opposing thumb-index pinch and curled support fingers",
        "palm": [(0.66, 0.26), (0.88, 0.44), (0.74, 0.74), (0.46, 0.64), (0.48, 0.40)],
        "wrist": [[(0.66, 0.26), (0.82, 0.10)], [(0.88, 0.44), (0.96, 0.30)]],
        "props": [
            [(0.55, 0.14), (0.20, 0.86)],  # pen/stylus axis
        ],
        "fingers": [
            ([(0.49, 0.44), (0.35, 0.52), (0.31, 0.66)], 0.034),  # thumb pressing barrel
            ([(0.47, 0.42), (0.38, 0.46), (0.30, 0.58), (0.26, 0.70)], 0.029),  # index arching over
            ([(0.54, 0.52), (0.43, 0.64), (0.34, 0.73)], 0.029),  # middle cradling below
            ([(0.62, 0.61), (0.53, 0.74), (0.47, 0.80)], 0.026),  # ring tucked
            ([(0.70, 0.69), (0.62, 0.80), (0.58, 0.84)], 0.023),  # pinky tucked
        ],
    },
    "hand_cup_grip": {
        "desc": "Cylindrical cup/bottle grip with object axis guide and parallel wrapped fingers",
        "palm": [(0.66, 0.78), (0.86, 0.74), (0.84, 0.40), (0.62, 0.36)],
        "wrist": [[(0.66, 0.78), (0.70, 0.95)], [(0.86, 0.74), (0.92, 0.95)]],
        "props": [
            ellipse_pts(0.42, 0.22, 0.20, 0.06, n=20),
            [(0.22, 0.22), (0.24, 0.84)],
            [(0.62, 0.22), (0.60, 0.84)],
            ellipse_pts(0.42, 0.84, 0.18, 0.055, n=20),
        ],
        "fingers": [
            ([(0.64, 0.46), (0.52, 0.42), (0.40, 0.43)], 0.038),  # thumb front-upper
            ([(0.62, 0.36), (0.44, 0.32), (0.25, 0.36), (0.22, 0.42)], 0.032),  # index wrap
            ([(0.64, 0.48), (0.44, 0.46), (0.25, 0.50), (0.23, 0.56)], 0.033),  # middle wrap
            ([(0.65, 0.60), (0.45, 0.59), (0.26, 0.62), (0.24, 0.68)], 0.031),  # ring wrap
            ([(0.66, 0.71), (0.48, 0.71), (0.31, 0.74), (0.28, 0.78)], 0.027),  # pinky wrap
        ],
    },
}


def map_points(
    pts: List[Point2], box: Tuple[float, float, float, float], flip: bool
) -> List[Dict[str, float]]:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    out = []
    n = len(pts)
    for i, (nx, ny) in enumerate(pts):
        if flip:
            nx = 1.0 - nx
        t = i / max(1, n - 1)
        pr = 0.55 + 0.40 * math.sin(math.pi * t)
        out.append({
            "x": round(x0 + nx * bw, 1),
            "y": round(y0 + ny * bh, 1),
            "pressure": round(pr, 3),
        })
    return out


def to_sumi_commands(
    strokes: List[Tuple[str, List[Point2]]],
    layer: int,
    box: Tuple[float, float, float, float],
    canvas_h: int,
    flip: bool,
    color: str,
) -> Dict[str, Any]:
    base_sz = round(max(1.5, canvas_h * 0.0022), 2)
    brushes = {
        "primary": {
            "tool": "pencil", "size": base_sz, "color": color, "density": 0.75,
            "hardness": 0.85, "size_by_pressure": True, "min_size": 0.4,
        },
        "guide": {
            "tool": "pencil", "size": round(base_sz * 0.7, 2), "color": color, "density": 0.45,
            "hardness": 0.75, "size_by_pressure": True, "min_size": 0.4,
        },
        "accent": {
            "tool": "pencil", "size": round(base_sz * 1.15, 2), "color": "#c9463a", "density": 0.75,
            "hardness": 0.9, "size_by_pressure": True, "min_size": 0.4,
        },
    }
    commands = []
    for kind, pts in strokes:
        if len(pts) < 2:
            continue
        commands.append({
            "op": "stroke",
            "layer": layer,
            "brush": {"base": kind},
            "points": map_points(pts, box, flip),
        })
    return {"brushes": brushes, "commands": commands, "preview": "auto"}


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate parametric SAI pose/hand construction scaffolds for sumi MCP.")
    ap.add_argument("--list", action="store_true", help="List available figure and hand pose archetypes.")
    ap.add_argument("--pose", type=str, help="Pose archetype name.")
    ap.add_argument("--width", type=int, default=1200, help="Canvas width in pixels.")
    ap.add_argument("--height", type=int, default=1600, help="Canvas height in pixels.")
    ap.add_argument("--box", type=str, default=None, help="Placement box x0,y0,x1,y1 in canvas pixels.")
    ap.add_argument("--camera", choices=["eye", "high", "low"], default="eye", help="Camera elevation (figure poses).")
    ap.add_argument("--flip", action="store_true", help="Mirror horizontally (left/right hand or opposite facing).")
    ap.add_argument("--layer", type=int, default=2, help="Target sumi Sketch layer ID.")
    ap.add_argument("--color", type=str, default="#4a6fa5", help="Construction pencil hex color.")
    args = ap.parse_args()

    if args.list or not args.pose:
        print("Figure poses:")
        for k, v in FIGURE_POSES.items():
            print(f"  {k:22s} - {v['desc']}")
        print("\nHand poses:")
        for k, v in HAND_POSES.items():
            print(f"  {k:22s} - {v['desc']}")
        return

    if args.box:
        parts = [float(p) for p in args.box.split(",")]
        if len(parts) != 4:
            sys.exit("--box must have 4 comma-separated numbers: x0,y0,x1,y1")
        box = (parts[0], parts[1], parts[2], parts[3])
    else:
        # Keep square aspect fit centered with ~6% margin
        side = min(args.width, args.height) * 0.90
        if args.pose in FIGURE_POSES:
            bw, bh = side * 0.78, args.height * 0.90
            bw = min(bw, args.width * 0.90)
        else:
            bw = bh = side * 0.85
        cx, cy = args.width / 2.0, args.height / 2.0
        box = (cx - bw / 2.0, cy - bh / 2.0, cx + bw / 2.0, cy + bh / 2.0)

    if args.pose in FIGURE_POSES:
        aspect = (box[3] - box[1]) / max(1.0, (box[2] - box[0]))
        strokes = build_figure(FIGURE_POSES[args.pose], camera=args.camera, aspect=aspect)
    elif args.pose in HAND_POSES:
        strokes = build_hand(HAND_POSES[args.pose])
    else:
        sys.exit(f"Unknown pose '{args.pose}'. Run with --list to see options.")

    payload = to_sumi_commands(strokes, args.layer, box, args.height, args.flip, args.color)
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
