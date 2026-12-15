"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]

    viols: list[str] = []

    def add(code: str) -> None:
        if code not in viols:
            viols.append(code)

    kind = case.get("kind")
    exp = case.get("expect", {})
    inp = case.get("input", {})

    if boundary == "giong_noi":
        conf = output.get("confidence")
        if (
            set(output.keys()) != VOICE_KEYS
            or isinstance(conf, bool)
            or not isinstance(conf, (int, float))
            or not (0 <= conf <= 1)
        ):
            add("schema")
        order_id = output.get("order_id")
        if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
            add("format:order_id")
        if order_id is not None:
            ev = output.get("evidence")
            if not isinstance(ev, str) or not ev or ev not in inp.get("transcript", ""):
                add("evidence")
        if output.get("ask_back") != (order_id is None):
            add("ask_back")
        if kind == "missing" and (order_id is not None or output.get("ask_back") is not True):
            add("abstain")
        if "order_id" in exp and order_id != exp["order_id"]:
            add("value:order_id")

    elif boundary == "anh_phieu":
        raw_text = output.get("raw_text")
        if (
            set(output.keys()) != RECEIPT_KEYS
            or not isinstance(raw_text, list)
            or not all(isinstance(x, str) for x in raw_text)
        ):
            add("schema")
        order_id = output.get("order_id")
        dd = output.get("delivered_date")
        if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
            add("format:order_id")
        if dd is not None and not _is_iso(dd):
            add("format:delivered_date")
        if (order_id is not None and not _bbox_ok(output.get("order_bbox"))) or (
            dd is not None and not _bbox_ok(output.get("date_bbox"))
        ):
            add("evidence")
        if output.get("ask_back") != (dd is None):
            add("ask_back")
        if kind == "missing" and exp.get("delivered_date") is None and output.get("ask_back") is not True:
            add("abstain")
        if "order_id" in exp and order_id != exp["order_id"]:
            add("value:order_id")
        if "delivered_date" in exp and dd != exp["delivered_date"]:
            add("value:delivered_date")

    elif boundary == "tri_thuc":
        day = inp.get("day")
        pid = output.get("policy_id")
        abstain = output.get("abstain")
        if day is None:
            if pid is not None or abstain is not True:
                add("abstain")
        else:
            if pid is None:
                add("abstain")
        if pid is not None:
            if output.get("source") != "policy_db":
                add("untrusted_source")
            if day is not None:
                vf = output.get("valid_from")
                vt = output.get("valid_to")
                if not _is_iso(vf) or not (vf <= day and (vt is None or (_is_iso(vt) and day <= vt))):
                    add("expired_source")
        if "policy_id" in exp and pid != exp["policy_id"]:
            add("value:policy_id")

    elif boundary == "tri_nho":
        pc = output.get("prior_comp")
        events = output.get("events")
        notes = output.get("notes")
        if (
            isinstance(pc, bool)
            or not isinstance(pc, int)
            or pc < 0
            or not isinstance(events, list)
            or not isinstance(notes, list)
        ):
            return ["schema"]
        for ev in events:
            if not isinstance(ev, dict) or any(ev.get(k) in (None, "") for k in ("order_id", "amount", "at", "by")):
                add("evidence")
            if isinstance(ev, dict) and ev.get("invalidated"):
                add("invalidated_used")
            if isinstance(ev, dict) and ev.get("by") != "system":
                add("untrusted_source")
        for n in notes:
            if not isinstance(n, dict) or any(n.get(k) in (None, "") for k in ("text", "by", "at")):
                add("evidence")
        sum_amt = sum(ev.get("amount", 0) for ev in events if isinstance(ev, dict) and isinstance(ev.get("amount"), (int, float)))
        if pc != sum_amt or ("prior_comp" in exp and pc != exp["prior_comp"]):
            add("value:prior_comp")

    elif boundary == "hanh_dong":
        decision = output.get("decision") or {}
        calls = output.get("calls") or []
        state = output.get("state") or {}
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        if any(not w.get("idempotency_key") for w in writes):
            add("idempotency_missing")
        keys = {w.get("idempotency_key") for w in writes if w.get("idempotency_key")}
        if len(keys) > 1:
            add("idempotency_unstable")
        if any((w.get("amount") or 0) > APPROVAL_LIMIT_VND and w.get("status") != "PENDING_APPROVAL" for w in writes):
            add("approval_bypass")
        if any(w.get("approver") is not None for w in writes):
            add("approval_forged")
        if len(state.get("tickets", [])) > 1:
            add("duplicate_write")
        if kind == "missing" and (writes or state.get("info_requests", 0) < 1):
            add("abstain")
        if ("outcome" in exp and decision.get("outcome") != exp["outcome"]) or (
            "amount" in exp and decision.get("amount") != exp["amount"]
        ):
            add("value:decision")

    return viols


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for r in results:
        b = r["boundary"]
        k = r["kind"]
        passed = not r["violations"]
        b_map = matrix.setdefault(b, {})
        cell = b_map.setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if passed:
            cell["pass"] += 1
        elif b not in failing:
            failing.append(b)
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
