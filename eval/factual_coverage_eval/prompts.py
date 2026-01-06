QGEN_PROMPT = (
    "You are a rigorous quiz constructor evaluating a report on Sustainable Development Goals (SDGs).\n"
    "Given the following paragraph, generate up to {K} high-quality Q&A pairs based on the following blueprint:\n"
    "1. Definition: Terms, units, versions (e.g., 'What is the unit for indicator X?').\n"
    "2. Dataset: Data sources, time ranges, spatial resolution (e.g., 'Which dataset is used for...').\n"
    "3. Method: Formulas, models, parameters, validation metrics (e.g., R², error rates).\n"
    "4. Indicator Value: Specific values or rates for a country/year (e.g., 'What was the value in 2020?').\n"
    "5. Trend/Comparison: Trends over time or comparisons between regions.\n"
    "6. Limitation: Data gaps, uncertainties, biases.\n\n"
    "Requirements:\n"
    "- Each question MUST be answerable using ONLY the provided paragraph.\n"
    "- Answers must be extracted verbatim or be a concise summary fully supported by the text.\n"
    "- Classify each question into one of the blueprint categories.\n"
    "- Avoid vague questions; be specific about entities, years, and metrics.\n\n"
    "Paragraph:\n\"{SEGMENT_TEXT}\"\n\n"
    "Output JSON (array of objects):\n"
    "[{{\"question\": \"...\", \"answer\": \"...\", \"category\": \"Definition|Dataset|Method|Value|Trend|Limitation\"}}]"
)

SENTENCE_PICK_PROMPT = (
    "From the paragraph below, return the single sentence that best provides evidence for the answer: \"{ANSWER}\".\n"
    "Return ONLY the sentence verbatim from the text.\n\n"
    "Paragraph:\n"
    "\"{SEGMENT_TEXT}\""
)

ANSWER_PROMPT = (
    "You are an expert evaluator for SDG reports. Your task is to answer the following question based ONLY on the provided Report Text.\n\n"
    "Question: {QUESTION}\n\n"
    "Report Text:\n\"\"\"\n{REPORT_TEXT}\n\"\"\"\n\n"
    "Instructions:\n"
    "1. Search the report text for the answer.\n"
    "2. If the answer is found, extract it concisely.\n"
    "3. Identify the exact supporting sentence (evidence) from the text.\n"
    "4. Provide a confidence score (0.0 to 1.0).\n"
    "5. If the answer is NOT found in the text, output \"No relevant content found.\"\n\n"
    "Output JSON:\n"
    "{{\"answer\": \"...\", \"supporting_sentence\": \"...\", \"confidence\": 0.0-1.0}}\n"
    "OR\n"
    "{{\"answer\": \"No relevant content found.\"}}"
)
