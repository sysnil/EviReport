#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone Internal RAG Retrieval Tool
- Uses ragflow_api.RAGFlowAPI for retrieval
- Supports Chinese/English datasets
"""

import os
import re
import sys
from typing import Tuple, List

# Add current directory to path if needed
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

from ragflow_api import RAGFlowAPI
from config import RAGFLOW_API_KEY, RAGFLOW_BASE_URL, DATASET_IDS_ZH, DATASET_IDS_EN

_rag_api = RAGFlowAPI(RAGFLOW_API_KEY, base_url=RAGFLOW_BASE_URL)

def _is_english(text: str) -> bool:
    return bool(re.search(r'[A-Za-z]', text))

def find_context(query: str) -> Tuple[str, List[dict]]:
    """Retrieve from Chinese datasets, return concatenated content and reference list."""
    content, reference_list = _rag_api.retrieve_chunks(query, dataset_ids=DATASET_IDS_ZH, max_chunks=6)
    return content, reference_list

def find_context_en(query: str) -> Tuple[str, List[dict]]:
    """Retrieve from English datasets, return concatenated content and reference list."""
    # Note: Using DATASET_IDS_ZH for now as in original code, but should probably be DATASET_IDS_EN if available
    # If DATASET_IDS_EN is empty, fallback to ZH or handle accordingly
    ids = DATASET_IDS_EN if DATASET_IDS_EN and DATASET_IDS_EN != [''] else DATASET_IDS_ZH
    content, reference_list = _rag_api.retrieve_chunks(query, dataset_ids=ids, max_chunks=6)
    return content, reference_list

def retrieve_internal_rag(query: str) -> Tuple[str, List[dict]]:
    """Dispatch to Chinese/English datasets based on language."""
    if _is_english(query):
        return find_context_en(query)
    return find_context(query)
