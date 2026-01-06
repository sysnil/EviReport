# Fact Accuracy Evaluation

This directory contains the logic for evaluating the factual accuracy of generated reports. It supports extracting factual claims from a report, verifying them against internal RAG systems or web search, and generating evaluation metrics.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure Environment Variables:
   Set the following environment variables (or modify `config.py`):
   - `GPT4_API_KEY`: API Key for GPT-4 (used for fact extraction).
   - `QWEN_API_KEY` or `DASHSCOPE_API_KEY`: API Key for Qwen (used for verification).
   - `RAGFLOW_API_KEY`: API Key for RAGFlow (if using internal RAG).
   - `RAGFLOW_BASE_URL`: Base URL for RAGFlow (default: `http://localhost:9380`).
   - `DATASET_IDS_ZH`: Comma-separated dataset IDs for Chinese RAG.
   - `DATASET_IDS_EN`: Comma-separated dataset IDs for English RAG.

## Usage

### 1. Evaluate a Report

To evaluate a single Markdown report:

```bash
python report_fact_evaluator.py --report /path/to/report.md --output ./results/evaluation.json
```

**Arguments:**
- `--report`, `-r`: Path to the input Markdown report file (Required).
- `--output`, `-o`: Path to the output JSON result file (Default: `./result/fact_eval_results.json`).
- `--references`, `-R`: Optional path to a reference dictionary JSON file. If provided, facts are first checked against these references.
- `--llm-only`: If set, disables RAG and Reference checking, using only LLM + Web Search for verification.
- `--fact-api-key`: Optional API key override for the verifier.

**Output:**
The script generates two files:
- `evaluation_YYYYMMDD_HHMMSS.json`: Detailed JSON results including every fact, its verification status, confidence, and reasoning.
- `evaluation_YYYYMMDD_HHMMSS.txt`: A human-readable summary text file.

### 2. Batch Visualization

If you have multiple evaluation results organized in folders (e.g., comparing different methods or runs), you can use `visualize_results.py` to generate summary charts.

```bash
python visualize_results.py --base-dir ./results --folders 1 2 3
```

**Arguments:**
- `--base-dir`: Base directory containing result subfolders.
- `--folders`: List of subfolder names to include in the visualization.
- `--img`: Output directory for generated images.
- `--csv`: Output directory for summary CSV.

## File Structure

- `config.py`: Configuration and environment variable loading.
- `report_fact_evaluator.py`: Main entry point. Orchestrates extraction, verification, and reporting.
- `eval_fact_extractor.py`: Extracts verifiable factual claims from Markdown text using LLM.
- `content_quality_evaluator.py`: Core logic for verifying facts using RAG and Web Search.
- `internal_rag.py`: Interface for internal RAG retrieval (supports language dispatch).
- `ragflow_api.py`: API client for RAGFlow.
- `visualize_results.py`: Tool for visualizing and aggregating evaluation metrics.
