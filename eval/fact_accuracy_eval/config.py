import os

# API Keys Configuration
# Prioritize environment variables, then fallback to defaults (if provided)
# It is recommended to set these in your environment or a .env file

# OpenAI Compatible API (for Quality Evaluation)
GPT4_API_KEY = os.getenv("GPT4_API_KEY", "")
GPT4_BASE_URL = os.getenv("GPT4_BASE_URL", "https://api.openai.com/v1")
GPT4_MODEL = os.getenv("GPT4_MODEL", "gpt-4")

# DashScope / Qwen API (for Fact Extraction and Web Search)
QWEN_API_KEY = os.getenv("QWEN_API_KEY", "") or os.getenv("DASHSCOPE_API_KEY", "")
QWEN_BASE_URL = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen-plus")

# RAGFlow API Configuration
RAGFLOW_API_KEY = os.getenv("RAGFLOW_API_KEY", "")
RAGFLOW_BASE_URL = os.getenv("RAGFLOW_BASE_URL", "http://localhost:5680")

# Dataset IDs for RAG (Optional)
DATASET_IDS_ZH = os.getenv("DATASET_IDS_ZH", "").split(",")
DATASET_IDS_EN = os.getenv("DATASET_IDS_EN", "").split(",")

# Other configurations
FACTS_MAX_PER_SECTION = int(os.getenv("FACTS_MAX_PER_SECTION", "10"))
