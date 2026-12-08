import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agreement import compare_boxes, compare_poses, iou, required_iou, summarize  # noqa: E402


def box(bbox, label="person", occluded=False, **attrs):
    base = {"seat": "S3", "age": "adult", "belt": "unknown", "can_review": "false"} if label == "person" else {"seat": "S3"}
    base.update(attrs)
    return {"label": label, "bbox": bbox, "occluded": occluded, "attributes": base}


def skeleton(seat, shift=0.0, state="visible"):
    points = [{"id": i, "x": 100.0 + i + shift, "y": 200.0 + i, "state": state} for i in range(1, 18)]
    return {"label": "person", "points": points, "attributes": {"seat": seat}}


def test_iou_identical_and_disjoint():
    assert iou([0, 0, 10, 10], [0, 0, 10, 10]) == 1.0
    assert iou([0, 0, 10, 10], [20, 20, 30, 30]) == 0.0


def test_required_iou_follows_short_side():
    assert required_iou([0, 0, 10, 100]) is None
    assert required_iou([0, 0, 30, 100]) == 0.70
    assert required_iou([0, 0, 60, 100]) == 0.85


def test_match_reports_attribute_and_occluded_diffs():
    a = [box([0, 0, 100, 200], age="child", can_review="true")]
    b = [box([2, 0, 100, 200], occluded=True)]
    result = compare_boxes(a, b)
    match = result["matches"][0]
    assert match["iou_ok"]
    assert set(match["diffs"]) == {"age", "can_review", "occluded"}
    summary = summarize({"img": result}, pose=False)
    assert summary["attribute_disagreements"] == 2
    assert summary["occluded_disagreements"] == 1


def test_low_iou_pair_flagged_and_unmatched_counted():
    a = [box([0, 0, 100, 200]), box([300, 300, 400, 400], label="item")]
    b = [box([0, 30, 100, 230])]
    result = compare_boxes(a, b)
    assert result["matches"][0]["iou_ok"] is False
    assert result["only_a"] == ["item"]
    assert summarize({"img": result}, pose=False)["unmatched"] == 1


def test_cross_class_pair_is_one_unit():
    result = compare_boxes([box([0, 0, 100, 100], label="item")], [box([0, 0, 100, 100])])
    assert result["matches"][0]["diffs"]["label"] == ["item", "person"]
    assert not result["only_a"] and not result["only_b"]


def test_pose_far_points_and_missing_seat():
    a = [skeleton("S3"), skeleton("S5")]
    b = [skeleton("S3", shift=30.0)]
    result = compare_poses(a, b)
    assert result["seats_only_a"] == ["S5"]
    sk = result["skeletons"][0]
    assert sk["far_points"] == list(range(1, 18))
    assert sk["mean_px"] == 30.0


def test_pose_outside_points_skip_distance():
    a = [skeleton("S3", state="outside")]
    b = [skeleton("S3", shift=50.0)]
    sk = compare_poses(a, b)["skeletons"][0]
    assert sk["mean_px"] is None
    assert sk["state_diff"] == list(range(1, 18))
