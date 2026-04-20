# download_complete.py
import requests
import os
from tqdm import tqdm
from huggingface_hub import hf_hub_download, login

def download_file(url, dest_path):
    """Download file with progress bar"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    try:
        response = requests.get(url, stream=True, headers=headers)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(dest_path, 'wb') as f:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc=os.path.basename(dest_path)) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

# Create models directory
os.makedirs("models", exist_ok=True)

print("=" * 60)
print("LLaVA Model Downloader")
print("=" * 60)

# Try different download methods in order
success = False

# Method 1: Direct download from CivicJmp (most reliable)
print("\n📥 Method 1: Downloading from CivicJmp repository...")
print("This repository is publicly accessible and doesn't require authentication.\n")

main_model_url = "https://huggingface.co/cjpais/llava-1.5-7b-gguf/resolve/main/llava-v1.5-7b-q4.gguf"
clip_model_url = "https://huggingface.co/cjpais/llava-1.5-7b-gguf/resolve/main/mmproj-model-f16.gguf"

print("Downloading main model (approx 4.3GB)...")
if download_file(main_model_url, "models/llava-v1.5-7b-q4.gguf"):
    print("✓ Main model downloaded successfully!")
    
    print("\nDownloading CLIP model (approx 595MB)...")
    if download_file(clip_model_url, "models/mmproj-model-f16.gguf"):
        print("✓ CLIP model downloaded successfully!")
        success = True
    else:
        print("✗ Failed to download CLIP model")
else:
    print("✗ Failed to download main model")
    print("\n📥 Method 2: Trying alternative repository...")
    
    # Method 2: Alternative repository
    alt_main_url = "https://huggingface.co/ggml-org/llava-1.5-7b-gguf/resolve/main/llava-1.5-7b-q4.gguf"
    alt_clip_url = "https://huggingface.co/ggml-org/llava-1.5-7b-gguf/resolve/main/mmproj-model-f16.gguf"
    
    if download_file(alt_main_url, "models/llava-v1.5-7b-q4.gguf"):
        print("✓ Main model downloaded successfully!")
        
        if download_file(alt_clip_url, "models/mmproj-model-f16.gguf"):
            print("✓ CLIP model downloaded successfully!")
            success = True

if not success:
    print("\n❌ Automatic download failed.")
    print("\nPlease try manual download:")
    print("1. Go to: https://huggingface.co/cjpais/llava-1.5-7b-gguf")
    print("2. Download 'llava-v1.5-7b-q4.gguf' (4.3GB)")
    print("3. Download 'mmproj-model-f16.gguf' (595MB)")
    print("4. Place both files in the 'models' folder")
    print("\nOr use a download manager like 'wget' or IDM for better reliability")
else:
    print("\n" + "=" * 60)
    print("✅ ALL MODELS DOWNLOADED SUCCESSFULLY!")
    print("=" * 60)
    print("\nFiles saved in 'models' folder:")
    print("  - models/llava-v1.5-7b-q4.gguf (main model)")
    print("  - models/mmproj-model-f16.gguf (vision encoder)")