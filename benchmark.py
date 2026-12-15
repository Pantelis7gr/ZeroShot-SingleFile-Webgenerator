# benchmark.py
import csv
import json
from pathlib import Path
from main import generate_website
from metrics import GenerationStats





MODELS = [
    "qwen3:4b",
    "gemma4:e4b",
]

CSV_FILENAME = "bench_res.csv"

def main():
    with open("prompt.json", "r", encoding="utf-8") as f:
        prompts = json.load(f)

    for prompt_index, prompt in enumerate(prompts):
        website_name = prompt["website_name"]
        print("=" * 60)
        print("🚀 STARTING MULTI-MODEL BENCHMARK RUN FOR WEBSITE:", website_name)
        print("=" * 60 + "\n")

        results = []

        for model in MODELS:
            print("+" * 60)
            print(f"🚀 INITIATING RUN FOR: {model}")
            print("+" * 60)

            try:
                # 1. Run generation and return GenerationStats object
                stats = generate_website(model_name=model, promptNum=prompt_index)

                # 2. Store success record
                results.append(stats.to_dict(model_name=model, website_name=website_name, status="SUCCESS"))
                print(f"✅ Successfully completed metrics collection for {model}\n")

            except Exception as e:
                # 3. Store failure record if generation fails
                empty_stats = GenerationStats()
                results.append(empty_stats.to_dict(
                    model_name=model,
                    website_name=website_name,
                    status="FAILED"
                ))
                print(f"❌ Generation failed for model {model}: {e}\n")

        # 4. Batch save all results (successes + failures) to CSV after loop
        if results:
            file_path = Path(CSV_FILENAME)
            file_exists = file_path.exists()
            fieldnames = list(results[0].keys())

            with open(file_path, mode="a", newline="", encoding="utf-8") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                # Write header only if file is new or empty
                if not file_exists or file_path.stat().st_size == 0:
                    writer.writeheader()

                writer.writerows(results)

            print(f"✅ All models processed! Saved {len(results)} row(s) to '{CSV_FILENAME}'.")
if __name__ == "__main__":
    main()
