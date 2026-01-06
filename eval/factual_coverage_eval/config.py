import os

# API Keys Configuration
# Prioritize environment variables, then fallback to defaults (if provided)
# It is recommended to set these in your environment or a .env file

# OpenAI Compatible API (for Quality Evaluation or Fallback)
GPT4_API_KEY = os.getenv("GPT4_API_KEY", "")
GPT4_BASE_URL = os.getenv("GPT4_BASE_URL", "https://api.openai.com/v1")
GPT4_MODEL = os.getenv("GPT4_MODEL", "gpt-4")

# DashScope / Qwen API (for Fact Extraction and Web Search)
QWEN_API_KEY = os.getenv("QWEN_API_KEY", "") or os.getenv("DASHSCOPE_API_KEY", "")
QWEN_BASE_URL = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen-plus")

# Other configurations
FACTS_MAX_PER_SECTION = int(os.getenv("FACTS_MAX_PER_SECTION", "10"))
