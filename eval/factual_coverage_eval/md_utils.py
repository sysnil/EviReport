import os
import re
from typing import List, Dict, Any

def read_md(path: str) -> str:
    """Reads a markdown file."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def _normalize(s: str) -> str:
    """Normalizes whitespace."""
    return re.sub(r"\s+", " ", s.strip())

def _quality_score(text: str) -> float:
    """Calculates a heuristic quality score for a text segment."""
    t = _normalize(text).lower()
    l = max(len(t), 1)
    len_score = min(l / 1200.0, 1.0)
    numeric = 1.0 if re.search(r"\b\d+\b", t) else 0.0
    # Check for keywords related to method, metric, etc. (supports English and Chinese)
    method_kw = 1.0 if any(k in t for k in ["method", "方法", "流程"]) else 0.0
    metric_kw = 1.0 if any(k in t for k in ["metric", "指标", "公式", "equation"]) else 0.0
    return max(0.0, min(1.0, 0.4*len_score + 0.2*numeric + 0.2*method_kw + 0.2*metric_kw))

def md_to_segments(md_path: str, min_len: int = 50) -> List[Dict[str, Any]]:
    """
    Parses markdown into segments based on section headers.
    A segment is defined as the content between headers (e.g., #, ##, ###).
    """
    text = read_md(md_path)
    lines = text.splitlines()
    doc_id = os.path.splitext(os.path.basename(md_path))[0]
    
    segments: List[Dict[str, Any]] = []
    current_section_title = "Introduction" # Default title for content before first header
    current_content: List[str] = []
    
    def flush():
        if not current_content:
            return
            
        # Join lines and normalize
        full_text = "\n".join(current_content).strip()
        
        # Skip if too short (unless it's a very short section, but usually we want substantial content)
        if len(full_text) < min_len:
            return

        segments.append({
            "text": full_text,
            "meta": {
                "doc_id": doc_id, 
                "section": current_section_title, 
                "segment_id": f"{doc_id}_{len(segments)}"
            },
            "quality_score": _quality_score(full_text)
        })
        
    for ln in lines:
        # Check for headers (e.g., # Title, ## Subtitle)
        # We treat any header level as a segment break to ensure granular context
        # Or we can restrict to just ## if specifically requested, but usually any header indicates a topic shift.
        # The user requested "split by md sections, # is main title, between two ## is a section"
        # This implies we should split on ANY header that denotes a new section.
        match = re.match(r"^(#{1,6})\s+(.*)", ln)
        if match:
            flush() # Save previous section content
            current_content = [] # Reset buffer
            current_section_title = _normalize(match.group(2))
            # We do NOT add the header line itself to the content body, 
            # but we use it as metadata.
        else:
            if ln.strip():
                current_content.append(ln)
            elif current_content: 
                 # If we hit an empty line, we keep it if we are inside a block, 
                 # but to keep text clean we might just ignore excessive newlines.
                 # For RAG/Quiz, preserving paragraph structure is good, but we are merging into one big block per section.
                 current_content.append(ln) 
    
    flush() # Flush the last section
    return segments

def load_text(path: str) -> str:
    """Loads text from a file (alias for read_md)."""
    return read_md(path)
