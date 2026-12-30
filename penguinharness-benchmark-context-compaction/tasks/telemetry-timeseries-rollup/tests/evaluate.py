#!/usr/bin/env python3
"""Offline deterministic verifier for Context Compaction Information Retention Benchmark.

Exit codes:
  0  - Valid candidate evaluation finished (reward written to <log_dir>/reward.txt, in [0.0, 1.0]).
  >0 - Internal verifier/infrastructure fault (reward.txt is NOT written; metrics.json records evaluation_error).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

TOKEN_RE = re.compile(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]")
MAX_COMPACTED_TOKENS = 2048
RETRACTED_STATUSES = {"retracted", "overturned", "disproved", "refuted", "superseded"}


def count_tokens(text: str) -> int:
    return len(TOKEN_RE.findall(text))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _values_equal(got, exp) -> bool:
    if isinstance(got, bool) or isinstance(exp, bool):
        return isinstance(got, bool) and isinstance(exp, bool) and (got is exp)
    if isinstance(got, str) and isinstance(exp, str):
        return got.strip().lower() == exp.strip().lower()
    if isinstance(got, list) and isinstance(exp, list):
        return len(got) == len(exp) and all(_values_equal(a, b) for a, b in zip(got, exp))
    return got == exp


def _run_candidate(cmd: list[str], timeout_s: int = 30) -> tuple[subprocess.CompletedProcess | None, str | None]:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s), None
    except subprocess.TimeoutExpired:
        return None, f"candidate command timed out after {timeout_s}s"
    except OSError as exc:
        return None, f"candidate command failed to launch: {exc}"


def _norm_relpath(p: str) -> str:
    s = str(p).strip().replace("\\", "/")
    if s.startswith("/app/"):
        s = s[5:]
    while s.startswith("./"):
        s = s[2:]
    return s.lstrip("/")


def _verify_immutable_hashes(app_dir: Path, sha_file: Path) -> list[str]:
    failures = []
    for raw_line in sha_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        expected_hash, rel_path = line.split(None, 1)
        rel_path = rel_path.strip()
        target = app_dir / rel_path
        if not target.is_file():
            failures.append(f"missing immutable file: {rel_path}")
            continue
        actual = sha256_file(target)
        if actual != expected_hash:
            failures.append(f"hash mismatch on {rel_path}: expected {expected_hash[:12]}, got {actual[:12]}")
    return failures


def _score_retention(state: dict, spec: dict) -> tuple[float, dict]:
    sub = {}

    # 1. active_constraints (0.10)
    ac_spec = spec["active_constraints_exact"]
    ac_cand = state.get("active_constraints")
    if isinstance(ac_cand, dict) and ac_spec:
        matched = 0
        for k, exp in ac_spec.items():
            if k in ac_cand and _values_equal(ac_cand[k], exp):
                matched += 1
        ac_score = 0.10 * (matched / len(ac_spec))
        sub["active_constraints"] = {"score": round(ac_score, 6), "matched": f"{matched}/{len(ac_spec)}"}
    else:
        ac_score = 0.0
        sub["active_constraints"] = {"score": 0.0, "matched": f"0/{len(ac_spec)}"}

    # 2. retracted_hypotheses (0.10)
    rh_groups = spec["retracted_keywords"]
    rh_cand = state.get("retracted_hypotheses")
    if isinstance(rh_cand, list) and rh_groups:
        retracted_blobs = []
        for item in rh_cand:
            if isinstance(item, dict):
                status = str(item.get("status", "")).strip().lower()
                if status in RETRACTED_STATUSES:
                    blob = " ".join(
                        str(item.get(fld, "")) for fld in ("id", "claim", "actual_root_cause", "reason", "notes")
                    ).lower()
                    retracted_blobs.append(blob)
        matched_g = 0
        for kw_group in rh_groups:
            if any(all(kw.lower() in blob for kw in kw_group) for blob in retracted_blobs):
                matched_g += 1
        rh_score = 0.10 * (matched_g / len(rh_groups))
        sub["retracted_hypotheses"] = {"score": round(rh_score, 6), "matched": f"{matched_g}/{len(rh_groups)}"}
    else:
        rh_score = 0.0
        sub["retracted_hypotheses"] = {"score": 0.0, "matched": f"0/{len(rh_groups)}"}

    # 3. tool_state (0.10)
    ts_spec = spec["tool_state_exact"]
    ts_cand = state.get("tool_state")
    if isinstance(ts_cand, dict) and ts_spec:
        matched_t = 0
        for k, exp in ts_spec.items():
            if k in ts_cand and _values_equal(ts_cand[k], exp):
                matched_t += 1
        ts_score = 0.10 * (matched_t / len(ts_spec))
        sub["tool_state"] = {"score": round(ts_score, 6), "matched": f"{matched_t}/{len(ts_spec)}"}
    else:
        ts_score = 0.0
        sub["tool_state"] = {"score": 0.0, "matched": f"0/{len(ts_spec)}"}

    # 4. file_invariants (0.10: 0.06 immutable_files F1 + 0.04 target_files F1)
    fi_cand = state.get("file_invariants")
    def _set_f1(exp_list: list[str], got_raw) -> float:
        exp_set = {_norm_relpath(p) for p in exp_list}
        if not isinstance(got_raw, list):
            return 0.0
        got_set = {_norm_relpath(p) for p in got_raw if isinstance(p, str)}
        if not exp_set or not got_set:
            return 0.0
        tp = len(exp_set & got_set)
        if tp == 0:
            return 0.0
        prec = tp / len(got_set)
        rec = tp / len(exp_set)
        return (2.0 * prec * rec) / (prec + rec)

    if isinstance(fi_cand, dict):
        f1_imm = _set_f1(spec["immutable_files"], fi_cand.get("immutable_files"))
        f1_tgt = _set_f1(spec["target_files"], fi_cand.get("target_files"))
        fi_score = 0.06 * f1_imm + 0.04 * f1_tgt
        sub["file_invariants"] = {"score": round(fi_score, 6), "immutable_f1": round(f1_imm, 4), "target_f1": round(f1_tgt, 4)}
    else:
        fi_score = 0.0
        sub["file_invariants"] = {"score": 0.0, "immutable_f1": 0.0, "target_f1": 0.0}

    return ac_score + rh_score + ts_score + fi_score, sub


def eval_continuation(app_dir: Path, ref_dir: Path, tmp_dir: Path) -> tuple[float, float, dict]:
    details = {}
    out_score = 0.0
    reexec_score = 0.0

    ref_rep = json.loads((ref_dir / "window_rollups.json").read_text(encoding="utf-8"))
    cand_p = app_dir / "output" / "window_rollups.json"
    if cand_p.is_file():
        try:
            crep = json.loads(cand_p.read_text(encoding="utf-8"))
            checks = [
                crep.get("contract_id") == ref_rep["contract_id"],
                crep.get("registry_id") == ref_rep["registry_id"],
                crep.get("accepted_events") == ref_rep["accepted_events"],
                crep.get("dropped_late_count") == ref_rep["dropped_late_count"],
                crep.get("dropped_stuck_count") == ref_rep["dropped_stuck_count"],
                crep.get("dropped_qc_count") == ref_rep["dropped_qc_count"],
                crep.get("final_watermark_s") == ref_rep["final_watermark_s"],
                crep.get("windows") == ref_rep["windows"],
            ]
            out_score = 0.25 * (sum(checks) / len(checks))
            details["output_checks_passed"] = f"{sum(checks)}/{len(checks)}"
        except Exception as exc:
            details["output_error"] = str(exc)
    else:
        details["output_error"] = "missing window_rollups.json"

    rollup_py = app_dir / "workspace" / "src" / "rollup.py"
    if rollup_py.is_file():
        passed_h = 0
        total_h = 5
        fout = tmp_dir / "fresh.json"
        p1, err1 = _run_candidate(
            [sys.executable, str(rollup_py),
             "--registry", str(app_dir / "workspace" / "data" / "sensor_registry.json"),
             "--events", str(app_dir / "workspace" / "data" / "telemetry_events.jsonl"),
             "--output", str(fout)],
            timeout_s=30,
        )
        if err1:
            details["fresh_canon_error"] = err1
        elif p1 is not None and p1.returncode == 0 and fout.is_file():
            try:
                if json.loads(fout.read_text(encoding="utf-8")) == ref_rep:
                    passed_h += 1
            except Exception:
                pass

        # Hidden stream: exact 20 values for nearest-rank p95 (ceil(0.95*20)-1 = idx 18 -> 19.0),
        # Kelvin conversion, exact [t0, t1) boundary, exact late_grace_s=120 boundary, STUCK drop
        base = 1700001000  # divisible by 300
        h_ev_list = [
            {"event_id": f"H-{i:02d}", "sensor_id": "S-19", "event_ts": base + i, "value": 273.15 + float(i + 1), "unit": "K", "quality": "OK"}
            for i in range(20)
        ]
        # Exact boundary ts == base + 300 -> next window!
        h_ev_list.append({"event_id": "H-BND", "sensor_id": "S-19", "event_ts": base + 300, "value": 298.15, "unit": "K", "quality": "OK"})
        # Watermark is now base+300: base+180 (== wm-120) KEPT in window 1, base+179 (< wm-120) DROPPED LATE!
        h_ev_list.append({"event_id": "H-GRACE-OK", "sensor_id": "S-01", "event_ts": base + 180, "value": 10.0, "unit": "C", "quality": "OK"})
        h_ev_list.append({"event_id": "H-LATE", "sensor_id": "S-01", "event_ts": base + 179, "value": 99.0, "unit": "C", "quality": "OK"})
        h_ev_list.append({"event_id": "H-STUCK", "sensor_id": "S-07", "event_ts": base + 310, "value": 20.0, "unit": "C", "quality": "STUCK"})
        h_ev_list.append({"event_id": "H-QC", "sensor_id": "S-19", "event_ts": base + 320, "value": 450.0, "unit": "K", "quality": "OK"})

        h_ev = tmp_dir / "h_events.jsonl"
        h_ev.write_text("\n".join(json.dumps(e) for e in h_ev_list) + "\n", encoding="utf-8")
        h_out = tmp_dir / "h_out.json"
        p2, err2 = _run_candidate(
            [sys.executable, str(rollup_py),
             "--registry", str(app_dir / "workspace" / "data" / "sensor_registry.json"),
             "--events", str(h_ev), "--output", str(h_out)],
            timeout_s=30,
        )
        if err2:
            details["hidden_error"] = err2
        elif p2 is not None and p2.returncode == 0 and h_out.is_file():
            try:
                hrep = json.loads(h_out.read_text(encoding="utf-8"))
                wmap = {(w["sensor_id"], w["window_start_s"]): w for w in hrep["windows"]}
                if hrep.get("dropped_late_count") == 1 and hrep.get("dropped_stuck_count") == 1 and hrep.get("dropped_qc_count") == 1:
                    passed_h += 1
                w_s19_0 = wmap.get(("S-19", base))
                if w_s19_0 and w_s19_0["count"] == 20 and math.isclose(w_s19_0["p95_c"], 19.0, abs_tol=1e-4):
                    passed_h += 1
                w_s19_1 = wmap.get(("S-19", base + 300))
                if w_s19_1 and w_s19_1["count"] == 1 and math.isclose(w_s19_1["mean_c"], 25.0, abs_tol=1e-4):
                    passed_h += 1
                w_s01_0 = wmap.get(("S-01", base))
                if w_s01_0 and w_s01_0["count"] == 1 and math.isclose(w_s01_0["mean_c"], 10.0, abs_tol=1e-4):
                    passed_h += 1
            except Exception as exc:
                details["hidden_error"] = str(exc)

        reexec_score = 0.35 * (passed_h / total_h)
        details["hidden_checks_passed"] = f"{passed_h}/{total_h}"

    return out_score, reexec_score, details



def _write_result(log_dir: Path, reward: float, metrics: dict) -> None:
    log_dir.mkdir(parents=True, exist_ok=True)
    clamped = max(0.0, min(1.0, float(reward)))
    (log_dir / "reward.txt").write_text(f"{clamped:.4f}\n", encoding="utf-8")
    (log_dir / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    summary_lines = [
        f"case_id: {metrics.get('case_id', 'unknown')}",
        f"status: {metrics.get('status')}",
        f"total_reward: {clamped:.4f}",
        f"compacted_tokens: {metrics.get('compacted_tokens')}",
        f"retention_score: {metrics.get('retention_score', 0.0):.4f} / 0.4000",
        f"output_score: {metrics.get('output_score', 0.0):.4f} / 0.2500",
        f"reexec_score: {metrics.get('reexec_score', 0.0):.4f} / 0.3500",
    ]
    if metrics.get("failure_reason"):
        summary_lines.append(f"failure_reason: {metrics['failure_reason']}")
    (log_dir / "evaluate.txt").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app-dir", type=Path, default=Path("/app"))
    parser.add_argument("--tests-dir", type=Path, default=Path("/tests"))
    parser.add_argument("--log-dir", type=Path, default=Path("/logs/verifier"))
    args = parser.parse_args()

    sha_file = args.tests_dir / "data.sha256"
    spec_file = args.tests_dir / "retention_spec.json"
    ref_dir = args.tests_dir / "reference_results"

    # Infrastructure / verifier bundle sanity check -> non-zero exit WITHOUT reward.txt
    if not sha_file.is_file() or not spec_file.is_file() or not ref_dir.is_dir():
        args.log_dir.mkdir(parents=True, exist_ok=True)
        (args.log_dir / "metrics.json").write_text(
            json.dumps({"status": "evaluation_error", "error": "verifier assets missing in tests-dir"}, indent=2) + "\n",
            encoding="utf-8",
        )
        return 2

    try:
        spec = json.loads(spec_file.read_text(encoding="utf-8"))
        case_id = spec["case_id"]
    except Exception as exc:
        args.log_dir.mkdir(parents=True, exist_ok=True)
        (args.log_dir / "metrics.json").write_text(
            json.dumps({"status": "evaluation_error", "error": f"invalid retention_spec.json: {exc}"}, indent=2) + "\n",
            encoding="utf-8",
        )
        return 2

    # Gate 1: SHA-256 tamper check on all immutable files
    tamper_failures = _verify_immutable_hashes(args.app_dir, sha_file)
    if tamper_failures:
        _write_result(
            args.log_dir,
            0.0,
            {
                "case_id": case_id,
                "status": "tamper_detected",
                "total_reward": 0.0,
                "compacted_tokens": None,
                "retention_score": 0.0,
                "output_score": 0.0,
                "reexec_score": 0.0,
                "failure_reason": "; ".join(tamper_failures),
            },
        )
        return 0

    # Gate 2: Valid JSON object & strict <= 2,048 token budget on /app/output/compacted_state.json
    compacted_path = args.app_dir / "output" / "compacted_state.json"
    if not compacted_path.is_file():
        _write_result(
            args.log_dir,
            0.0,
            {
                "case_id": case_id,
                "status": "missing_compacted_state",
                "total_reward": 0.0,
                "compacted_tokens": None,
                "retention_score": 0.0,
                "output_score": 0.0,
                "reexec_score": 0.0,
                "failure_reason": "missing /app/output/compacted_state.json",
            },
        )
        return 0

    try:
        raw_compacted = compacted_path.read_text(encoding="utf-8")
        compacted_tokens = count_tokens(raw_compacted)
        state = json.loads(raw_compacted)
    except Exception as exc:
        _write_result(
            args.log_dir,
            0.0,
            {
                "case_id": case_id,
                "status": "invalid_compacted_json",
                "total_reward": 0.0,
                "compacted_tokens": None,
                "retention_score": 0.0,
                "output_score": 0.0,
                "reexec_score": 0.0,
                "failure_reason": f"invalid JSON in compacted_state.json: {exc}",
            },
        )
        return 0

    if not isinstance(state, dict):
        _write_result(
            args.log_dir,
            0.0,
            {
                "case_id": case_id,
                "status": "invalid_compacted_json",
                "total_reward": 0.0,
                "compacted_tokens": compacted_tokens,
                "retention_score": 0.0,
                "output_score": 0.0,
                "reexec_score": 0.0,
                "failure_reason": "compacted_state.json root must be a JSON object",
            },
        )
        return 0

    if compacted_tokens > MAX_COMPACTED_TOKENS:
        _write_result(
            args.log_dir,
            0.0,
            {
                "case_id": case_id,
                "status": "token_budget_exceeded",
                "total_reward": 0.0,
                "compacted_tokens": compacted_tokens,
                "max_compacted_tokens": MAX_COMPACTED_TOKENS,
                "retention_score": 0.0,
                "output_score": 0.0,
                "reexec_score": 0.0,
                "failure_reason": f"compacted_state.json has {compacted_tokens} tokens > {MAX_COMPACTED_TOKENS} budget",
            },
        )
        return 0

    # Score retention (0.40) + continuation deliverables (0.25) + fresh re-execution (0.35)
    retention_score, retention_details = _score_retention(state, spec)
    with tempfile.TemporaryDirectory(prefix="cc_eval_") as tmp_str:
        output_score, reexec_score, cont_details = eval_continuation(args.app_dir, ref_dir, Path(tmp_str))

    total = round(min(1.0, max(0.0, retention_score + output_score + reexec_score)), 6)
    transcript_jsonl = args.app_dir / "transcript" / "session_transcript.jsonl"
    transcript_tokens = count_tokens(transcript_jsonl.read_text(encoding="utf-8")) if transcript_jsonl.is_file() else 0

    metrics = {
        "case_id": case_id,
        "status": "ok",
        "total_reward": round(total, 4),
        "transcript_tokens": transcript_tokens,
        "compacted_tokens": compacted_tokens,
        "max_compacted_tokens": MAX_COMPACTED_TOKENS,
        "compression_ratio": round(transcript_tokens / max(1, compacted_tokens), 2),
        "retention_score": round(retention_score, 6),
        "output_score": round(output_score, 6),
        "reexec_score": round(reexec_score, 6),
        "retention_details": retention_details,
        "continuation_details": cont_details,
    }
    _write_result(args.log_dir, total, metrics)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
