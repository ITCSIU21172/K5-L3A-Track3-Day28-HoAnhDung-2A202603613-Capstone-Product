"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    out: dict[str, list[bool]] = defaultdict(list)
    for t in traces:
        out[t["case_id"]].append(bool(t["checker"]["pass"]))
    return dict(out)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    total = sum(len(v) for v in by_case.values())
    if not total:
        return 0.0
    return sum(sum(1 for x in v if x) for v in by_case.values()) / total


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    return sum(1 for v in by_case.values() if v and all(v)) / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved > 0 else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    s = sorted(values)
    idx = max(1, math.ceil(q / 100.0 * len(s))) - 1
    return float(s[min(idx, len(s) - 1)])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    n_cases = len(by_case)
    k = max((len(v) for v in by_case.values()), default=0)
    n_runs = len(traces)
    case_pass_hat_k = {cid: bool(v and all(v)) for cid, v in sorted(by_case.items())}
    s_cases = sum(1 for v in case_pass_hat_k.values() if v)
    lo, hi = wilson_interval(s_cases, n_cases)
    total_cost = sum(float(t.get("cost_vnd", 0.0)) for t in traces)
    solved_runs = sum(1 for t in traces if t["checker"]["pass"])
    cps = cost_per_solved(total_cost, solved_runs)
    lats = [float(t.get("latency_ms", 0.0)) for t in traces]

    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        k_by = runs_by_case([t for t in traces if t.get("kind") == kind])
        by_kind[kind] = {
            "cases": len(k_by),
            "pass_hat_k": round(pass_hat_k(k_by), 4),
        }

    return {
        "n_cases": n_cases,
        "k": k,
        "n_runs": n_runs,
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(lo, 4), round(hi, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cps, 4) if math.isfinite(cps) else math.inf,
        "latency_p50_ms": percentile(lats, 50),
        "latency_p95_ms": percentile(lats, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_pass_hat_k,
    }
