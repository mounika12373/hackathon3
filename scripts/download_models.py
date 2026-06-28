import sys
import subprocess
import urllib.request
import json

def pull_ollama_model():
    print("Checking if Ollama is running...")
    try:
        # Check if Ollama is accessible
        req = urllib.request.Request("http://127.0.0.1:11434/api/tags")
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())
            print("Ollama is running!")
    except Exception as e:
        print("\n[WARNING] Could not connect to Ollama at http://127.0.0.1:11434.")
        print("Please make sure the Ollama application is running on your machine.")
        print("You can download it from https://ollama.com and start it.\n")
        return False

    print("Pulling Qwen2.5-1.5B model...")
    try:
        # Use subprocess to pull the model so the user sees progress
        subprocess.run(["ollama", "pull", "qwen2.5:1.5b"], check=True)
        print("Successfully pulled qwen2.5:1.5b!")
    except subprocess.CalledProcessError as e:
        print(f"Failed to pull model: {e}")
        return False
    return True

def download_whisper_model():
    print("Downloading Whisper 'base' model via faster-whisper...")
    try:
        from faster_whisper import WhisperModel
        # This will download the model files and cache them locally
        model = WhisperModel("base", device="cpu", compute_type="int8")
        print("Successfully downloaded and cached Whisper 'base' model!")
    except Exception as e:
        print(f"Failed to download Whisper model: {e}")
        return False
    return True

if __name__ == "__main__":
    print("=== Lectura Offline Model Downloader ===")
    whisper_ok = download_whisper_model()
    ollama_ok = pull_ollama_model()

    if whisper_ok and ollama_ok:
        print("\n[SUCCESS] All models downloaded successfully and cached for offline use!")
    else:
        print("\n[WARNING] Some models failed to download. Please check your internet connection and try again.")
        sys.exit(1)
