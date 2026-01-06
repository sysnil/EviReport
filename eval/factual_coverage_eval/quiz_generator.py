from typing import List, Dict, Any, Optional, Tuple
import math
import json
import re

def _normalize_text(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).lower()).strip()

def _seg_key(seg: Dict[str, Any]) -> Tuple[str, str, int]:
    doc_id = str(seg.get("meta", {}).get("doc_id", ""))
    section = str(seg.get("meta", {}).get("section", ""))
    txt = str(seg.get("text", ""))
    return (doc_id, section, hash(txt))

def _token_count(s: str) -> int:
    return len(_normalize_text(s).split())

def _string_match(ans: str, paragraph: str) -> bool:
    a = _normalize_text(ans)
    p = _normalize_text(paragraph)
    return a in p

def _semantic_score(ans: str, sentence: str, emb_model=None) -> float:
    if emb_model is None:
        from difflib import SequenceMatcher
        return SequenceMatcher(None, _normalize_text(ans), _normalize_text(sentence)).ratio()
    try:
        va = emb_model.embed(ans)
        vs = emb_model.embed(sentence)
        if va is None or vs is None:
            from difflib import SequenceMatcher
            return SequenceMatcher(None, _normalize_text(ans), _normalize_text(sentence)).ratio()
        import numpy as np
        va = np.array(va, dtype=float)
        vs = np.array(vs, dtype=float)
        na = np.linalg.norm(va)
        ns = np.linalg.norm(vs)
        if na == 0 or ns == 0:
            from difflib import SequenceMatcher
            return SequenceMatcher(None, _normalize_text(ans), _normalize_text(sentence)).ratio()
        return float(np.dot(va, vs) / (na * ns))
    except Exception:
        from difflib import SequenceMatcher
        return SequenceMatcher(None, _normalize_text(ans), _normalize_text(sentence)).ratio()

def _split_sentences(paragraph: str) -> List[str]:
    s = paragraph
    s = s.replace("。", ".").replace("！", ".").replace("？", ".")
    parts = [p.strip() for p in re.split(r"[\.!?]\s*", s) if p.strip()]
    return parts

def _best_sentence(paragraph: str, ans: str) -> str:
    sentences = _split_sentences(paragraph)
    if not sentences:
        return paragraph.strip()
    scores = [(s, _semantic_score(ans, s)) for s in sentences]
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[0][0]

def _tag_question(q: str, category: Optional[str] = None) -> str:
    if category and category in ["Definition", "Dataset", "Method", "Value", "Trend", "Limitation"]:
        return category.lower()
    qn = _normalize_text(q)
    if any(k in qn for k in ["define", "definition", "是什么", "什么是", "定义"]):
        return "definition"
    if any(k in qn for k in ["method", "方法", "如何", "怎么", "流程", "formula", "equation"]):
        return "method"
    if any(k in qn for k in ["dataset", "数据集", "数据来源", "data", "source"]):
        return "dataset"
    if any(k in qn for k in ["metric", "指标", "value", "rate", "percentage", "数值", "多少"]):
        return "value"
    if any(k in qn for k in ["trend", "变化", "趋势", "increase", "decrease", "change"]):
        return "trend"
    if any(k in qn for k in ["limit", "gap", "bias", "uncertainty", "局限", "缺口"]):
        return "limitation"
    if any(k in qn for k in ["compare", "comparison", "相比", "比较", "vs"]):
        return "trend" # Treat comparison as trend/comparison
    return "definition"

def _difficulty(q: str, a: str, category: str) -> str:
    if category == "value":
        return "easy"
    if category in ["method", "dataset"]:
        return "medium"
    if category in ["trend", "limitation"]:
        return "hard"
    
    qn = _normalize_text(q)
    an = _normalize_text(a)
    if re.search(r"\b\d{4}\b", an) or re.search(r"\b\d+\b", an) or any(k in qn for k in ["年份", "时间", "数值"]):
        return "easy"
    if any(k in qn for k in ["方法", "公式", "指标", "scope", "范围"]):
        return "medium"
    if any(k in qn for k in ["比较", "对比", "边界", "局限", "异常"]):
        return "hard"
    return "medium"

def _materialize_item(qa: Dict[str, str], seg: Dict[str, Any], emb_model=None) -> Dict[str, Any]:
    q = str(qa.get("question", "")).strip()
    a = str(qa.get("answer", "")).strip()
    cat = str(qa.get("category", "")).strip()
    
    span_sentence = _best_sentence(seg["text"], a)
    idx = _normalize_text(seg["text"]).find(_normalize_text(a))
    if idx < 0:
        idx = _normalize_text(seg["text"]).find(_normalize_text(span_sentence))
    start = max(idx, 0)
    end = start + len(span_sentence)
    
    category = _tag_question(q, cat)
    
    item = {
        "question": q,
        "answer": a,
        "category": category,
        "source_span": {
            "doc_id": str(seg.get("meta", {}).get("doc_id", "")),
            "section": str(seg.get("meta", {}).get("section", "")),
            "segment_id": str(seg.get("meta", {}).get("segment_id", "")),
            "char_start": int(start),
            "char_end": int(end),
        },
        "supporting_sentences": [span_sentence],
        "difficulty": _difficulty(q, a, category),
        "topic_tags": [category],
        "validation": {
            "string_match": _string_match(a, seg["text"]),
            "semantic_score": _semantic_score(a, span_sentence, emb_model),
            "passed": True,
        },
    }
    return item

def _validate_qa(qa: Dict[str, str], paragraph: str, emb_model=None, tau_sem: float = 0.85, max_tokens: int = 40) -> Tuple[bool, Dict[str, Any]]:
    q = str(qa.get("question", "")).strip()
    a = str(qa.get("answer", "")).strip()
    if not q or not a:
        return False, {"reason": "empty"}
    if _token_count(a) > max_tokens:
        return False, {"reason": "long_answer"}
    if not _string_match(a, paragraph):
        sent = _best_sentence(paragraph, a)
        sim = _semantic_score(a, sent, emb_model)
        if sim < tau_sem:
            return False, {"reason": "semantic_low", "score": sim}
    return True, {"reason": "ok"}

def _reuse_ratio(processed: set, segments: List[Dict[str, Any]]) -> float:
    if not segments:
        return 0.0
    return len(processed) / max(len(segments), 1)

def _question_vec(q: str, emb_model=None):
    if emb_model is None:
        from difflib import SequenceMatcher
        return _normalize_text(q)
    try:
        return emb_model.embed(q)
    except Exception:
        return _normalize_text(q)

def _similarity(a, b, emb_model=None) -> float:
    if emb_model is None or not isinstance(a, (list, tuple)) or not isinstance(b, (list, tuple)):
        from difflib import SequenceMatcher
        return SequenceMatcher(None, str(a), str(b)).ratio()
    import numpy as np
    va = np.array(a, dtype=float)
    vb = np.array(b, dtype=float)
    na = np.linalg.norm(va)
    nb = np.linalg.norm(vb)
    if na == 0 or nb == 0:
        from difflib import SequenceMatcher
        return SequenceMatcher(None, str(a), str(b)).ratio()
    return float(np.dot(va, vb) / (na * nb))

def _topic_relevance(seg_text: str, target_mix: Dict[str, int], current_mix: Dict[str, int]) -> float:
    tags = ["definition", "method", "dataset", "value", "trend", "limitation"]
    t = "definition"
    tn = _normalize_text(seg_text)
    if any(k in tn for k in ["方法", "method", "如何", "formula"]):
        t = "method"
    elif any(k in tn for k in ["数据", "dataset", "data"]):
        t = "dataset"
    elif any(k in tn for k in ["指标", "metric", "value", "rate"]):
        t = "value"
    elif any(k in tn for k in ["趋势", "trend", "change", "comparison"]):
        t = "trend"
    elif any(k in tn for k in ["limit", "gap", "bias", "uncertainty"]):
        t = "limitation"
        
    need = target_mix.get(t, 1)
    have = current_mix.get(t, 0)
    return 1.0 + max(0.0, (need - have) / max(need, 1))

def _sample_segments(segments: List[Dict[str, Any]], qt: float, processed: set, results: List[Dict[str, Any]], emb_model=None, alpha=0.6, beta=0.2, gamma=0.2, top_n: int = 10) -> List[Dict[str, Any]]:
    existing_qs = [r.get("question", "") for r in results]
    existing_vecs = [(_question_vec(q, emb_model)) for q in existing_qs]
    
    # Blueprint distribution: 20% Definition, 20% Method, 20% Dataset, 20% Value, 20% Trend/Limitation
    target_mix = {
        "definition": 20, 
        "method": 20, 
        "dataset": 20, 
        "value": 20, 
        "trend": 15,
        "limitation": 5
    }
    current_mix = {t: 0 for t in target_mix}
    for r in results:
        for tag in r.get("topic_tags", []):
            if tag in current_mix:
                current_mix[tag] += 1
                
    scored = []
    for seg in segments:
        if _seg_key(seg) in processed:
            continue
        qv = float(seg.get("quality_score", 0.0))
        if qv < qt:
            continue
        novelty = 1.0
        if existing_vecs:
            qvec = _question_vec(seg.get("text", ""), emb_model)
            sims = []
            for ev in existing_vecs:
                sims.append(_similarity(qvec, ev, emb_model))
            novelty = 1.0 - (sum(sims) / max(len(sims), 1))
        topic_rel = _topic_relevance(seg.get("text", ""), target_mix, current_mix)
        priority = alpha * qv + beta * novelty + gamma * topic_rel
        scored.append((priority, seg))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [s for _, s in scored[:top_n]]

def _llm_qgen(paragraph: str, K: int, llm_client=None, prompt_template: Optional[str] = None) -> List[Dict[str, str]]:
    if llm_client is None:
        return []
    tmpl = prompt_template or "[{\"question\": \"...\", \"answer\": \"...\", \"category\": \"...\"}]"
    try:
        text = tmpl.format(K=K, SEGMENT_TEXT=paragraph)
        print("quiz prompt: ", text)
    except Exception:
        # Fallback: if format fails (e.g. missing placeholders), use the raw template
        text = tmpl
        print("quiz prompt (fallback): ", text)
    try:
        output = llm_client(text)
        if isinstance(output, str):
            # Try to extract JSON from the output if it contains markdown code blocks
            match = re.search(r"```json\s*(.*?)\s*```", output, re.DOTALL)
            if match:
                output = match.group(1)
            arr = json.loads(output)
        else:
            arr = output
        cands = []
        if isinstance(arr, list):
            for it in arr:
                q = str(it.get("question", "")).strip()
                a = str(it.get("answer", "")).strip()
                cat = str(it.get("category", "")).strip()
                if q and a:
                    cands.append({"question": q, "answer": a, "category": cat})
        if cands:
            return cands[:max(0, K)]
        # fallback to heuristics when model returns empty
        return _heuristic_qgen(paragraph, K)
    except Exception:
        return _heuristic_qgen(paragraph, K)

def _heuristic_qgen(paragraph: str, K: int) -> List[Dict[str, str]]:
    sents = _split_sentences(paragraph)
    pairs: List[Dict[str, str]] = []
    seen_q = set()
    # acronym: "Full Name (ACRO)"
    for s in sents:
        for m in re.finditer(r"([A-Za-z][A-Za-z \-]{2,})\s*\(([A-Z]{2,})\)", s):
            full = m.group(1).strip()
            acro = m.group(2).strip()
            q = f"What does {acro} stand for?"
            a = full
            if q not in seen_q:
                seen_q.add(q)
                pairs.append({"question": q, "answer": a})
                if len(pairs) >= K:
                    return pairs
    # English definition: "X is Y"
    for s in sents:
        m = re.search(r"([A-Za-z][A-Za-z \-]{2,})\s+is\s+([^\.]{3,100})", s)
        if m:
            x = m.group(1).strip()
            y = m.group(2).strip()
            if _token_count(y) <= 20:
                q = f"What is {x}?"
                a = y
                if q not in seen_q:
                    seen_q.add(q)
                    pairs.append({"question": q, "answer": a})
                    if len(pairs) >= K:
                        return pairs
    # Chinese definition: "X is Y"
    for s in sents:
        # Simple heuristic for Chinese "X is Y" pattern (X是Y)
        m = re.search(r"([^，。]{2,10})是([^，。]{3,20})", s)
        if m:
            x = m.group(1).strip()
            y = m.group(2).strip()
            q = f"什么是{x}?"
            a = y
            if q not in seen_q:
                seen_q.add(q)
                pairs.append({"question": q, "answer": a})
                if len(pairs) >= K:
                    return pairs
    return pairs

def build_quiz_bank(
    segments: List[Dict[str, Any]],
    N: int = 40,
    k: int = 4,
    m: int = 12,
    quality_threshold_init: float = 0.7,
    emb_model=None,
    llm_client=None,
    prompt_template: Optional[str] = None,
    validators: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Builds a quiz bank from the given segments.
    
    Args:
        segments: List of text segments.
        N: Target number of questions.
        k: Max questions per segment.
        m: Max attempts (iterations).
        quality_threshold_init: Initial quality threshold for segments.
        emb_model: Embedding model wrapper.
        llm_client: LLM client wrapper.
        prompt_template: Prompt template for Q&A generation.
        validators: Validation parameters.
        
    Returns:
        Tuple of (list of questions, stats dict).
    """
    validators = validators or {}
    tau_sem_phase1 = validators.get("tau_sem_phase1", 0.85)
    tau_sem_phase2 = validators.get("tau_sem_phase2", 0.80)
    max_answer_tokens = validators.get("max_answer_tokens", 40)
    
    results: List[Dict[str, Any]] = []
    processed_segments = set()
    qt = quality_threshold_init
    
    # Phase 1: Generate from high-quality segments
    attempts = 0
    while len(results) < N and attempts < m:
        cands = _sample_segments(segments, qt, processed_segments, results, emb_model)
        if not cands:
            # Lower threshold if ran out of candidates
            qt = max(0.1, qt - 0.1)
            cands = _sample_segments(segments, qt, processed_segments, results, emb_model)
        
        if not cands:
            break
            
        for seg in cands:
            if len(results) >= N:
                break
            
            _seg_k = _seg_key(seg)
            processed_segments.add(_seg_k)
            
            # Generate
            raw_qa = _llm_qgen(seg["text"], k, llm_client, prompt_template)
            
            # Validate
            valid_qa = []
            for qa in raw_qa:
                ok, reason = _validate_qa(qa, seg["text"], emb_model, tau_sem_phase1, max_answer_tokens)
                if ok:
                    valid_qa.append(qa)
            
            # Materialize
            for qa in valid_qa:
                item = _materialize_item(qa, seg, emb_model)
                results.append(item)
                if len(results) >= N:
                    break
        attempts += 1

    # Phase 2: Reuse successful segments if needed
    if len(results) < N:
        pass # Could implement re-scanning successful segments with lower threshold or different prompt

    stats = {
        "total_questions": len(results),
        "processed_segments": len(processed_segments),
        "final_quality_threshold": qt,
        "attempts": attempts
    }
    return results, stats
