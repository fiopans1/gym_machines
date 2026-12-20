# -*- coding: utf-8 -*-
"""Anthropometric / biomechanical validation of the LR-60 (final geometry)."""
import math, json, os
import numpy as np

ALPHA = math.radians(60.0)
U = np.array([math.cos(ALPHA), math.sin(ALPHA)])
MV = np.array([math.sin(ALPHA), -math.cos(ALPHA)])
# pad front-face centre at the nominal setting (0 mm): world (X, Z) in mm
PAD0 = np.array([475.0, 1138.65])
TAU = math.radians(49.0)                  # pad normal angle from +X
N = np.array([math.cos(TAU), math.sin(TAU)])   # points to user/up
T = np.array([-math.sin(TAU), math.cos(TAU)])  # torso up axis (up/back)
# carriage handle references at rest and top stroke (rail coordinates s, m in mm)
S_W_REST, M_W = 570.0, -185.0
STROKE = 360.0
HANDLE_BOT = S_W_REST * U + M_W * MV
HANDLE_TOP = (S_W_REST + STROKE) * U + M_W * MV
PAD_SHIFTS = list(range(-120, 41, 20))    # 9 positions

def solve_ideal(H):
    hm = H / 100.0
    sc = hm / 1.75
    torso_len = 0.29 * hm          # hip -> shoulder joint (m)
    arm_len = 0.365 * hm           # shoulder joint -> grip centre (m)
    reach = arm_len + 0.03         # + 30 mm scapular protraction
    shoulder0 = PAD0 + (0.11 * sc) * T * 1000.0 + (0.035 * sc) * N * 1000.0
    def dist(d):
        S = shoulder0 + d * U
        return np.linalg.norm(HANDLE_BOT - S) - reach * 1000.0
    lo, hi = -300.0, 300.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if dist(lo) * dist(mid) <= 0:
            hi = mid
        else:
            lo = mid
    d = 0.5 * (lo + hi)
    return d, torso_len, arm_len, reach * 1000.0, shoulder0

def evaluate(H, shift):
    d_ideal, torso_len, arm_len, reach, shoulder0 = solve_ideal(H)
    S = shoulder0 + shift * U
    hip = S - torso_len * 1000.0 * T
    db = np.linalg.norm(HANDLE_BOT - S)
    dt = np.linalg.norm(HANDLE_TOP - S)
    # angle between the extended arm and the rail direction (0 = perfect collinearity)
    arm_vec = (HANDLE_BOT - S) / db
    ang = math.degrees(math.acos(np.clip(arm_vec @ (-U), -1.0, 1.0)))
    # shoulder / hip heights above floor
    return dict(H=H, ideal_shift_mm=d_ideal, chosen_shift_mm=shift,
                reach_limit_mm=reach, arm_len_mm=arm_len * 1000.0,
                bottom_dist_mm=db, bottom_reach_pct=100.0 * db / reach,
                top_dist_mm=dt, arm_path_angle_deg=ang,
                shoulder_x=S[0], shoulder_z=S[1], hip_x=hip[0], hip_z=hip[1])

rows = []
for H in range(150, 201, 5):
    d_ideal, *_ = solve_ideal(H)
    # choose nearest available setting; tie-break toward lower (more stretch)
    shift = min(PAD_SHIFTS, key=lambda d: (abs(d - d_ideal), d))
    rows.append(evaluate(H, shift))

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ergonomia_resultados.json")
    print(" H(cm)  ideal mm  chosen mm  bottom(mm)  reach(%)  top(mm)  arm-rail angle  shoulderZ  hipZ")
    for r in rows:
        print(f" {r['H']:4d}   {r['ideal_shift_mm']:+7.1f}   {r['chosen_shift_mm']:+6d}    {r['bottom_dist_mm']:6.1f}    {r['bottom_reach_pct']:5.1f}%   {r['top_dist_mm']:5.1f}      {r['arm_path_angle_deg']:4.1f}°       {r['shoulder_z']:6.0f}  {r['hip_z']:6.0f}")
    # additional positions for the 175 cm reference
    ref = evaluate(175, -40)
    print("\nReferencia 175 cm con ajuste -40 mm:", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in ref.items()})
    json.dump(dict(rows=rows, pad_shifts=PAD_SHIFTS, reference_175_minus40=ref), open(out, "w"), indent=1)
    print("guardado:", out)
