import os
import re
import json
import glob
import csv
import argparse
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def find_latest(paths: List[str]) -> Optional[str]:
    if not paths:
        return None
    # Select file with the most recent modification time
    paths = sorted(paths, key=lambda p: os.path.getmtime(p), reverse=True)
    return paths[0]

def parse_txt_metrics(txt_path: str) -> Optional[Dict[str, Any]]:
    try:
        with open(txt_path, "r", encoding="utf-8") as f:
            text = f.read()
        # Compatible with both Chinese and English summary formats
        # Chinese: 事实数量, 通过验证, 未通过验证, 验证通过率
        # English: Total Facts, Verified Supported, Not Supported, Verification Rate
        m_total = re.search(r"(?:事实数量|Total Facts):\s*(\d+)", text, re.IGNORECASE)
        m_supp = re.search(r"(?:通过验证|Verified Supported):\s*(\d+)", text, re.IGNORECASE)
        m_unsupp = re.search(r"(?:未通过验证|Not Supported):\s*(\d+)", text, re.IGNORECASE)
        m_rate = re.search(r"(?:验证通过率|Verification Rate|verification_rate):\s*([0-9\.]+%|[0-9\.]+)", text, re.IGNORECASE)
        
        total = int(m_total.group(1)) if m_total else None
        supported = int(m_supp.group(1)) if m_supp else None
        unsupported = int(m_unsupp.group(1)) if m_unsupp else None
        
        if m_rate:
            rate_str = m_rate.group(1).strip()
            verification_rate = float(rate_str.strip("%")) / 100.0 if "%" in rate_str else float(rate_str)
        else:
            verification_rate = None
            
        if total is None or supported is None or unsupported is None:
            return None
            
        if verification_rate is None:
            verification_rate = supported / max(1, (supported + unsupported))
            
        return {
            "total_facts": total,
            "supported_count": supported,
            "unsupported_count": unsupported,
            "verification_rate": verification_rate
        }
    except Exception:
        return None

def parse_json_metrics(json_path: str) -> Optional[Dict[str, Any]]:
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Prefer reading from unified structure
        verification = data.get("verification") or {}
        total_facts = data.get("extraction", {}).get("total_facts")
        supported = verification.get("supported_count")
        unsupported = verification.get("unsupported_count")
        verification_rate = verification.get("verification_rate")
        
        if (total_facts is not None and supported is not None and unsupported is not None and verification_rate is not None):
            return {
                "total_facts": int(total_facts),
                "supported_count": int(supported),
                "unsupported_count": int(unsupported),
                "verification_rate": float(verification_rate)
            }
        
        # Fallback: Calculate from detailed_results
        results = data.get("detailed_results")
        if isinstance(results, list) and results:
            supported = 0
            unsupported = 0
            for r in results:
                is_supported = bool(r.get("is_supported"))
                conf = float(r.get("confidence", 0.0))
                # Use evaluator default threshold 0.7
                if is_supported and conf >= 0.7:
                    supported += 1
                else:
                    unsupported += 1
            total = supported + unsupported
            rate = supported / max(1, total)
            return {
                "total_facts": total,
                "supported_count": supported,
                "unsupported_count": unsupported,
                "verification_rate": rate
            }
        
        # Fallback: Read corresponding TXT
        txt_guess = os.path.splitext(json_path)[0] + ".txt"
        return parse_txt_metrics(txt_guess)
    except Exception:
        return None

def collect_folder_metrics(folder_path: str) -> Dict[str, Dict[str, Any]]:
    # Match both RAG and Reference results (loose prefix matching)
    rag_jsons = glob.glob(os.path.join(folder_path, "rag*.json")) + glob.glob(os.path.join(folder_path, "rag_*.json"))
    ref_jsons = glob.glob(os.path.join(folder_path, "reference*.json")) + glob.glob(os.path.join(folder_path, "reference_*.json"))
    rag_txts = glob.glob(os.path.join(folder_path, "rag*.txt")) + glob.glob(os.path.join(folder_path, "rag_*.txt"))
    ref_txts = glob.glob(os.path.join(folder_path, "reference*.txt")) + glob.glob(os.path.join(folder_path, "reference_*.txt"))

    metrics: Dict[str, Dict[str, Any]] = {}

    # RAG
    rag_path = find_latest(rag_jsons) or find_latest(rag_txts)
    if rag_path:
        m = parse_json_metrics(rag_path) if rag_path.endswith(".json") else parse_txt_metrics(rag_path)
        if m:
            metrics["rag"] = m

    # Reference
    ref_path = find_latest(ref_jsons) or find_latest(ref_txts)
    if ref_path:
        m = parse_json_metrics(ref_path) if ref_path.endswith(".json") else parse_txt_metrics(ref_path)
        if m:
            metrics["reference"] = m

    return metrics

def visualize(base_dir, folders, out_img, out_csv, out_json, include_unknown=False, recursive=True, aggregate=True, debug=False):
    # Collect metrics
    rows = _collect_metrics(base_dir, folders, include_unknown=include_unknown, recursive=recursive, aggregate=aggregate, debug=debug)

    # Write CSV
    _ensure_dir(out_csv)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["folder", "method", "total", "supported", "unsupported", "unknown", "effective_total", "accuracy", "accuracy_pct"])
        for r in rows:
            writer.writerow([
                r["folder"], r["method"], r["total"], r["supported"], r["unsupported"], r["unknown"],
                r["effective_total"], f"{r['accuracy']:.4f}", f"{r['accuracy']*100:.2f}%"
            ])
    print(f"CSV saved: {out_csv}")

    # Write JSON
    _ensure_dir(out_json)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"rows": rows}, f, ensure_ascii=False, indent=2)
    print(f"JSON saved: {out_json}")

    # Plot data: use effective_total for accuracy denominator
    out_dir = os.path.dirname(out_img) if os.path.splitext(out_img)[1] else out_img
    if not out_dir:
        out_dir = "."
    os.makedirs(out_dir, exist_ok=True)

    folders_sorted = sorted({r["folder"] for r in rows}, key=lambda x: str(x)) # Sort by folder name
    # Try to sort numerically if possible
    try:
        folders_sorted = sorted({r["folder"] for r in rows}, key=lambda x: int(x))
    except ValueError:
        pass

    rag_eff_counts, ref_eff_counts, rag_acc, ref_acc = [], [], [], []
    for folder in folders_sorted:
        rag_row = next((r for r in rows if r["folder"] == folder and r["method"] == "rag"), {"effective_total": 0, "accuracy": 0.0})
        ref_row = next((r for r in rows if r["folder"] == folder and r["method"] == "reference"), {"effective_total": 0, "accuracy": 0.0})
        rag_eff_counts.append(rag_row["effective_total"])
        ref_eff_counts.append(ref_row["effective_total"])
        rag_acc.append(rag_row["accuracy"])
        ref_acc.append(ref_row["accuracy"])

    # Comparison Plots
    _plot_grouped_bars(
        folders_sorted, rag_eff_counts, ref_eff_counts,
        "RAG", "Reference",
        "Effective facts (supported + unsupported)", "Effective facts comparison (RAG vs Reference)",
        os.path.join(out_dir, "counts_comparison.png")
    )
    _plot_grouped_bars(
        folders_sorted, rag_acc, ref_acc,
        "RAG", "Reference",
        "Accuracy", "Accuracy comparison (RAG vs Reference)",
        os.path.join(out_dir, "accuracy_comparison.png")
    )

    # Single Method Plots
    _plot_single_bars(folders_sorted, rag_eff_counts, "Effective facts (supported + unsupported)", "RAG effective facts", os.path.join(out_dir, "rag_counts.png"))
    _plot_single_bars(folders_sorted, rag_acc, "Accuracy", "RAG accuracy", os.path.join(out_dir, "rag_accuracy.png"))
    _plot_single_bars(folders_sorted, ref_eff_counts, "Effective facts (supported + unsupported)", "Reference effective facts", os.path.join(out_dir, "reference_counts.png"))
    _plot_single_bars(folders_sorted, ref_acc, "Accuracy", "Reference accuracy", os.path.join(out_dir, "reference_accuracy.png"))

    # Summary Plot
    save_path = _resolve_out_path(out_img, "summary.png")
    _plot_grouped_bars(
        folders_sorted, rag_acc, ref_acc,
        "RAG", "Reference",
        "Accuracy", "Overall accuracy comparison (RAG vs Reference)",
        save_path
    )

def _resolve_out_path(p, default_name):
    if p is None or p == "":
        return default_name
    if os.path.isdir(p):
        return os.path.join(p, default_name)
    return p

def _ensure_dir(p):
    d = os.path.dirname(p) if os.path.splitext(p)[1] else p
    if d:
        os.makedirs(d, exist_ok=True)

def _classify_support(val):
    # Returns "supported" / "unsupported" / "unknown"
    if isinstance(val, bool):
        return "supported" if val else "unsupported"
    if isinstance(val, (int, float)):
        if val == 1:
            return "supported"
        if val == 0:
            return "unsupported"
    if isinstance(val, str):
        v = val.strip().lower()
        if v in ("supported", "support", "true", "yes", "correct", "pass", "ok"):
            return "supported"
        if v in ("unsupported", "unsupport", "false", "no", "incorrect", "fail"):
            return "unsupported"
    return "unknown"

def _list_method_files(folder_path, method, recursive=True):
    patterns = [f"{method}*.json"]
    files = []
    for pat in patterns:
        if recursive:
            files.extend(glob.glob(os.path.join(folder_path, "**", pat), recursive=True))
        else:
            files.extend(glob.glob(os.path.join(folder_path, pat)))
    files = [fp for fp in files if os.path.basename(fp) != "references_from_log.json"]
    files.sort()
    return files

def _parse_json_metrics(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            obj = json.load(f)
    except Exception:
        return None

    supported = 0
    unsupported = 0
    unknown = 0

    if isinstance(obj, dict):
        ver = obj.get("verification") or {}
        ext = obj.get("extraction") or {}
        total_facts = ext.get("total_facts")

        supp_cnt = ver.get("supported_count")
        unsupp_cnt = ver.get("unsupported_count")

        if supp_cnt is not None and unsupp_cnt is not None:
            supported = int(supp_cnt or 0)
            unsupported = int(unsupp_cnt or 0)
            if isinstance(total_facts, int):
                unknown = max(0, int(total_facts) - supported - unsupported)
            total = supported + unsupported + unknown
            return {"total": total, "supported": supported, "unsupported": unsupported, "unknown": unknown}

        details = obj.get("detailed_results")
        if isinstance(details, list) and details:
            for item in details:
                conf = float(item.get("confidence", 0.0) or 0.0)
                if "is_supported" in item:
                    is_supported = bool(item.get("is_supported"))
                    if is_supported and conf >= 0.7:
                        supported += 1
                    elif (not is_supported) and conf >= 0.0:
                        unsupported += 1
                    else:
                        unknown += 1
                else:
                    unknown += 1
            total = supported + unsupported + unknown
            return {"total": total, "supported": supported, "unsupported": unsupported, "unknown": unknown}

    return None

def _parse_txt_metrics(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception:
        return None
    
    def grab(pat):
        m = re.search(pat, content, re.IGNORECASE)
        return int(m.group(1)) if m else None

    # Matches both English and Chinese keywords
    supported = grab(r"(?:supported|correct|true|yes|pass|正确|支持|通过验证|Verified Supported)\D+(\d+)") or 0
    unsupported = grab(r"(?:unsupported|incorrect|false|no|fail|错误|不支持|未通过验证|Not Supported)\D+(\d+)") or 0
    unknown = grab(r"(?:unknown|uncertain|未知|无法判定|不确定)\D+(\d+)") or 0
    total = grab(r"(?:total|facts|sum|总数|事实总数|事实数量|Total Facts)\D+(\d+)")
    
    if total is None:
        total = supported + unsupported + unknown
    return {"total": total, "supported": supported, "unsupported": unsupported, "unknown": unknown}

def _collect_metrics(base_dir, folders, include_unknown=False, recursive=True, aggregate=True, debug=False):
    rows = []
    for folder in folders:
        fpath = os.path.join(base_dir, str(folder))
        for method in ["rag", "reference"]:
            files = _list_method_files(fpath, method, recursive=recursive)
            if not files:
                # Add a zero row if no files found
                rows.append({
                    "folder": str(folder),
                    "method": method,
                    "total": 0, "supported": 0, "unsupported": 0, "unknown": 0,
                    "effective_total": 0, "accuracy": 0.0
                })
                continue

            files_to_use = files if aggregate else [files[-1]]  # Use only the last one (latest) if not aggregating
            total = supported = unsupported = unknown = 0
            for fp in files_to_use:
                metrics = _parse_json_metrics(fp) if fp.endswith(".json") else _parse_txt_metrics(fp)
                if not metrics:
                    if debug:
                        print(f"[WARN] Parse failed: {fp}")
                    continue
                t = int(metrics.get("total", 0) or 0)
                s = int(metrics.get("supported", 0) or 0)
                u = int(metrics.get("unsupported", 0) or 0)
                unk = int(metrics.get("unknown", 0) or 0)
                total += t
                supported += s
                unsupported += u
                unknown += unk
                if debug:
                    print(f"[{folder}] {method}: {os.path.basename(fp)} -> total={t}, supported={s}, unsupported={u}, unknown={unk}")

            # Denominator includes only definitively judged samples unless include_unknown is set
            effective_total = total if include_unknown else max(0, supported + unsupported)
            accuracy = (supported / effective_total) if effective_total > 0 else 0.0
            rows.append({
                "folder": str(folder),
                "method": method,
                "total": total,
                "supported": supported,
                "unsupported": unsupported,
                "unknown": unknown,
                "effective_total": effective_total,
                "accuracy": accuracy
            })
    return rows

def _plot_grouped_bars(labels, values_a, values_b, label_a, label_b, ylabel, title, out_path):
    plt.figure(figsize=(max(8, len(labels) * 1.2), 5))
    x = range(len(labels))
    width = 0.4
    color_a = "#4C78A8"  # steel blue
    color_b = "#F58518"  # orange
    bars_a = plt.bar([i - width/2 for i in x], values_a, width=width, label=label_a, color=color_a)
    bars_b = plt.bar([i + width/2 for i in x], values_b, width=width, label=label_b, color=color_b)
    plt.xticks(list(x), labels)
    plt.xlabel("Folder")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    
    is_accuracy = ("accuracy" in ylabel.lower())
    for bar in list(bars_a) + list(bars_b):
        val = bar.get_height()
        text = f"{val:.2}" if is_accuracy else f"{int(round(val))}" 
        plt.annotate(
            text,
            xy=(bar.get_x() + bar.get_width() / 2, val),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=10,
        )
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    print(f"Image saved: {out_path}")
    plt.close()

def _plot_single_bars(labels, values, ylabel, title, out_path):
    plt.figure(figsize=(max(8, len(labels) * 1.2), 5))
    x = range(len(labels))
    color = "#4C78A8"
    bars = plt.bar(x, values, width=0.6, color=color)
    plt.xticks(list(x), labels)
    plt.xlabel("Folder")
    plt.ylabel(ylabel)
    plt.title(title)
    
    is_accuracy = ("accuracy" in ylabel.lower())
    for bar in bars:
        val = bar.get_height()
        text = f"{val:.2}" if is_accuracy else f"{int(round(val))}"
        plt.annotate(
            text,
            xy=(bar.get_x() + bar.get_width() / 2, val),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=10,
        )
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    print(f"Image saved: {out_path}")
    plt.close()

def main():
    parser = argparse.ArgumentParser(description="Visualize RAG vs Reference Evaluation Results")
    parser.add_argument("--base-dir", default="./result", help="Base directory containing results")
    parser.add_argument("--folders", nargs="+", default=[str(i) for i in range(1, 9)], help="List of subfolders to aggregate")
    parser.add_argument("--img", default="./result/total", help="Output directory for images")
    parser.add_argument("--csv", default="./result/total", help="Output directory for CSV")
    parser.add_argument("--json", default="./result/total", help="Output directory for JSON")

    parser.add_argument("--include-unknown", action="store_true", help="Include 'unknown' in accuracy denominator (default: excluded)")
    parser.add_argument("--no-recursive", action="store_true", help="Do not search recursively (default: recursive)")
    parser.add_argument("--no-aggregate", action="store_true", help="Do not aggregate multiple files (default: aggregate)")
    parser.add_argument("--debug", action="store_true", help="Print debug info")

    args = parser.parse_args()

    # Font and size settings
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "axes.titlesize": 14,
        "axes.labelsize": 12,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 10,
    })

    out_img = _resolve_out_path(args.img, "summary.png")
    out_csv = _resolve_out_path(args.csv, "summary.csv")
    out_json = _resolve_out_path(args.json, "summary.json")

    for p in (out_img, out_csv, out_json):
        _ensure_dir(p)

    visualize(
        args.base_dir, args.folders, out_img, out_csv, out_json,
        include_unknown=args.include_unknown,
        recursive=not args.no_recursive,
        aggregate=not args.no_aggregate,
        debug=args.debug
    )

if __name__ == "__main__":
    main()
