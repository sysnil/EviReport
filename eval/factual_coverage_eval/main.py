#!/usr/bin/env python3
import os
import sys
import json
import argparse
import glob
from typing import Any, Dict

# Allow script to run independently
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.append(ROOT)

try:
    from .md_utils import md_to_segments, load_text
    from .quiz_generator import build_quiz_bank
    from .quiz_evaluator import answer_and_score
    from .prompts import QGEN_PROMPT, ANSWER_PROMPT
    from .config import QWEN_API_KEY, QWEN_BASE_URL, QWEN_MODEL
except ImportError:
    # Fallback for running as script
    from md_utils import md_to_segments, load_text
    from quiz_generator import build_quiz_bank
    from quiz_evaluator import answer_and_score
    from prompts import QGEN_PROMPT, ANSWER_PROMPT
    from config import QWEN_API_KEY, QWEN_BASE_URL, QWEN_MODEL

class QwenEmbedding:
    def __init__(self):
        self._cache = {}

    def embed(self, s: str):
        if s in self._cache:
            return self._cache[s]
        try:
            print(f"  [DEBUG] Embedding API call for: {s[:30]}...", file=sys.stderr)
            import requests
            url = QWEN_BASE_URL.rstrip('/') + '/embeddings'
            headers = {
                'Authorization': f'Bearer {QWEN_API_KEY}',
                'Content-Type': 'application/json'
            }
            payload = {
                'model': 'text-embedding-v4',
                'input': s
            }
            r = requests.post(url, headers=headers, json=payload, timeout=(10, 60))
            r.raise_for_status()
            data = r.json()
            emb = data.get('data', [{}])[0].get('embedding', [])
            if emb:
                self._cache[s] = emb
            return emb
        except Exception as e:
            print(f"Embedding Error: {e}")
            return []

class HeuristicEmb:
    def embed(self, s: str):
        s = s.lower()
        # Simple hash vector to avoid external dependencies
        return [float((hash(s) >> i) & 0xFF)/255.0 for i in range(0, 32, 8)]

def passthrough_llm(prompt_text: str) -> Any:
    # Placeholder for LLM call.
    # Returns empty list to indicate no generation in this mock.
    return json.dumps([])

def qwen_llm(prompt_text: str) -> Any:
    try:
        print(f"  [DEBUG] LLM API call...", file=sys.stderr)
        import requests
        url = QWEN_BASE_URL.rstrip('/') + '/chat/completions'
        headers = {
            'Authorization': f'Bearer {QWEN_API_KEY}',
            'Content-Type': 'application/json'
        }
        payload = {
            'model': QWEN_MODEL,
            'messages': [{ 'role': 'user', 'content': prompt_text }],
            'temperature': 0.2
        }
        r = requests.post(url, headers=headers, json=payload, timeout=(10, 120))
        r.raise_for_status()
        data = r.json()
        return data.get('choices', [{}])[0].get('message', {}).get('content', '[]')
    except Exception as e:
        print(f"LLM Error: {e}")
        return json.dumps([])

def process_single_file(md_path: str, output_path: str, args: argparse.Namespace, llm_client):
    print(f"Processing {md_path}...")
    
    quiz_bank = []
    stats = {}
    metrics = {}
    details = []

    # Mode 1: Generate Only
    if args.mode == "generate":
        print("  [Mode] Generating Quiz Bank only...")
        segments = md_to_segments(md_path)
        if not segments:
            print(f"ERROR: No valid segments found in {md_path}")
            return None

        emb = QwenEmbedding() if args.use_llm else HeuristicEmb()
        quiz_bank, stats = build_quiz_bank(
            segments,
            N=args.N,
            k=args.k,
            m=args.m,
            quality_threshold_init=args.q,
            emb_model=emb,
            llm_client=llm_client,
            prompt_template=QGEN_PROMPT,
            validators={"tau_sem_phase1": 0.85, "tau_sem_phase2": 0.80, "max_answer_tokens": 40}
        )
        print(f"  Generated {len(quiz_bank)} questions.")
        
        out = {
            "quiz_bank": quiz_bank,
            "gen_stats": stats,
            "md": md_path,
        }
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"  Saved quiz bank to {output_path}")
        return None # No metrics to return

    # Mode 2: Evaluate Only
    elif args.mode == "evaluate":
        print("  [Mode] Evaluation only...")
        if not args.quiz_bank:
            print("ERROR: In 'evaluate' mode, you MUST provide --quiz_bank path.")
            return None
            
        print(f"  Loading Quiz Bank from {args.quiz_bank}...")
        with open(args.quiz_bank, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                quiz_bank = data
            elif isinstance(data, dict) and "quiz_bank" in data:
                quiz_bank = data["quiz_bank"]
            else:
                print("  Warning: Could not parse quiz bank file.")
                return None
        
        print(f"  Using {len(quiz_bank)} questions for evaluation.")
        print("  Evaluating...")
        report_text = load_text(md_path)
        
        answering_llm = llm_client if args.use_llm else None
        emb_eval = QwenEmbedding() if args.use_llm else None
        
        if args.use_llm:
            print("  [Info] Using Qwen LLM & Embedding for evaluation.")
        else:
            print("  [Info] Using Heuristic/ExactMatch for evaluation (No LLM).")
        
        metrics, details = answer_and_score(
            report_text, 
            quiz_bank, 
            llm_client=answering_llm, 
            answer_prompt_template=ANSWER_PROMPT,
            emb_model=emb_eval
        )
        print(f"  Scores: {json.dumps(metrics, indent=2)}")
        
        out = {
            "eval_metrics": metrics,
            "details": details,
            "md": md_path,
            "quiz_bank_source": args.quiz_bank
        }
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"  Saved evaluation results to {output_path}")
        return metrics

    # Mode 3: Self-Eval (Generate + Evaluate)
    else:
        print("  [Mode] Self-Evaluation (Generate + Evaluate)...")
        # 1. Generate
        segments = md_to_segments(md_path)
        if not segments:
            print(f"ERROR: No valid segments found in {md_path}")
            return None

        emb = QwenEmbedding() if args.use_llm else HeuristicEmb()
        quiz_bank, stats = build_quiz_bank(
            segments,
            N=args.N,
            k=args.k,
            m=args.m,
            quality_threshold_init=args.q,
            emb_model=emb,
            llm_client=llm_client,
            prompt_template=QGEN_PROMPT,
            validators={"tau_sem_phase1": 0.85, "tau_sem_phase2": 0.80, "max_answer_tokens": 40}
        )
        
        # 2. Evaluate
        report_text = load_text(md_path)
        answering_llm = llm_client if args.use_llm else None
        emb_eval = QwenEmbedding() if args.use_llm else None
        
        if args.use_llm:
            print("  [Info] Using Qwen LLM & Embedding for evaluation.")
        else:
            print("  [Info] Using Heuristic/ExactMatch for evaluation (No LLM).")
            
        metrics, details = answer_and_score(
            report_text, 
            quiz_bank, 
            llm_client=answering_llm, 
            answer_prompt_template=ANSWER_PROMPT,
            emb_model=emb_eval
        )
        print(f"  Scores: {json.dumps(metrics, indent=2)}")

        out = {
            "quiz_bank": quiz_bank,
            "gen_stats": stats,
            "eval_metrics": metrics,
            "details": details,
            "md": md_path,
        }
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"  Saved results to {output_path}")
        return metrics

def main():
    ap = argparse.ArgumentParser(description="Generate quiz bank from MD and evaluate on MD report")
    ap.add_argument("--md", required=True, help="Input MD report path (supports glob patterns)")
    ap.add_argument("--out_dir", default="./results", help="Output directory")
    ap.add_argument("--quiz_bank", help="[Optional] External quiz bank JSON path. If not specified, generates from current MD (self-eval).")
    ap.add_argument("--N", type=int, default=40, help="Target number of Q-A pairs (for generation)")
    ap.add_argument("--k", type=int, default=4, help="Max questions per segment (for generation)")
    ap.add_argument("--m", type=int, default=12, help="Max attempts (for generation)")
    ap.add_argument("--q", type=float, default=0.7, help="Initial quality threshold (for generation)")
    ap.add_argument("--use_llm", action="store_true", help="Use external LLM (Qwen)")
    ap.add_argument("--mode", choices=["generate", "evaluate", "self-eval"], default="self-eval", help="Operation mode")
    args = ap.parse_args()

    llm = qwen_llm if args.use_llm else passthrough_llm
    
    # Expand glob if needed
    files = glob.glob(args.md)
    if not files:
        print(f"No files found matching {args.md}")
        return
        
    all_metrics = []
    for md_file in files:
        base_name = os.path.splitext(os.path.basename(md_file))[0]
        out_path = os.path.join(args.out_dir, f"{base_name}_eval.json")
        metrics = process_single_file(md_file, out_path, args, llm)
        if metrics:
            metrics["file"] = base_name
            all_metrics.append(metrics)
            
    if len(all_metrics) > 1:
        summary_path = os.path.join(args.out_dir, "summary.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(all_metrics, f, ensure_ascii=False, indent=2)
        print(f"Batch processing complete. Summary saved to {summary_path}")

if __name__ == "__main__":
    main()
