# vision_engine.py
import time
import os
import pytesseract
from PIL import Image
from llama_cpp import Llama

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "llava-llama-3-8b-v1_1-int4.gguf")

print("Loading model... please wait")
llm = Llama(
    model_path=MODEL_PATH,
    n_ctx=2048,
    n_gpu_layers=20,
    verbose=False
)
print("Model ready!")


def extract_text_from_image(image_path: str) -> str:
    img = Image.open(image_path)
    # Upscale for better OCR accuracy
    w, h = img.size
    img = img.resize((w * 2, h * 2), Image.LANCZOS)
    img = img.convert("L")  # grayscale improves OCR
    text = pytesseract.image_to_string(img, config="--psm 6")
    lines = [l.strip() for l in text.splitlines() if len(l.strip()) > 3]
    return "\n".join(lines[:50])


def detect_app(ocr_text: str) -> str:
    t = ocr_text.lower()
    if any(w in t for w in ["def ", "import ", "class ", "traceback", "error:", "syntax", "vscode", "vs code"]):
        return "VS Code"
    elif any(w in t for w in ["youtube", "watch?v"]):
        return "YouTube"
    elif any(w in t for w in ["localhost", "127.0.0.1"]):
        return "Local Web App"
    elif any(w in t for w in ["google", "search", "chrome", "firefox", "http", "www"]):
        return "Browser"
    elif any(w in t for w in ["excel", "=sum", "sheet"]):
        return "Excel"
    elif any(w in t for w in ["notepad", "untitled", ".txt"]):
        return "Notepad"
    elif any(w in t for w in ["word", "docx"]):
        return "Word"
    elif any(w in t for w in ["cmd", "powershell", "terminal", "command prompt"]):
        return "Terminal"
    else:
        return "Desktop"


def analyze_screen(screenshot_path: str) -> dict:
    start = time.time()

    ocr_text = extract_text_from_image(screenshot_path)
    app = detect_app(ocr_text)

    if not ocr_text.strip():
        return {
            "app": "unknown", "task": "Screen appears empty",
            "issue": "NONE", "suggestion": "NONE", "raw": "", "ms": 0.0
        }

    prompt = f"""You are an AI watching a computer screen. Here is the text currently visible on screen:

{ocr_text[:600]}

Based on the above screen content, complete these 4 lines. Be specific and use real words from the screen text above. Do NOT say "Working..." or leave anything vague.

APP: {app}
TASK: """

    result = llm(
        prompt,
        max_tokens=150,
        temperature=0.2,
        stop=["---", "\n\n\n", "USER:"]
    )

    elapsed = (time.time() - start) * 1000
    raw = result["choices"][0]["text"].strip()

    print(f"  OCR: {ocr_text[:120]}")
    print(f"  LLM: {raw[:200]}")

    # Parse — model completes from TASK: onwards
    full = f"APP: {app}\nTASK: {raw}"
    lines = {}
    for line in full.splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip().upper()
            val = val.strip()
            if key in ["APP", "TASK", "ISSUE", "HELP"] and val:
                lines[key] = val

    # Smart fallback using OCR keywords
    task = lines.get("TASK", "")
    if not task or len(task) < 5:
        if app == "Browser":
            task = f"Browsing — tabs visible: {ocr_text[:80]}"
        elif app == "VS Code":
            task = f"Writing code — {ocr_text[:80]}"
        elif app == "Terminal":
            task = f"Running commands — {ocr_text[:80]}"
        else:
            task = f"Using {app} — {ocr_text[:80]}"

    suggestion = lines.get("HELP", "NONE")
    issue      = lines.get("ISSUE", "NONE")

    # Auto detect common issues from OCR
    ocr_lower = ocr_text.lower()
    if "error" in ocr_lower or "traceback" in ocr_lower:
        issue = "Error detected on screen"
        suggestion = "Ask AI to explain and fix this error"
    elif "404" in ocr_lower or "not found" in ocr_lower:
        issue = "404 / Not Found error visible"
        suggestion = "Check the URL or endpoint"

    return {
        "app":        app,
        "task":       task,
        "issue":      issue,
        "suggestion": suggestion,
        "raw":        raw,
        "ms":         round(elapsed, 1)
    }


def chat_with_ai(user_message: str, screen_context: str) -> str:
    prompt = f"""You are a helpful AI assistant watching the user's screen.

What was on their screen:
{screen_context[:400]}

User asks: {user_message}

Give a direct, specific, helpful answer. If they want you to write or fix something, do it now."""

    result = llm(
        prompt,
        max_tokens=400,
        temperature=0.4,
        stop=["USER:", "###"]
    )
    return result["choices"][0]["text"].strip()