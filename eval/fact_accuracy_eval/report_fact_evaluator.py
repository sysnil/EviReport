#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Final Report Fact Evaluator (Standalone)
- Does not import from tools module
- Supports internal RAG verification + Web fallback when no references provided
- Outputs JSON and TXT summary
"""

import os
import json
import asyncio
import sys
from typing import Dict, Any, Optional, List
from datetime import datetime

# Add current directory to path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

from eval_fact_extractor import EvalFactExtractor
from content_quality_evaluator import ContentQualityEvaluator
from config import GPT4_API_KEY, FACTS_MAX_PER_SECTION

class ReportFactEvaluator:
    def __init__(self, fact_api_key: Optional[str] = None, max_facts_per_section: int = 10):
        # Initialize extractor and evaluator
        # Note: openai_apikey is used for fact extraction (using GPT-4 compatible API)
        self.extractor = EvalFactExtractor(
            api_key=fact_api_key, 
            openai_apikey=GPT4_API_KEY, 
            max_facts_per_section=max_facts_per_section
        )
        self.evaluator = ContentQualityEvaluator(qwen_api_key=fact_api_key)
        self.support_threshold = 0.7

    async def _evaluate_async(self, report_path: str, output_path: str, reference_path: Optional[str], llm_only: bool = False) -> Dict[str, Any]:
        print(f"Starting fact extraction from report: {report_path}")
        facts: List[str] = self.extractor.extract_facts_from_report(report_path)
        print(f"Extraction complete, total facts: {len(facts)}")

        # Group facts by section and remove [Section] prefix
        import re
        section_to_facts: Dict[str, List[str]] = {}
        for f in facts:
            m = re.match(r'^\[(.*?)\]\s*(.*)$', f)
            if m:
                sec = m.group(1).strip()
                claim = m.group(2).strip()
            else:
                sec = "Uncategorized"
                claim = f.strip()
            if not claim:
                continue
            section_to_facts.setdefault(sec, []).append(claim)

        # Load section-level reference dictionary (if available)
        section_refs = self._load_section_reference_dicts(reference_path)
        if llm_only:
            print("LLM-only mode enabled: Using model web search for verification (Internal RAG/References disabled)")
        elif section_refs:
            print(f"Loaded references for {len(section_refs)} sections.")
        else:
            if reference_path:
                print("Reference file does not contain section-level structure. Proceeding with No-Reference path (Internal RAG -> Web Fallback)")
            else:
                print("No reference dictionary provided. Using Internal RAG -> Web Fallback")

        # Verify section by section
        detailed_results: List[Dict[str, Any]] = []
        for sec, claims in section_to_facts.items():
            per_section_refs = section_refs.get(sec, {}) if section_refs else {}
            if llm_only:
                res = await self.evaluator.verify_facts_with_llm_only(claims)
            else:
                res = await self.evaluator.verify_facts_then_web_search(claims, per_section_refs)
            for r in res:
                # Restore section prefix for reporting
                r["fact"] = f"[{sec}] {r.get('fact','')}".strip()
                detailed_results.append(r)

        supported_count = sum(
            1 for r in detailed_results if r.get("is_supported") and float(r.get("confidence", 0.0)) >= self.support_threshold
        )
        unsupported_count = len(detailed_results) - supported_count
        verification_rate = supported_count / len(detailed_results) if detailed_results else 0.0

        result_json: Dict[str, Any] = {
            "report_path": report_path,
            "reference_source": reference_path or "",
            "generated_at": datetime.now().isoformat(),
            "mode": "llm_only" if llm_only else "refs+rag+web",
            "extraction": {"total_facts": len(facts), "facts": facts},
            "verification": {
                "supported_count": supported_count,
                "unsupported_count": unsupported_count,
                "verification_rate": verification_rate,
                "threshold": self.support_threshold,
            },
            "detailed_results": detailed_results,
        }

        self._write_outputs(output_path, result_json, facts, supported_count, unsupported_count, verification_rate)
        return result_json

    def evaluate(self, report_path: str, output_path: str, reference_path: Optional[str] = None, llm_only: bool = False) -> Dict[str, Any]:
        return asyncio.run(self._evaluate_async(report_path, output_path, reference_path, llm_only))

    def _load_reference_dict(self, reference_path: Optional[str]) -> Dict[str, str]:
        if not reference_path:
            return {}
        try:
            with open(reference_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                if "reference_dict" in data and isinstance(data["reference_dict"], dict):
                    return {str(k): str(v) for k, v in data["reference_dict"].items()}
                return {str(k): str(v) for k, v in data.items()}
            if isinstance(data, list):
                ref: Dict[str, str] = {}
                for item in data:
                    if isinstance(item, dict):
                        key = item.get("id") or item.get("ref_id") or item.get("key")
                        val = item.get("content") or item.get("text") or item.get("value")
                        if key and val:
                            ref[str(key)] = str(val)
                return ref
            print(f"Unsupported reference file structure, ignored: {reference_path}")
            return {}
        except Exception as e:
            print(f"Failed to load reference dictionary: {e} (Path: {reference_path})")
            return {}

    def _load_section_reference_dicts(self, reference_path: Optional[str]) -> Dict[str, Dict[str, str]]:
        """
        Load section-level reference dictionaries:
        - If JSON contains 'sections': [{chapter_title, reference_dict}], return {chapter_title: reference_dict}
        - Otherwise return empty, indicating no-reference path
        """
        if not reference_path:
            return {}
        try:
            with open(reference_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            section_refs: Dict[str, Dict[str, str]] = {}
            if isinstance(data, dict) and isinstance(data.get("sections"), list):
                for item in data["sections"]:
                    if not isinstance(item, dict):
                        continue
                    title = item.get("chapter_title") or item.get("title") or item.get("name")
                    refd = item.get("reference_dict") or item.get("references") or {}
                    if title and isinstance(refd, dict):
                        # Convert to str and remove empty values
                        clean = {str(k): str(v) for k, v in refd.items() if str(v).strip()}
                        section_refs[str(title).strip()] = clean
            return section_refs
        except Exception as e:
            print(f"Failed to load section references: {e} (Path: {reference_path})")
            return {}

    def _write_outputs(self, output_path: str, result_json: Dict[str, Any],
                       facts: List[str], supported_count: int, unsupported_count: int, verification_rate: float):
        try:
            # Append timestamp to filename (YYYYMMDD_HHMMSS)
            ts = datetime.now().strftime('%Y%m%d_%H%M%S')
            root, ext = os.path.splitext(output_path)
            json_path = f"{root}_{ts}{ext or '.json'}"
            txt_path = f"{root}_{ts}.txt"

            os.makedirs(os.path.dirname(json_path), exist_ok=True)
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(result_json, f, ensure_ascii=False, indent=2)
            print(f"Detailed evaluation results saved to: {json_path}")

            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(f"Evaluation Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Report File: {result_json['report_path']}\n")
                if result_json.get("reference_source"):
                    f.write(f"Reference Source: {result_json['reference_source']}\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Total Facts: {len(facts)}\n")
                f.write(f"Verified Supported: {supported_count}\n")
                f.write(f"Not Supported: {unsupported_count}\n")
                f.write(f"Verification Rate: {verification_rate:.2%}\n\n")
                f.write("=" * 60 + "\n\n")
                f.write("Detailed Results:\n")
                for i, r in enumerate(result_json["detailed_results"], 1):
                    f.write(f"{i}. Fact: {r.get('fact','')}\n")
                    f.write(f"   Supported: {r.get('is_supported', False)} | Confidence: {float(r.get('confidence', 0.0)):.2f}\n")
                    reasoning = (r.get("reasoning") or "").strip()
                    f.write(f"   Reasoning: {reasoning}\n\n")
            print(f"Evaluation Summary (TXT) saved to: {txt_path}")
        except Exception as e:
            print(f"Failed to write evaluation results: {e}")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Final Report Fact Evaluation (Standalone)")
    parser.add_argument("--report", "-r", required=True, help="Path to input Markdown report file")
    parser.add_argument("--output", "-o", default="./result/fact_eval_results.json", help="Path to output JSON result file")
    parser.add_argument("--references", "-R", default=None, help="Optional: Path to reference dictionary JSON file")
    parser.add_argument("--fact-api-key", default=None, help="Optional: API Key for fact extractor (DashScope/Qwen)")
    parser.add_argument("--max-facts-per-section", type=int, default=FACTS_MAX_PER_SECTION, help="Max facts to extract per section")
    parser.add_argument("--llm-only", action="store_true", help="Use LLM-only mode for fact verification (Enable web search, disable RAG/References)")
    
    args = parser.parse_args()
    
    evaluator = ReportFactEvaluator(fact_api_key=args.fact_api_key, max_facts_per_section=args.max_facts_per_section)
    evaluator.evaluate(args.report, args.output, args.references, llm_only=args.llm_only)

if __name__ == "__main__":
    main()
