# Screen AI — AI-Powered Screen Watcher

A fully offline AI agent that watches your screen, understands what you're doing, and proactively suggests help — all running locally on your GPU.

## What it does

- Takes a screenshot every 5 seconds
- Uses OCR (Tesseract) to read text on screen
- Detects which app you're using (VS Code, Browser, Terminal, Excel, etc.)
- Uses a local LLM to understand your task and detect issues
- Shows desktop notifications with AI suggestions
- Lets you chat with the AI about what it sees on your screen
- Saves all screen events to a local SQLite database

## Project Structure

```
screen_ai/
├── main.py                    # FastAPI backend
├── screen_watcher.py          # Screenshot loop + change detection
├── vision_engine.py           # OCR + LLM analysis engine
├── database.py                # SQLAlchemy models + SQLite
├── ui.py                      # Gradio frontend
├── download_correct_models.py # Model downloader helper
├── test_model.py              # Model loading test
├── models/                    # Place your .gguf model here
├── screenshots/               # Auto-saved screenshots (gitignored)
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- Windows (uses `mss` for screen capture, `plyer` for notifications)
- Tesseract OCR installed at `C:\Program Files\Tesseract-OCR\tesseract.exe`
- CUDA GPU recommended (runs on CPU too, slower)
- ~4.5 GB disk for model files

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/screen-ai.git
cd screen-ai
```

### 2. Install Tesseract OCR

Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

Default install path: `C:\Program Files\Tesseract-OCR\tesseract.exe`

### 3. Create virtual environment and install dependencies

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Download the model

Run the included downloader:

```bash
python download_correct_models.py
```

Or manually download from Hugging Face and place in `models/`:
- Main model: `llava-v1.5-7b-q4.gguf` (~4.3 GB)
- CLIP model: `mmproj-model-f16.gguf` (~595 MB)

From: https://huggingface.co/cjpais/llava-1.5-7b-gguf

### 5. Test the model loads correctly

```bash
python test_model.py
```

### 6. Run the screen watcher (Terminal 1)

```bash
python screen_watcher.py
```

### 7. Run the API backend (Terminal 2)

```bash
uvicorn main:app --reload
```

### 8. Run the UI (Terminal 3)

```bash
python ui.py
```

Open your browser at: `http://localhost:7860`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/events` | Get recent screen events |
| POST | `/chat` | Chat with AI about a screen event |
| POST | `/feedback/{id}/{helpful}` | Submit helpful/not helpful feedback |
| POST | `/pause` | Pause screen watching |
| POST | `/resume` | Resume screen watching |
| GET | `/status` | Get current pause status |

## Tech Stack

- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python) — local LLM inference
- [pytesseract](https://github.com/madmaze/pytesseract) — OCR text extraction
- [mss](https://python-mss.readthedocs.io/) — fast cross-platform screenshots
- [FastAPI](https://fastapi.tiangolo.com/) — REST API
- [Gradio](https://www.gradio.app/) — web UI
- [SQLAlchemy](https://www.sqlalchemy.org/) — database ORM
- [plyer](https://plyer.readthedocs.io/) — desktop notifications
- [LLaVA 1.5 7B](https://huggingface.co/liuhaotian/llava-v1.5-7b) — vision language model

## License

MIT License
