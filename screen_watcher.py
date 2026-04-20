# screen_watcher.py
import mss
import time
import os
import hashlib
from PIL import Image
from datetime import datetime
from database import SessionLocal, ScreenEvent
from vision_engine import analyze_screen

SCREENSHOT_DIR = "./screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

INTERVAL = 5          # seconds between captures
CHANGE_THRESHOLD = 5  # % pixel change needed to trigger AI

last_hash = None
is_paused = False


def capture_screen() -> str:
    """Take screenshot, save it, return path."""
    with mss.mss() as sct:
        monitor = sct.monitors[1]  # primary monitor
        img = sct.grab(monitor)
        pil_img = Image.frombytes("RGB", img.size, img.bgra, "raw", "BGRX")
        # Resize to save space and speed up AI
        pil_img = pil_img.resize((1280, 720), Image.LANCZOS)
        path = f"{SCREENSHOT_DIR}/{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        pil_img.save(path)
        return path


def has_screen_changed(path: str) -> bool:
    """Check if screen changed enough to bother the AI."""
    global last_hash
    with open(path, "rb") as f:
        new_hash = hashlib.md5(f.read()).hexdigest()
    if new_hash == last_hash:
        return False
    last_hash = new_hash
    return True


def save_to_db(result: dict, screenshot_path: str):
    db = SessionLocal()
    event = ScreenEvent(
        app_detected=result["app"],
        context=result["task"],
        suggestion=result["suggestion"],
        response_time_ms=result["ms"],
        screenshot_path=screenshot_path
    )
    db.add(event)
    db.commit()
    db.close()


def show_notification(suggestion: str, app: str):
    """Show desktop popup."""
    try:
        from plyer import notification
        notification.notify(
            title=f"AI suggests ({app})",
            message=suggestion[:200],
            timeout=8
        )
    except Exception:
        print(f"\n💡 AI: {suggestion}\n")


def run_watcher():
    print("👁️  Screen AI is watching... (Ctrl+C to stop)")
    while True:
        if not is_paused:
            try:
                path = capture_screen()
                if has_screen_changed(path):
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Screen changed, analyzing...")
                    result = analyze_screen(path)
                    save_to_db(result, path)
                    print(f"  App: {result['app']}")
                    print(f"  Task: {result['task']}")
                    if result["suggestion"] != "NONE":
                        print(f"  💡 {result['suggestion']}")
                        show_notification(result["suggestion"], result["app"])
                else:
                    os.remove(path)  # delete unchanged screenshots
            except Exception as e:
                print(f"Error: {e}")
        time.sleep(INTERVAL)


if __name__ == "__main__":
    run_watcher()