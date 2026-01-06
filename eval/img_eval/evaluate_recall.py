
import json
import os
import re
import argparse
import sys

# Fixed path for the dataset
DATASET_PATH = "./example_data_paths.jsonl"

def load_dataset(dataset_path):
    if not os.path.exists(dataset_path):
        print(f"Error: Dataset file {dataset_path} not found.")
        sys.exit(1)
        
    data_map = {}
    with open(dataset_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
                data_map[item["id"]] = item
            except Exception as e:
                print(f"Warning: Failed to parse line in dataset: {e}")
                continue
    return data_map

def extract_images_from_markdown(md_path):
    if not os.path.exists(md_path):
        print(f"Error: Report file {md_path} not found.")
        return []
        
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Regex for ![alt](path)
    pattern = r'!\[.*?\]\((.*?)\)'
    matches = re.findall(pattern, content)
    
    # Clean paths (strip whitespace)
    paths = [m.strip() for m in matches]
    return paths

def main():
    parser = argparse.ArgumentParser(description="Evaluate image recall for a single report.")
    parser.add_argument("--id", type=int, required=True, help="Question ID")
    parser.add_argument("--md_path", type=str, required=True, help="Path to the markdown report")
    parser.add_argument("--output_jsonl", type=str, required=True, help="Path to output result JSONL file")
    
    args = parser.parse_args()
    
    # 1. Load dataset
    data_map = load_dataset(DATASET_PATH)
    
    if args.id not in data_map:
        print(f"Error: ID {args.id} not found in dataset {DATASET_PATH}")
        sys.exit(1)
        
    gold_item = data_map[args.id]
    gold_paths = set(gold_item.get("gold_image_paths", []))
    
    # 2. Extract images from report
    report_paths = extract_images_from_markdown(args.md_path)
    report_paths_set = set(report_paths)
    
    # 3. Calculate metrics
    retrieved_correct = report_paths_set.intersection(gold_paths)
    
    recall = len(retrieved_correct) / len(gold_paths) if len(gold_paths) > 0 else 0.0
    precision = len(retrieved_correct) / len(report_paths_set) if len(report_paths_set) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    
    # 4. Construct result
    result = {
        "id": args.id,
        "question": gold_item.get("question", ""),
        "md_path": args.md_path,
        "recall": recall,
        "precision": precision,
        "f1": f1,
        "gold_count": len(gold_paths),
        "retrieved_count": len(report_paths_set),
        "matched_count": len(retrieved_correct),
        "missed_paths": list(gold_paths - report_paths_set),
        "matched_paths": list(retrieved_correct),
        "all_retrieved_paths": list(report_paths_set)
    }
    
    # 5. Append to output file
    # Ensure directory exists
    os.makedirs(os.path.dirname(os.path.abspath(args.output_jsonl)), exist_ok=True)
    
    with open(args.output_jsonl, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")
        
    print(f"Result for ID {args.id} appended to {args.output_jsonl}")
    print(f"Recall: {recall:.2%}, Precision: {precision:.2%}")

if __name__ == "__main__":
    main()
