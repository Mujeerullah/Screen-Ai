# test_model.py
import os
from llama_cpp import Llama

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "llava-v1.5-7b-q4.llamafile")
CLIP_PATH = os.path.join(BASE_DIR, "models", "llava-v1.5-7b-mmproj-model-f16.gguf")

print(f"Checking model file: {MODEL_PATH}")
print(f"File exists: {os.path.exists(MODEL_PATH)}")
print(f"File size: {os.path.getsize(MODEL_PATH) / (1024**3):.2f} GB" if os.path.exists(MODEL_PATH) else "N/A")

print(f"\nChecking CLIP file: {CLIP_PATH}")
print(f"File exists: {os.path.exists(CLIP_PATH)}")
print(f"File size: {os.path.getsize(CLIP_PATH) / (1024**2):.2f} MB" if os.path.exists(CLIP_PATH) else "N/A")

# Try loading just the main model without vision
try:
    print("\nAttempting to load model without vision handler...")
    test_llm = Llama(
        model_path=MODEL_PATH,
        n_ctx=512,
        n_gpu_layers=0,  # Use CPU first
        verbose=True
    )
    print("✓ Model loaded successfully!")
except Exception as e:
    print(f"✗ Failed to load model: {e}")