# Local LLM Website Generator

A Python benchmarking project that uses [Ollama](https://ollama.com/) to generate complete, responsive single-file websites from structured prompts. Generated HTML is saved under `outputs/`, paired with the prompt used for that generation, and opened automatically in the default browser.

The project also records generation runtime and model throughput data for comparing local language models.

## Features

- Generates standalone HTML, CSS, and JavaScript with local Ollama models
- Uses prompt data from `prompt.json`
- Saves each generated website in a timestamp-free, numbered output directory
- Opens the generated `index.html` in the system browser
- Saves a full-page `screenshot.png` beside each generated `index.html`
- Benchmarks multiple Ollama models and appends results to `bench_res.csv`
- Tracks generation time and Ollama token metrics

## Project Structure

```text
main.py          Website generation entry point
benchmark.py     Multi-model benchmark runner
metrics.py       Generation and Ollama metric collection
prompt.json      Website prompt specifications
outputs/         Generated HTML and source prompts
bench_res.csv    Benchmark results
```

## Requirements

- Windows or another system supported by Ollama
- Python 3.10 or newer
- [Ollama](https://ollama.com/) running locally
- The Python `ollama` package
- Google Chrome and the Python `playwright` package for screenshots

## Setup

Clone the repository and enter the project directory:

```powershell
git clone <your-repository-url>
cd <repository-directory>
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the Python packages:

```powershell
python -m pip install ollama playwright
```

Install Ollama, start the local service, and pull at least one model used by the project:

```powershell
ollama pull qwen2.5-coder:3b
```

## Generate a Website

Edit `model_name` and `promptNum` in `main.py`, then run:

```powershell
python main.py
```

`promptNum` is the zero-based index in `prompt.json`. For example, `promptNum = 5` selects the "Input Action Widget" prompt.

Each successful generation creates a directory such as:

```text
outputs/qwen2.5-coder_3b/Input Action Widget_1/
├── index.html
├── prompt.json
└── screenshot.png
```

The default browser opens the generated page automatically. Existing numbered directories are not overwritten.

Playwright captures the full page in headless Chrome using a 1440 × 900 viewport. Screenshot capture runs after the generation runtime is recorded. If capture fails, the generator reports the error and keeps the HTML and benchmark metrics.

## Run a Benchmark

Configure the models in the `MODELS` list in `benchmark.py`, then run:

```powershell
python benchmark.py
```

Each model is tested for the selected prompt set and the results are appended to `bench_res.csv`.

The CSV includes:

| Metric | Description |
| --- | --- |
| `model_name` | Ollama model used |
| `status` | `SUCCESS` or `FAILED` |
| `website_name` | Prompt website name |
| `model_load_time` | Ollama model load duration |
| `input_token_count` | Prompt evaluation token count |
| `num_generated_tokens` | Number of generated tokens |
| `eval_duration` | Model evaluation duration |
| `tokens_per_sec` | Generated tokens per second |
| `html_gen_time` | HTML generation time |
| `total_runtime` | Complete generation runtime |

## Prompt Format

Each entry in `prompt.json` contains:

```json
{
  "website_name": "Example Website",
  "html": "Describe the required page structure.",
  "style": "Describe the visual design.",
  "js": "Describe required interactions."
}
```

The generator combines the `html`, `style`, and `js` fields into the user prompt and asks the model to return only a fenced `html` code block.

## Notes

- Ollama must be running before calling `main.py` or `benchmark.py`.
- The model must be available locally; use `ollama pull <model-name>` when needed.
- Generated output quality and runtime vary significantly by model and available hardware.
- The repository ignores virtual environments, IDE folders, CSV benchmark output, and generated `outputs/`.
