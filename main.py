import json
import time
from itertools import count
from pathlib import Path
import ollama
import webbrowser
import re
from metrics import GenerationStats


# =====================================================================
# THESIS VARIABLES (Tune these parameters to test different results!)
# =====================================================================


def capture_screenshot(index_path: Path) -> None:
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        print("Screenshot skipped. Install Playwright with `python -m pip install playwright`.")
        return

    screenshot_path = index_path.with_name("screenshot.png")
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", chromium_sandbox=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(index_path.resolve().as_uri(), timeout=15_000)
            page.screenshot(path=screenshot_path, full_page=True, timeout=15_000)
    except Error as error:
        print(f"Screenshot failed for {index_path}: {error}")
        return

    print(f"Saved screenshot to {screenshot_path}")


def generate_website(model_name: str, promptNum: int):

    start_time = time.time()
    stats = GenerationStats()
    #open the prompt.json file and read the prompts
    with open("prompt.json", "r") as f:
        prompts = json.load(f)
    user_prompt = prompts[promptNum]["html"] + prompts[promptNum]["style"] + prompts[promptNum]["js"]

    system_prompt = """
    You are an automated web generator. Build a complete, responsive, single-file HTML5 web app.
    Strict Rules:
    1. Put all CSS in <style> inside <head>, and all JS in <script> before </body>.
    2. No external local files. Use vanilla HTML/CSS/JS and inline SVGs for icons.
    3. Write 100% working code. Never use placeholders, "..." or "// TODO" comments.
    4. Do not include any conversational text.
    5. Output ONLY the code inside a single ```html block.
    """


    # Request structured JSON directly from Ollama
    response = ollama.chat(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.6, #keep a balance between creativity and reliability
    )

    end_time = time.time()
    stats.add_ollama_metrics(response)
    raw_output = response["message"]["content"]

    # Regex patterns
    html_pattern = r"```html\s*(.*?)```"

    # Search the response
    html_match = re.search(html_pattern, raw_output, re.DOTALL | re.IGNORECASE)
    # Extract the matched group (the code itself) and strip leading/trailing whitespace
    html_code = html_match.group(1).strip() if html_match else ""
    # Metadata recording for your thesis data
    stats.html_gen_time = end_time - start_time
    print(f"⏱️ Generation complete in {round(stats.total_asset_gen_time, 2)} seconds.")


    # =====================================================================
    # SAVING (index.html + prompt.json
    # =====================================================================

    folder_name = Path(model_name.replace(":", "_"))
    Path("outputs"/folder_name).mkdir(parents=True, exist_ok=True)

    for i in count(1):
        output_dir = "outputs" / folder_name / f"{prompts[promptNum]["website_name"]}_{i}"
        if not output_dir.exists():
            output_dir.mkdir(parents=True, exist_ok=True)

            index_path = output_dir / "index.html"
            index_path.write_text(html_code, encoding="utf-8")
            (output_dir / "prompt.json").write_text(json.dumps(prompts[promptNum]), encoding="utf-8")
            #open on browser
            webbrowser.open(index_path.resolve().as_uri())
            break

    stats.total_runtime = time.time() - start_time
    capture_screenshot(index_path)
    return stats

if __name__ == "__main__":
    model_name = "gemma2:2b"  # Default model for standalone execution
    promptNum = 5  # Default prompt index for standalone execution
    print(f"🚀 Initializing website request using model: {model_name}...")
    generate_website(model_name,promptNum)
