"""Section 15.7 & 15.8: Strict Blind Review Auditor & Verdict Calculator.
Independently parses raw reviewer JSON, checks ordinary-3D control calibration, recalculates means
and pass/fail strictly per Section 15.5 thresholds, checks regressions against best/, and writes verdict.json.
"""
import os
import re
import sys
import json
import argparse


def extract_json(raw_text: str):
    """Attempt strict JSON parse (stripping optional markdown code fences only if cleanly wrapped)."""
    s = raw_text.strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    return json.loads(s)


def evaluate_review(rev_dir: str, best_scores_path: str = None):
    raw_path = os.path.join(rev_dir, "raw_response.txt")
    map_path = os.path.join(rev_dir, "mapping.json")
    verdict_path = os.path.join(rev_dir, "verdict.json")

    with open(raw_path, "r") as f:
        raw_text = f.read()
    with open(map_path, "r") as f:
        mapping = json.load(f)

    best_scores = {}
    if best_scores_path and os.path.exists(best_scores_path):
        with open(best_scores_path, "r") as f:
            best_scores = json.load(f)

    verdict = {
        "review_id": mapping["review_id"],
        "round_name": mapping["round_name"],
        "void": False,
        "void_reason": None,
        "control_check": None,
        "images": {},
        "pairs": {},
        "any_regression": False,
        "all_passed": False,
        "decision": "PENDING",
    }

    try:
        parsed = extract_json(raw_text)
    except Exception as e:
        verdict["void"] = True
        verdict["void_reason"] = f"Invalid JSON response: {e}"
        verdict["decision"] = "VOID_RETRY"
        with open(verdict_path, "w") as f:
            json.dump(verdict, f, indent=2, ensure_ascii=False)
        return verdict

    img_map = mapping["images"]
    pair_map = mapping["pairs"]

    # 1. Inspect every scored image & check control calibration FIRST
    all_non_ctrl_pass = True
    for entry in parsed.get("images", []):
        iid = entry.get("id")
        if iid not in img_map:
            continue
        meta = img_map[iid]
        true_lbl = meta["true"]
        is_ctrl = meta["is_control"]
        scores = entry.get("scores", {})
        hard_fail = [h for h in entry.get("hard_fail", []) if str(h).strip()]
        rev_pass = bool(entry.get("pass", False))

        # Collect numeric applicable scores
        num_scores = {}
        for k in ("A", "B", "C", "D", "E", "F", "G"):
            v = scores.get(k)
            if isinstance(v, (int, float)):
                num_scores[k] = float(v)

        calc_mean = sum(num_scores.values()) / max(len(num_scores), 1)
        min_score = min(num_scores.values()) if num_scores else 0.0

        is_turnaround = ("turnaround" in true_lbl)
        is_strip = ("strip_" in true_lbl)

        # Strict Section 15.5 pass rules:
        if is_turnaround:
            calc_pass = (len(hard_fail) == 0) and (num_scores.get("A", 0.0) >= 7.0)
        elif is_strip:
            calc_pass = (
                (len(hard_fail) == 0)
                and (min_score >= 8.0)
                and (num_scores.get("G", 0.0) >= 8.0)
                and (calc_mean >= 8.5)
            )
        else:
            calc_pass = (len(hard_fail) == 0) and (min_score >= 8.0) and (calc_mean >= 8.5)

        # Take the STRICTER of reviewer boolean vs recalculated boolean (Section 15.7 #2!)
        strict_pass = bool(calc_pass and rev_pass)

        rec = {
            "id": iid,
            "true": true_lbl,
            "is_control": is_ctrl,
            "hard_fail": hard_fail,
            "scores": scores,
            "calc_mean": round(calc_mean, 3),
            "reviewer_mean": entry.get("mean"),
            "min_score": min_score,
            "reviewer_pass": rev_pass,
            "calc_pass": calc_pass,
            "strict_pass": strict_pass,
            "worst_problem": entry.get("worst_problem", ""),
            "fix_direction": entry.get("fix_direction", ""),
        }
        verdict["images"][true_lbl] = rec

        if is_ctrl:
            a_val = num_scores.get("A", 99.0)
            verdict["control_check"] = {"id": iid, "true": true_lbl, "A": a_val, "pass": rev_pass}
            # Section 15.7 #1: If control A >= 5 OR control pass == True -> VOID!
            if a_val >= 5.0 or rev_pass:
                verdict["void"] = True
                verdict["void_reason"] = f"Control image {iid} ({true_lbl}) scored A={a_val} (must be <5) or pass={rev_pass}"
        else:
            if not strict_pass:
                all_non_ctrl_pass = False
            # Check single-image score regression vs best_scores (Section 15.7 #3)
            # Key by anchor/item short name (e.g. 'anchor_1')
            short_key = true_lbl.split("/")[-1]
            if short_key in best_scores:
                prev_mean = best_scores[short_key].get("calc_mean", 0.0)
                if calc_mean + 1e-6 < prev_mean:
                    rec["regressed_vs_best"] = True
                    verdict["any_regression"] = True

    if verdict["control_check"] is None:
        verdict["void"] = True
        verdict["void_reason"] = "Control image missing from reviewer response"

    # 2. Evaluate X/Y pairs (Section 15.7 #3: if ANY pair prefers BEST -> REVERT!)
    for p_entry in parsed.get("pairs", []):
        pid = p_entry.get("pair")
        if pid not in pair_map:
            continue
        pm = pair_map[pid]
        better = str(p_entry.get("better", "")).strip()
        if better == "X":
            winner = pm["X"]
        elif better == "Y":
            winner = pm["Y"]
        else:
            winner = "equal"

        best_won = winner.startswith("BEST/")
        if best_won:
            verdict["any_regression"] = True
        verdict["pairs"][pid] = {
            "anchor": pm["anchor"],
            "X": pm["X"],
            "Y": pm["Y"],
            "better": better,
            "winner": winner,
            "best_won": best_won,
            "reason": p_entry.get("reason", ""),
        }

    verdict["overall"] = parsed.get("overall", "")
    verdict["all_passed"] = (not verdict["void"]) and all_non_ctrl_pass

    if verdict["void"]:
        verdict["decision"] = "VOID_RETRY"
    elif verdict["any_regression"]:
        verdict["decision"] = "REVERT"
    elif verdict["all_passed"]:
        verdict["decision"] = "KEEP_AND_PASS"
    else:
        verdict["decision"] = "KEEP_PROGRESS_CONTINUE"

    with open(verdict_path, "w") as f:
        json.dump(verdict, f, indent=2, ensure_ascii=False)

    print(json.dumps(verdict, indent=2, ensure_ascii=False))
    return verdict


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--review-dir", required=True)
    ap.add_argument("--best-scores", default=None)
    args = ap.parse_args()
    evaluate_review(args.review_dir, args.best_scores)
