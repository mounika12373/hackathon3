# Core transcription and structured extraction engine for Lectura
import os
import json
import urllib.request
import urllib.error
import time
from faster_whisper import WhisperModel

def format_timestamp(seconds: float) -> str:
    """Converts seconds into MM:SS format."""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"

def transcribe_audio(file_path: str, model_size: str = "base") -> dict:
    """
    Transcribes an audio file using faster-whisper on CPU.
    Returns a dictionary containing the full text and individual segments with timestamps.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    print(f"Loading Whisper model '{model_size}' on CPU...")
    # Initialize Whisper model on CPU with int8 quantization for speed and low memory
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    print(f"Transcribing {file_path}...")
    start_time = time.time()
    segments, info = model.transcribe(file_path, beam_size=5)

    transcribed_segments = []
    full_text_parts = []

    for segment in segments:
        segment_dict = {
            "start": segment.start,
            "end": segment.end,
            "timestamp": format_timestamp(segment.start),
            "text": segment.text.strip()
        }
        transcribed_segments.append(segment_dict)
        full_text_parts.append(segment.text.strip())
        print(f"[{segment_dict['timestamp']}] {segment_dict['text']}")

    elapsed_time = time.time() - start_time
    full_text = " ".join(full_text_parts)
    
    # Calculate Real-Time Factor (RTF)
    audio_duration = info.duration
    rtf = elapsed_time / audio_duration if audio_duration > 0 else 0

    return {
        "duration": audio_duration,
        "processing_time": elapsed_time,
        "rtf": rtf,
        "full_text": full_text,
        "segments": transcribed_segments
    }

def extract_study_notes(transcription_result: dict, model_name: str = "qwen2.5:1.5b") -> dict:
    """
    Sends the timestamped transcript to a local Ollama instance (running llama.cpp)
    and extracts structured study notes using JSON mode.
    """
    segments = transcription_result.get("segments", [])
    
    # Format the transcript with timestamps for the LLM
    formatted_transcript = ""
    for seg in segments:
        formatted_transcript += f"[{seg['timestamp']}] {seg['text']}\n"

    system_prompt = (
        "You are an expert academic assistant. Your task is to analyze the following lecture transcript "
        "(which contains timestamps) and extract structured study notes. You must output a JSON object containing:\n"
        "1. \"topic\": A short, descriptive title of the lecture.\n"
        "2. \"key_points\": An array of the most important concepts and explanations discussed.\n"
        "3. \"timestamped_highlights\": An array of objects, each containing \"timestamp\" (in MM:SS format, matching "
        "one of the timestamps in the transcript) and a \"summary\" of the specific key idea introduced at that moment.\n"
        "4. \"open_questions\": An array of complex questions or topics that require further research or weren't fully resolved.\n\n"
        "Only return a valid JSON object. Do not include any explanation or markdown wrapping outside of the JSON."
    )

    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Here is the lecture transcript:\n\n{formatted_transcript}"}
        ],
        "format": "json",
        "stream": False
    }

    print("Sending transcript to local Ollama (llama.cpp) for structured note extraction...")
    req = urllib.request.Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/utf-8"}
    )

    try:
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            content = res_data["message"]["content"]
            notes_json = json.loads(content)
            return notes_json
    except urllib.error.URLError as e:
        print(f"[ERROR] Failed to connect to local Ollama server: {e}")
        raise ConnectionError("Ollama is not running. Please start Ollama and try again.")
    except json.JSONDecodeError as e:
        print(f"[ERROR] Failed to parse JSON from Ollama: {e}")
        print("Raw response content was:")
        print(content)
        # Return a fallback structured dict
        return {
            "topic": "Extraction Failed",
            "key_points": ["Failed to parse structured notes from the model."],
            "timestamped_highlights": [],
            "open_questions": ["Could not parse the model's response."]
        }
