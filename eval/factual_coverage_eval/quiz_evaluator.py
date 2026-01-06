from typing import List, Dict, Any, Tuple
import re
from difflib import SequenceMatcher
import json

def _normalize_text(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).lower()).strip()

def _sim(a: str, b: str, emb_model=None) -> float:
    if emb_model:
        try:
            import numpy as np
            vec_a = emb_model.embed(a)
            vec_b = emb_model.embed(b)
            
            # Ensure vectors are valid (not empty or None)
            if not vec_a or not vec_b:
                 return SequenceMatcher(None, _normalize_text(a), _normalize_text(b)).ratio()

            # Convert to numpy arrays for calculation
            va = np.array(vec_a, dtype=float)
            vb = np.array(vec_b, dtype=float)
            
            na = np.linalg.norm(va)
            nb = np.linalg.norm(vb)
            
            if na == 0 or nb == 0:
                 return SequenceMatcher(None, _normalize_text(a), _normalize_text(b)).ratio()
            
            return float(np.dot(va, vb) / (na * nb))
        except Exception as e:
            print(f"Embedding similarity error: {e}")
            # Fallback to string matching
            return SequenceMatcher(None, _normalize_text(a), _normalize_text(b)).ratio()
            
    return SequenceMatcher(None, _normalize_text(a), _normalize_text(b)).ratio()

def _check_evidence(pred_sentence: str, supporting_sentence: str, emb_model=None) -> bool:
    # Check if the predicted supporting sentence matches the ground truth supporting sentence
    # We use a threshold of 0.8 for fuzzy matching
    return _sim(pred_sentence, supporting_sentence, emb_model) >= 0.8

def answer_and_score(report_text: str, quiz_bank: List[Dict[str, Any]], llm_client=None, answer_prompt_template=None, emb_model=None) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    by_tag = {}
    details = []
    total = len(quiz_bank)
    answerable_count = 0
    acc_sum = 0.0
    evidence_hits = 0
    
    # For scoring weights
    # lambda1 = 0.35 # Answerable
    # lambda2 = 0.35 # Accuracy
    # lambda3 = 0.2  # Evidence
    # lambda4 = 0.1  # Conflict (placeholder for now)

    for item in quiz_bank:
        q = item.get("question", "")
        std = item.get("answer", "")
        std_support = (item.get("supporting_sentences") or [""])[0]
        tag = (item.get("topic_tags") or ["definition"])[0]
        
        pred_answer = "No relevant content found."
        pred_support = ""
        confidence = 0.0
        
        if llm_client:
            # Use LLM to answer
            prompt = (answer_prompt_template or "{QUESTION}").replace("{QUESTION}", q).replace("{REPORT_TEXT}", report_text[:15000]) # Truncate if too long
            try:
                output = llm_client(prompt)
                if isinstance(output, str):
                    match = re.search(r"```json\s*(.*?)\s*```", output, re.DOTALL)
                    if match:
                        output = match.group(1)
                    try:
                        resp = json.loads(output)
                        pred_answer = resp.get("answer", "No relevant content found.")
                        pred_support = resp.get("supporting_sentence", "")
                        confidence = float(resp.get("confidence", 0.0))
                    except:
                        pred_answer = output.strip()
                else:
                     # Handle if client returns object
                    pred_answer = output.get("answer", "No relevant content found.")
                    pred_support = output.get("supporting_sentence", "")
            except Exception:
                pass
        else:
            # Heuristic fallback (same document, so exact match should work for Answerability test)
             if _normalize_text(std) in _normalize_text(report_text):
                pred_answer = std
                pred_support = std_support

        is_answerable = 1 if "no relevant content found" not in _normalize_text(pred_answer) else 0
        
        # Accuracy Score
        sim_score = _sim(pred_answer, std, emb_model)
        acc_score = 0.0
        if sim_score >= 0.85:
            acc_score = 1.0
        elif sim_score >= 0.75:
            acc_score = 0.5
            
        # Evidence Score
        evidence_score = 0.0
        if is_answerable and pred_support:
            if _check_evidence(pred_support, std_support, emb_model):
                evidence_score = 1.0
            # Also give credit if the answer itself is found verbatim in the text (for heuristic mode)
            elif not llm_client and std_support in report_text:
                 evidence_score = 1.0

        answerable_count += is_answerable
        acc_sum += acc_score
        evidence_hits += evidence_score
        
        by_tag[tag] = by_tag.get(tag, {"count": 0, "acc_sum": 0.0, "evidence_sum": 0.0})
        by_tag[tag]["count"] += 1
        by_tag[tag]["acc_sum"] += acc_score
        by_tag[tag]["evidence_sum"] += evidence_score
        
        details.append({
            "question": q,
            "std_answer": std,
            "pred_answer": pred_answer,
            "std_support": std_support,
            "pred_support": pred_support,
            "acc_score": acc_score,
            "evidence_score": evidence_score,
            "tag": tag
        })

    answerable_ratio = (answerable_count / total) if total else 0.0
    accuracy = (acc_sum / total) if total else 0.0 # This is average accuracy over ALL questions (0 if unanswerable)
    evidence_coverage = (evidence_hits / answerable_count) if answerable_count else 0.0
    
    # Calculate Overall QuizScore
    # Formula: QuizScore = λ1*Answerable + λ2*Accuracy
    quiz_score = (0.25 * answerable_ratio) + (0.75 * accuracy)
    
    tag_stats = {
        t: {
            "accuracy": v["acc_sum"] / v["count"] if v["count"] else 0.0,
            "evidence": v["evidence_sum"] / v["count"] if v["count"] else 0.0
        } 
        for t, v in by_tag.items()
    }
    
    stats = {
        "AnswerableRatio": answerable_ratio,
        "Accuracy": accuracy,
        "EvidenceCoverage": evidence_coverage,
        "OverallScore": quiz_score,
        "ByTag": tag_stats
    }
    return stats, details
