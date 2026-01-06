#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone Fact Extractor
- Extracts sections and facts from Markdown reports
- Uses DashScope compatible OpenAI Chat Completions interface
"""

import json
import os
import re
import time
import random
from typing import Dict, List
from openai import OpenAI
from config import FACTS_MAX_PER_SECTION, GPT4_API_KEY, QWEN_API_KEY, GPT4_BASE_URL

class EvalFactExtractor:
    def __init__(self, api_key: str = None, openai_apikey: str = None, max_facts_per_section: int = None):
        # Max facts per section (priority: argument > env > default 10)
        self.max_facts_per_section = int(os.getenv("FACTS_MAX_PER_SECTION", max_facts_per_section or FACTS_MAX_PER_SECTION))
        self.openai_apikey = openai_apikey or GPT4_API_KEY or os.getenv("OPENAI_API_KEY") or ""
        self.api_key = api_key or QWEN_API_KEY or os.getenv("DASHSCOPE_API_KEY") or ""
        self.client = None
        self.openai_client = None
        
        if self.api_key:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
            )
        if self.openai_apikey:
            self.openai_client = OpenAI(
                 api_key=self.openai_apikey,
                base_url=GPT4_BASE_URL
            )
        if not (self.client or self.openai_client):
            self.client = None
            print("Warning: No API Key detected (DASHSCOPE_API_KEY or QWEN_API_KEY). Using local heuristic fact extraction.")
        
        # Model consistent with existing logic
        self.model = os.getenv("FACT_EXTRACT_MODEL", "qwen-max")
        self.gpt_model = "gpt-4o"
        self.request_count = 0
        self.last_request_time = 0
        self.min_request_interval = 1.0

        # Section patterns
        self.section_patterns = {
            "title": r"^#\s+(.+)$",
            "section": r"^#{2,}\s+(.+)$"
        }

    def extract_sections(self, md_text: str) -> Dict[str, str]:
        sections = {}
        current_section = "Introduction"
        content = []

        for line in md_text.split('\n'):
            if re.match(r"^##\s+(.+)$", line):
                if content:
                    sections[current_section] = '\n'.join(content)
                current_section = re.match(r"^##\s+(.+)$", line).group(1).strip()
                content = []
            else:
                content.append(line)

        if content:
            sections[current_section] = '\n'.join(content)
        return sections

    def extract_facts_from_text(self, text: str, section_name: str = "Text") -> List[str]:
        if not text.strip():
            return []
        # Fallback to local extraction if no client available
        if not (self.client or self.openai_client):
            return self._extract_facts_locally(text, section_name)
            
        prompt = f"""### Introduction
Your task is to extract objective, verifiable factual claims from the following {section_name} section text. Focus on universal facts that can be independently verified, not study-specific methodologies or data descriptions.

### Instructions
- You should isolate your focus to real-world facts (e.g., facts about news, people, places, events, etc.).
- If a statement within an assistant’s response concerns something imaginative (e.g., what data and methods did the assistant use for writing), then you should not consider this a factual claim.
- For each factual claim that you list, another assistant will be tasked with fact-checking it by browsing the web to find evidence supporting or refuting the claim.
- Each claim that you list should be a single self-contained sentence, and replace pronouns or references with their actual terms.
- Extract ONLY objective, real-world facts that contain numerical data, percentages, statistics, and quantitative information.
- EXCLUDE: methodologies, data sources, technical procedures, model formulations, study-specific design choices.
- INCLUDE only statistical facts, historical trends with numbers, comparative data, standards/benchmarks, demographic/economic/environmental statistics.
- Replace pronouns with actual terms. List in order. Max {self.max_facts_per_section} facts.

### Example
- Examples to EXCLUDE:
  - "The analysis includes 433 cities with populations over 300,000."
  - "This study uses dataset X and method Y."
  - "Our report presents four SSP scenarios in Table 5-1."
  
### Formatting
Return a JSON list:
[
    "factual_claim_1",
    "factual_claim_2",
    ...
]

### Task
Text ({section_name}):
{text}

"""
# Please extract only objective, verifiable factual claims containing numerical data:
        try:
            current_time = time.time()
            gap = current_time - self.last_request_time
            if gap < self.min_request_interval:
                sleep_time = self.min_request_interval - gap + random.uniform(0.1, 0.5)
                time.sleep(sleep_time)
            self.last_request_time = time.time()
            self.request_count += 1

            client_to_use = self.openai_client if self.openai_client else self.client
            model_to_use = self.gpt_model if self.openai_client else self.model
            
            completion = client_to_use.chat.completions.create(
                model=model_to_use,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            result = completion.choices[0].message.content

            # Parse JSON or fallback to list extraction
            try:
                parsed = json.loads(result)
                if isinstance(parsed, list):
                    return [str(x).strip() for x in parsed if str(x).strip()][:self.max_facts_per_section]
                if isinstance(parsed, dict):
                    facts = parsed.get("facts", [])
                    if facts:
                        return facts[:self.max_facts_per_section]
            except json.JSONDecodeError:
                facts = []
                for line in result.split("\n"):
                    line = line.strip()
                    if line and (line.startswith('"') or line.startswith('-') or line.startswith('*')):
                        fact = re.sub(r'^["\-\*\s]+|["\s]+$', '', line)
                        if fact:
                            facts.append(fact)
                if facts:
                    return facts[:self.max_facts_per_section]
            # Fallback to local extraction if model result is unparsable
            return self._extract_facts_locally(text, section_name)
        except Exception as e:
            print(f"Error extracting facts: {e}")
            # Remote call failed -> Local fallback
            return self._extract_facts_locally(text, section_name)

    def extract_facts_from_report(self, report_file: str) -> List[str]:
        try:
            with open(report_file, 'r', encoding='utf-8') as f:
                md_content = f.read()
        except Exception as e:
            print(f"Failed to read report file: {e}")
            return []

        sections = self.extract_sections(md_content)
        all_facts: List[str] = []
        print(f"Extracting facts from report, found {len(sections)} sections...")

        for section_name, section_content in sections.items():
            if not section_content.strip():
                continue
            print(f"Processing section: {section_name}")
            # Remote priority -> Local fallback
            facts = self.extract_facts_from_text(section_content, section_name)
            for fact in facts:
                all_facts.append(f"[{section_name}] {fact}")
            print(f"Extracted {len(facts)} facts from section '{section_name}'")

        return all_facts

    def _extract_facts_locally(self, text: str, section_name: str = "Text") -> List[str]:
        """
        Local heuristic fact extraction:
        - Identify sentences containing numbers, percentages, years, etc.
        - Remove Markdown/noise
        - Return at most self.max_facts_per_section items
        """
        sentences = re.split(r'[。．.！？!?\n]+', text)
        candidates = []
        number_like = re.compile(
            r'(\d[\d,\.]*\s?(%|％)?)|'          # Numbers or percentages
            r'(20\d{2}|19\d{2})|'              # Years
            r'([一二三四五六七八九十百千万亿]+(?:人|元|吨|公里|千米|百分比|比例|倍|增长|下降))'  # Chinese quantifiers (kept for compatibility)
        )
        for s in sentences:
            s = s.strip()
            if not s:
                continue
            if number_like.search(s):
                s = re.sub(r'!\[.*?\]\(.*?\)', '', s)            # Images
                s = re.sub(r'\[.*?\]\(.*?\)', '', s)             # Links
                s = re.sub(r'`{1,3}.*?`{1,3}', '', s)            # Code
                s = re.sub(r'\s+', ' ', s).strip()
                # Skip methodology/process descriptions (heuristic)
                if re.search(r'(adopt|use|method|model|dataset|process|algorithm|workflow|采用|使用|方法|模型|数据集|处理|预处理|算法|流程)', s, re.IGNORECASE):
                    continue
                candidates.append(s)
        # Deduplicate and truncate
        seen = set()
        facts = []
        for c in candidates:
            if c not in seen:
                seen.add(c)
                facts.append(c)
            if len(facts) >= self.max_facts_per_section:
                break
        return facts
