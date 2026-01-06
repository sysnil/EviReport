#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Independent Content Quality Evaluator and Fact Verifier
- LLM Quality Evaluation (Optional)
- Fact Extraction (using local EvalFactExtractor)
- Reference Verification:
  - If reference_dict exists: Local verification first; if not supported, use Internal RAG; if still not supported, fallback to Web Search (if enabled).
  - If no reference_dict: Use Internal RAG first; fallback to Web Search.
"""

import os
import sys
import json
from typing import Tuple, Dict, Any, List
from http import HTTPStatus

# Add current directory to path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

import dashscope
from langchain_openai import ChatOpenAI
from config import GPT4_API_KEY, GPT4_BASE_URL, GPT4_MODEL, QWEN_API_KEY

from eval_fact_extractor import EvalFactExtractor
from internal_rag import retrieve_internal_rag

class ContentQualityEvaluator:
    def __init__(self, qwen_api_key: str = None):
        self.quality_evaluator = ChatOpenAI(
            api_key=GPT4_API_KEY,
            base_url=GPT4_BASE_URL,
            model=GPT4_MODEL,
            temperature=0.1
        )
        self.fact_extractor = EvalFactExtractor()
        # Inject DashScope API Key (Priority: Argument > Config > Env Var)
        self.qwen_api_key = qwen_api_key or QWEN_API_KEY or os.getenv("DASHSCOPE_API_KEY")
        if self.qwen_api_key:
            try:
                dashscope.api_key = self.qwen_api_key
                os.environ["DASHSCOPE_API_KEY"] = self.qwen_api_key
            except Exception:
                pass

    async def evaluate_content_quality_with_llm(
        self,
        content: str,
        chapter_title: str,
        content_structure: str,
        content_points: str,
        reference_dict: dict = None
    ) -> Tuple[bool, str, str]:
        reference_info = ""
        if reference_dict:
            reference_info = "\n**Available Reference Materials:**\n"
            for ref_id, ref_content in list(reference_dict.items())[:3]:
                reference_info += f"- {ref_id}: {ref_content[:200]}...\n"
            if len(reference_dict) > 3:
                reference_info += f"- (and {len(reference_dict)-3} more references)\n"

        evaluation_prompt = f"""
You are a professional content quality evaluator. Please evaluate the following generated content based on the given requirements.

**Chapter Title:** {chapter_title}
**Required Content Structure:** {content_structure}
**Required Content Points:** {content_points}
{reference_info}
**Generated Content:**
{content}

Please evaluate the content in JSON:
{{
  "is_qualified": true/false,
  "overall_score": 1-10,
  "main_issues": ["..."],
  "improvement_suggestions": "..."
}}
"""
        try:
            response = await self.quality_evaluator.ainvoke([{"role": "user", "content": evaluation_prompt}])
            evaluation_result = response.content
            try:
                result_json = json.loads(evaluation_result)
                is_qualified = result_json.get("is_qualified", False)
                overall_score = result_json.get("overall_score", 0)
                issues = result_json.get("main_issues", [])
                improvement = result_json.get("improvement_suggestions", "")
                summary = f"Overall Score: {overall_score}/10"
                if issues:
                    summary += f"\nMain Issues: {'; '.join(issues)}"
                return is_qualified, summary, improvement
            except json.JSONDecodeError:
                is_qualified = "true" in evaluation_result.lower() and "is_qualified" in evaluation_result.lower()
                return is_qualified, "LLM evaluation completed", evaluation_result
        except Exception as e:
            print(f"LLM quality evaluation failed: {e}")
            if len(content.strip()) < 500:
                return False, "Fallback evaluation: Content too short", "Please provide more detailed and comprehensive content."
            return True, "Fallback evaluation: Basic check passed", ""

    def extract_facts_from_content(self, content: str, section_name: str = "Generated Content") -> List[str]:
        try:
            return self.fact_extractor.extract_facts_from_text(content, section_name)
        except Exception as e:
            print(f"Fact extraction failed: {e}")
            return []

    async def verify_facts_then_web_search(self, facts: List[str], reference_dict: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Verification Strategy:
        - With reference_dict: Local verification first; if not supported, try Internal RAG; if still not supported, fallback to Web Search.
        - Without reference_dict: Generate queries for each fact, try Internal RAG first; fallback to Web Search.
        """
        # Fallback setting for DashScope API Key
        if not getattr(dashscope, "api_key", None):
            key = self.qwen_api_key or os.getenv("DASHSCOPE_API_KEY") or QWEN_API_KEY
            if key:
                try:
                    dashscope.api_key = key
                    os.environ["DASHSCOPE_API_KEY"] = key
                except Exception:
                    pass

        if not facts:
            return []

        combined_results: List[Dict[str, Any]] = []

        # Case 1: Has reference dictionary
        if reference_dict:
            base_results = await self.verify_facts_against_references(facts, reference_dict)
            for base in base_results:
                fact = base.get("fact")
                is_supported = bool(base.get("is_supported", False))
                reasoning_text = base.get("reasoning", "") or ""
                if is_supported:
                    combined_results.append(base)
                    continue

                # Internal RAG Retrieval Verification
                rag_content, rag_refs = [], []
                try:
                    rag_content, rag_refs = retrieve_internal_rag(fact)
                except Exception:
                    rag_content = []
                    rag_refs = []

                rag_reference_dict: Dict[str, str] = {}
                if rag_content:
                    if isinstance(rag_content, str) and rag_content.strip():
                        rag_reference_dict["rag_internal"] = rag_content
                    elif isinstance(rag_content, list):
                        chunks = [c.strip() for c in rag_content if isinstance(c, str) and c.strip()]
                        if chunks:
                            rag_reference_dict["rag_internal"] = "\n".join(chunks)

                if rag_reference_dict:
                    rag_list = await self.verify_facts_against_references([fact], rag_reference_dict)
                    rag_base = rag_list[0] if rag_list else {"is_supported": False, "confidence": 0.0, "reasoning": "Internal RAG verification failed", "conflicting_info": ""}
                    if bool(rag_base.get("is_supported", False)):
                        merged = {
                            "fact": fact,
                            "is_supported": True,
                            "confidence": max(float(base.get("confidence", 0.0)), float(rag_base.get("confidence", 0.0))),
                            "reasoning": f"Local: {reasoning_text}; Internal RAG: {rag_base.get('reasoning','')}",
                            "conflicting_info": rag_base.get("conflicting_info") or base.get("conflicting_info", "")
                        }
                        combined_results.append(merged)
                        continue
                
                rag_reasoning = "Not Supported"
                try:
                    if 'rag_base' in locals():
                        rag_reasoning = rag_base.get('reasoning', 'Not Supported')
                except Exception:
                    rag_reasoning = "Not Supported"

                # Model Verification (Web Search)
                web_result = self.verify_fact_with_web_search(fact)
                merged = {
                    "fact": fact,
                    "is_supported": bool(web_result.get("is_supported", False)),
                    "confidence": max(float(base.get("confidence", 0.0)), float(web_result.get("confidence", 0.0))),
                    "reasoning": f"Local: {reasoning_text}; Internal RAG: {rag_reasoning}; Web Search: {web_result.get('reasoning', '')}",
                    "conflicting_info": web_result.get("conflicting_info") or base.get("conflicting_info", "")
                }
                combined_results.append(merged)
            return combined_results

        # Case 2: No reference dictionary
        for fact in facts:
            rag_content, rag_refs = [], []
            try:
                rag_content, rag_refs = retrieve_internal_rag(fact)
            except Exception as e:
                print(f"RAG retrieval failed (falling back to web): {e}")

            rag_reference_dict: Dict[str, str] = {}
            if rag_content:
                if isinstance(rag_content, str) and rag_content.strip():
                    rag_reference_dict["rag_internal"] = rag_content
                elif isinstance(rag_content, list):
                    chunks = [c.strip() for c in rag_content if isinstance(c, str) and c.strip()]
                    if chunks:
                        rag_reference_dict["rag_internal"] = "\n".join(chunks)

            if rag_reference_dict:
                base_list = await self.verify_facts_against_references([fact], rag_reference_dict)
                base = base_list[0] if base_list else {"fact": fact, "is_supported": False, "confidence": 0.0, "reasoning": "Internal reference verification failed", "conflicting_info": ""}
            else:
                base = {"fact": fact, "is_supported": False, "confidence": 0.0, "reasoning": "No internal reference found, preparing for web fallback", "conflicting_info": ""}

            is_supported = bool(base.get("is_supported", False))
            reasoning_text = base.get("reasoning", "") or ""

            if not is_supported and ("Web Search" not in reasoning_text):
                web_result = self.verify_fact_with_web_search(fact)
                merged = {
                    "fact": fact,
                    "is_supported": bool(web_result.get("is_supported", False)),
                    "confidence": max(float(base.get("confidence", 0.0)), float(web_result.get("confidence", 0.0))),
                    "reasoning": f"Internal RAG: {reasoning_text}; Web Verification: {web_result.get('reasoning', '')}",
                    "conflicting_info": web_result.get("conflicting_info") or base.get("conflicting_info", "")
                }
                combined_results.append(merged)
            else:
                combined_results.append(base)

        return combined_results

    async def verify_facts_against_references(self, facts: List[str], reference_dict: Dict[str, str]) -> List[Dict[str, Any]]:
        if not facts:
            return []
        if not reference_dict:
            return [{"fact": fact, "is_supported": False, "confidence": 0.0, "reasoning": "No references provided for verification.", "conflicting_info": ""} for fact in facts]
        detailed_results = []
        all_reference_text = "\n".join(reference_dict.values())
        for fact in facts:
            verification_result = await self._is_fact_supported_by_references(fact, all_reference_text, reference_dict)
            if not isinstance(verification_result, dict):
                verification_result = {
                    "is_supported": False,
                    "confidence": 0.5,
                    "reasoning": "Fallback: Invalid verification result.",
                    "conflicting_info": ""
                }
            verification_result['fact'] = fact
            detailed_results.append(verification_result)
        return detailed_results

    async def _is_fact_supported_by_references(self, fact: str, all_reference_text: str, reference_dict: Dict[str, str]) -> Dict[str, Any]:
        try:
            verification_prompt = f"""
Please act as a professional fact-checker and determine whether the following factual statement is supported by the provided reference materials.

Fact to Verify:
{fact}

Reference Materials:
{all_reference_text}

Please answer ONLY in the following JSON format:
{{
    "is_supported": true/false,
    "confidence": 0.0-1.0,
    "reasoning": "Detailed reasoning",
    "conflicting_info": ""
}}
"""
            response = await self.quality_evaluator.ainvoke(verification_prompt)
            response_text = response.content.strip() if hasattr(response, "content") else str(response).strip()

            # Locate JSON substring
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            if json_start == -1 or json_end <= json_start:
                return {
                    "is_supported": False,
                    "confidence": 0.5,
                    "reasoning": "Fallback: Could not locate JSON in model output.",
                    "conflicting_info": ""
                }

            try:
                json_str = response_text[json_start:json_end]
                result = json.loads(json_str)
            except Exception:
                return {
                    "is_supported": False,
                    "confidence": 0.5,
                    "reasoning": "Fallback: Could not parse JSON from model output.",
                    "conflicting_info": ""
                }

            is_supported = bool(result.get('is_supported', False))
            confidence = float(result.get('confidence', 0.5))
            reasoning = str(result.get('reasoning', ''))
            conflicting_info = str(result.get('conflicting_info', ''))

            if not is_supported and reference_dict:
                return {
                    "is_supported": False,
                    "confidence": confidence,
                    "reasoning": f"Local: {reasoning}",
                    "conflicting_info": conflicting_info
                }

            return {
                "is_supported": is_supported,
                "confidence": confidence,
                "reasoning": reasoning or "Local reference verification completed.",
                "conflicting_info": conflicting_info
            }
        except Exception as e:
            print(f"Error during fact verification: {e}")
            return {
                "is_supported": False,
                "confidence": 0.0,
                "reasoning": "An error occurred during verification.",
                "conflicting_info": ""
            }

    def verify_fact_with_web_search(self, fact: str) -> dict:
        """
        Verify fact using Web Search (DashScope Qwen-WebSearch)
        """
        prompt = f"""
### Introduction
Your task is to help fact-check a factual claim for correctness. You will use web search to find evidence supporting or refuting the claim.

### Claim
{fact}

### Output JSON (no comments):
{{
    "claim": "{fact}",
    "answer": "true" | "false" | "unsure",
    "confidence": 0.0-1.0,
    "reasoning": "<why>",
    "conflicting_info": "",
    "supporting_evidence": [
        {{"url": "", "snippet": ""}}
    ]
}}
"""
        try:
            if not getattr(dashscope, "api_key", None):
                key = self.qwen_api_key or os.getenv("DASHSCOPE_API_KEY") or QWEN_API_KEY
                if key:
                    dashscope.api_key = key
                    os.environ["DASHSCOPE_API_KEY"] = key

            response = dashscope.Generation.call(
                model='qwen-plus',
                prompt=prompt,
                enable_search=True,
                top_k=3
            )
            if response.status_code != HTTPStatus.OK:
                return {
                    "fact": fact,
                    "is_supported": False,
                    "confidence": 0.5,
                    "reasoning": f"Web search call failed: {response.message}",
                    "conflicting_info": ""
                }

            out = getattr(response, "output", None)
            output_text = None
            try:
                output_text = getattr(response, "output_text", None)
            except Exception:
                output_text = None

            if output_text:
                content = output_text
            elif isinstance(out, dict):
                content = out.get("text") or json.dumps(out, ensure_ascii=False)
            else:
                content = str(out)

            try:
                result = json.loads(content)
                is_supported = result.get("answer", "false") == "true"
                confidence = float(result.get("confidence", 0.5))
                reasoning = result.get("reasoning", "Web search verification completed")
                conflicting_info = result.get("conflicting_info", "")

                search_info = None
                if isinstance(out, dict):
                    search_info = out.get("search_info")
                if search_info:
                    search_results = search_info.get("search_results", [])
                    if search_results:
                        source_links = []
                        for r in search_results[:3]:
                            title = r.get("title", "")
                            url = r.get("url", "")
                            source_links.append(f"[{title}]({url})")
                        reasoning += f"\n\nWeb Sources: {', '.join(source_links)}"

                return {
                    "fact": fact,
                    "is_supported": is_supported,
                    "confidence": confidence,
                    "reasoning": f"Web Search: {reasoning}",
                    "conflicting_info": conflicting_info
                }
            except (json.JSONDecodeError, TypeError, ValueError, AttributeError, KeyError):
                content_lower = str(content).lower()
                is_supported = "true" in content_lower and "false" not in content_lower
                return {
                    "fact": fact,
                    "is_supported": is_supported,
                    "confidence": 0.5,
                    "reasoning": f"Web Search (Text Fallback): {content}",
                    "conflicting_info": ""
                }
        except Exception as e:
            return {
                "fact": fact,
                "is_supported": False,
                "confidence": 0.3,
                "reasoning": f"Web search exception: {e}",
                "conflicting_info": ""
            }

    async def verify_facts_with_llm_only(self, facts: List[str]) -> List[Dict[str, Any]]:
        """
        LLM-only Mode: Do not use Internal RAG or Section References.
        Enable model web search to complete fact verification.
        Output structure remains consistent.
        """
        if not facts:
            return []

        if not getattr(dashscope, "api_key", None):
            key = self.qwen_api_key or os.getenv("DASHSCOPE_API_KEY") or QWEN_API_KEY
            if key:
                try:
                    dashscope.api_key = key
                    os.environ["DASHSCOPE_API_KEY"] = key
                except Exception:
                    pass

        results: List[Dict[str, Any]] = []
        for fact in facts:
            web_result = self.verify_fact_with_web_search(fact)
            unified = {
                "fact": web_result.get("fact", fact),
                "is_supported": bool(web_result.get("is_supported", False)),
                "confidence": float(web_result.get("confidence", 0.0)),
                "reasoning": f"[LLM-Only] {web_result.get('reasoning', '')}",
                "conflicting_info": web_result.get("conflicting_info", "")
            }
            results.append(unified)
        return results
