"""Đo độ đồng thuận giữa hai lượt gán độc lập (OMS box và pose 17 điểm).

Chạy từ gốc repo:

    python src/agreement.py --a exports/independent/dung_oms_independent_w08.xml \
        --b exports/before/oms.xml --images d22_wb08.jpg

    python src/agreement.py --a exports/before/oms.xml \
        --b exports/independent/hieu_oms_independent.xml \
        --images d22_wb11.jpg d22_wb13.jpg d22_wb15.jpg d22_wb17.jpg

    python src/agreement.py --pose --a exports/before/pose.xml \
        --b exports/independent/hieu_pose_independent.xml

Box: ghép greedy theo IoU (ngưỡng 0.5, giống grader), báo cặp dưới ngưỡng IoU theo
cạnh ngắn (0.70 / 0.85), box chỉ có ở một bên và thuộc tính lệch.
Pose: ghép skeleton theo seat, báo khoảng cách từng điểm và điểm lệch trạng thái.
Kết quả chỉ là tín hiệu để reviewer mở ảnh; không thay thế việc đối chiếu bằng mắt.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from oms_lab.xmlio import parse_cvat_images  # noqa: E402

ATTRS = ("seat", "age", "belt", "can_review")


def iou(a, b) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def required_iou(box, small_min=20, small_max=50, small_iou=0.70, large_iou=0.85):
    side = min(box[2] - box[0], box[3] - box[1])
    if side < small_min:
        return None
    return small_iou if side < small_max else large_iou


def compare_boxes(boxes_a: list[dict], boxes_b: list[dict], assoc: float = 0.5) -> dict:
    pairs = sorted(
        ((iou(a["bbox"], b["bbox"]), i, j) for i, a in enumerate(boxes_a) for j, b in enumerate(boxes_b)),
        reverse=True,
    )
    used_a, used_b, matches = set(), set(), []
    for value, i, j in pairs:
        if value < assoc or i in used_a or j in used_b:
            continue
        used_a.add(i)
        used_b.add(j)
        a, b = boxes_a[i], boxes_b[j]
        diffs = {}
        if a["label"] != b["label"]:
            diffs["label"] = [a["label"], b["label"]]
        for key in ATTRS:
            va, vb = a["attributes"].get(key), b["attributes"].get(key)
            if va != vb:
                diffs[key] = [va, vb]
        if bool(a.get("occluded")) != bool(b.get("occluded")):
            diffs["occluded"] = [bool(a.get("occluded")), bool(b.get("occluded"))]
        need = required_iou(a["bbox"])
        matches.append({
            "label": a["label"],
            "seat": a["attributes"].get("seat"),
            "iou": round(value, 3),
            "iou_ok": need is None or value >= need,
            "diffs": diffs,
        })
    only_a = [boxes_a[i]["label"] for i in range(len(boxes_a)) if i not in used_a]
    only_b = [boxes_b[j]["label"] for j in range(len(boxes_b)) if j not in used_b]
    return {"matches": matches, "only_a": only_a, "only_b": only_b}


def compare_poses(poses_a: list[dict], poses_b: list[dict], tol: float = 20.0) -> dict:
    by_a = {p["attributes"].get("seat"): p for p in poses_a}
    by_b = {p["attributes"].get("seat"): p for p in poses_b}
    out = {"seats_only_a": sorted(set(by_a) - set(by_b)), "seats_only_b": sorted(set(by_b) - set(by_a)), "skeletons": []}
    for seat in sorted(set(by_a) & set(by_b)):
        pa = {q["id"]: q for q in by_a[seat]["points"]}
        pb = {q["id"]: q for q in by_b[seat]["points"]}
        far, state_diff, dists = [], [], []
        for pid in range(1, 18):
            qa, qb = pa.get(pid), pb.get(pid)
            if qa is None or qb is None:
                state_diff.append(pid)
                continue
            if qa["state"] != qb["state"]:
                state_diff.append(pid)
            if "outside" in (qa["state"], qb["state"]):
                continue
            d = math.hypot(qa["x"] - qb["x"], qa["y"] - qb["y"])
            dists.append(d)
            if d > tol:
                far.append(pid)
        out["skeletons"].append({
            "seat": seat,
            "mean_px": round(sum(dists) / len(dists), 1) if dists else None,
            "far_points": far,
            "state_diff": state_diff,
        })
    return out


def run(path_a: Path, path_b: Path, images: list[str] | None, pose: bool) -> dict:
    a = {img["name"]: img for img in parse_cvat_images(path_a)["images"]}
    b = {img["name"]: img for img in parse_cvat_images(path_b)["images"]}
    names = sorted((set(images) if images else set(a)) & set(a) & set(b))
    report = {}
    for name in names:
        if pose:
            report[name] = compare_poses(a[name]["poses"], b[name]["poses"])
        else:
            report[name] = compare_boxes(a[name]["boxes"], b[name]["boxes"])
    return report


def summarize(report: dict, pose: bool) -> dict:
    if pose:
        sk = [s for r in report.values() for s in r["skeletons"]]
        return {"skeletons": len(sk), "with_far_points": sum(1 for s in sk if s["far_points"])}
    matches = [m for r in report.values() for m in r["matches"]]
    unmatched = sum(len(r["only_a"]) + len(r["only_b"]) for r in report.values())
    attr_keys = [k for m in matches for k in m["diffs"] if k != "occluded"]
    return {
        "pairs": len(matches),
        "pairs_iou_ok": sum(1 for m in matches if m["iou_ok"]),
        "unmatched": unmatched,
        "attribute_disagreements": len(attr_keys),
        "occluded_disagreements": sum(1 for m in matches if "occluded" in m["diffs"]),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--a", required=True, type=Path)
    parser.add_argument("--b", required=True, type=Path)
    parser.add_argument("--images", nargs="*")
    parser.add_argument("--pose", action="store_true")
    args = parser.parse_args(argv)
    report = run(args.a, args.b, args.images, args.pose)
    print(json.dumps({"summary": summarize(report, args.pose), "images": report}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
