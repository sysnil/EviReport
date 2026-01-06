# EviReport: Evidence-Tracked Long-Form Report Generation & Evaluation

**EviReport** is an evidence-grounded workflow designed for generating long-form analytical reports (e.g., SDG-style reports) from heterogeneous sources such as papers, official documents, tables, and figures.

![Framework Overview](assets/framework.png)

## 🌟 Key Features

- **Graph-Enhanced Hybrid Retrieval**: Recalls relevant subgraphs and entities to serve as traceable evidence.
- **Two-Stage Hierarchical Planning**: Uses a high-level outline planner followed by detailed content structuring.
- **Iterative Generation Loop**: Combines retrieval, fact extraction, draft writing, and integrity checking.
- **Self-Correction**: Triggers append-query refinement when key information is missing during generation.
- **Reliability**: Improves factual completeness and quantitative reliability while ensuring evidence traceability.

---

## 📂 Directory Structure

```text
EviReport/
├── EviReportBench/           # Benchmark dataset (Reports, PDFs, Images)
│   ├── selected_reports/     # Curated reports for evaluation
│   └── assets/               # Auxiliary benchmark assets
├── eval/                     # Evaluation Suite
│   ├── fact_accuracy_eval/   # Fact extraction & hallucination detection
│   ├── factual_coverage_eval/# Content coverage & quiz-based evaluation
│   └── img_eval/             # Image recall & relevance evaluation
└── README.md
```

---

## 🛠️ Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-repo/EviReport.git
   cd EviReport
   ```

2. **Install Dependencies**
   Each evaluation module has specific requirements.
   ```bash
   pip install -r eval/fact_accuracy_eval/requirements.txt
   ```

3. **Configure Environment Variables**
   Create a `.env` file or export the following keys:
   ```bash
   # LLM Services (Required for Evaluation)
   export QWEN_API_KEY="sk-..."          # Alibaba Qwen (Recommended)
   export GPT4_API_KEY="sk-..."          # OpenAI GPT-4 (Optional)

   # Internal RAG (Optional, for Fact Verification)
   export RAGFLOW_API_KEY="ragflow-..."
   export RAGFLOW_BASE_URL="http://localhost:9380"
   ```

---

## 📊 Evaluation Modules

EviReport includes a comprehensive evaluation suite to assess report quality across multiple dimensions.

### 1. Fact Accuracy Evaluation (`eval/fact_accuracy_eval`)
Evaluates trustworthiness by extracting factual claims and verifying them against external knowledge (RAG or Web Search).

- **Core Functions**: Fact Extraction, Hallucination Detection, Source Verification.
- **Usage**:
  ```bash
  cd eval/fact_accuracy_eval
  python report_fact_evaluator.py --report /path/to/report.md --output ./results/fact_eval.json
  ```
  See [eval/fact_accuracy_eval/README.md](eval/fact_accuracy_eval/README.md) for details.

### 2. Factual Coverage Evaluation (`eval/factual_coverage_eval`)
Measures information completeness by generating a quiz (Q&A pairs) from the report content and testing if the questions can be accurately answered.

- **Modes**:
  - `generate`: Create a quiz bank from the report.
  - `evaluate`: Test the report against an existing quiz bank.
  - `self-eval`: Generate and immediately evaluate (tests internal consistency).
- **Usage**:
  ```bash
  cd eval/factual_coverage_eval
  python main.py --md "/path/to/report.md" --out_dir ./results --mode self-eval --use_llm
  ```

### 3. Image Evaluation (`eval/img_eval`)
Assesses the recall and relevance of multi-modal evidence (charts, figures) included in the report compared to ground truth documents.

---

## 📚 EviReportBench

Located in `EviReportBench/`, this dataset serves as the ground truth for evaluating long-form scientific reporting capabilities.

- **Structure**:
  - `selected_reports/`: Contains topic-specific folders (e.g., "Global Farmland Change").
  - Each folder includes:
    - `*.md`: The generated markdown report.
    - `*_zh.pdf`: The original reference PDF.
    - `images/`: Associated figures and charts.

