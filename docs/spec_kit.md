# Lectura - Specification Kit

This document details the product requirements, technical architecture, data schemas, and validation plan for **Lectura**.

---

## 1. Product Specification

### 1.1 User Stories
- **As a student**, I want to drop an audio recording of a 1-hour lecture into the app and get structured notes, so that I can quickly review the material without listening to the entire audio.
- **As a podcast listener**, I want to click on a key point in the summary and have the audio player jump directly to that timestamp in the podcast, so that I can listen to the original context of the summary.
- **As an offline user**, I want to process my lectures on a train or flight with no internet access, ensuring my data remains private and the app works reliably.

### 1.2 Core Features
1. **Audio/Video Ingestion**: Supports `.mp3`, `.wav`, `.m4a`, and `.mp4` formats.
2. **Local Audio Extraction**: Uses `ffmpeg` locally to extract audio from video and resample it to a 16kHz WAV format (required by `whisper.cpp`).
3. **High-Speed Offline Transcription**: Transcribes audio using `whisper.cpp` (C++ implementation) and outputs a JSON transcript with timestamps.
4. **Structured Note Extraction (SLM)**: Takes the transcript segments, feeds them to `llama.cpp` using a structured JSON schema, and outputs:
   - Lecture Topic
   - Key Points (Bullet list)
   - Timestamped Highlights (Timestamp + Summary)
   - Open Questions / Hard Concepts
5. **Interactive Web UI**: A clean, single-page application running on a local web server (FastAPI/Python) that embeds a native audio player, displays the structured notes, and supports interactive clicking on timestamps to seek in the player.

---

## 2. Technical Specification

### 2.1 System Architecture
```
+--------------------------------------------------------------------------+
|                              Local Web UI                                |
|    (HTML5/CSS3/Vanilla JS, Native Audio Player, Interactive Summaries)   |
+------------------------------------+-------------------------------------+
                                     | (Local REST API)
                                     v
+------------------------------------+-------------------------------------+
|                           FastAPI Orchestrator                           |
|       (Manages files, executes pipelines, serves local web app)          |
+------------------------------------+-------------------------------------+
           |                                       |
           | (subprocess/shell)                    | (llama-cpp-python / API)
           v                                       v
+----------+------------+              +-----------+------------+
|      whisper.cpp      |              |       llama.cpp        |
|  (C++ Transcription)  |              |  (C++ Quantized SLM)   |
+-----------------------+              +------------------------+
```

### 2.2 CLI Interface
Lectura can be executed directly as a CLI tool:
```bash
python -m lectura.cli --input <path_to_audio_or_video> --output <path_to_markdown> --model <base|tiny> --threads <num_threads>
```
**Arguments:**
- `--input`: Path to the input audio/video file.
- `--output`: Path where the markdown notes will be saved.
- `--model`: Whisper model size to use (`tiny` or `base`, default: `base`).
- `--threads`: Number of CPU threads to allocate for inference (default: number of physical cores).

### 2.3 Data Schemas

#### 2.3.1 Whisper Transcript Segment (JSON Output)
```json
[
  {
    "start": 0.0,
    "end": 12.5,
    "text": "Welcome everyone to today's lecture on computer systems and architecture."
  },
  {
    "start": 12.5,
    "end": 28.2,
    "text": "Today we are going to cover CPU caches, specifically L1, L2, and L3 caches."
  }
]
```

#### 2.3.2 Structured Notes Output Schema (JSON)
The SLM is constrained to output exactly this JSON schema:
```json
{
  "topic": "Introduction to CPU Caches",
  "key_points": [
    "Caches are small, fast memory storage layers located close to the CPU cores.",
    "L1 cache is the fastest and smallest, typically split into instruction and data caches.",
    "L2 and L3 caches are larger but slower, acting as buffers between L1 and main memory (RAM)."
  ],
  "timestamped_highlights": [
    {
      "timestamp": "00:00",
      "summary": "Introduction and lecture overview"
    },
    {
      "timestamp": "00:12",
      "summary": "Explanation of L1, L2, and L3 cache hierarchies"
    }
  ],
  "open_questions": [
    "How does cache coherence protocol (like MESI) affect multi-core CPU performance?"
  ]
}
```

---

## 3. Model & Prompt Engineering

### 3.1 Model Selection
- **Whisper**: `whisper-base.en` (140MB). It strikes the perfect balance between word error rate (WER) and CPU speed. For very low-spec machines, `whisper-tiny.en` (75MB) is supported.
- **SLM**: `Qwen-2.5-1.5B-Instruct-Q4_K_M.gguf` (1.2GB) or `Llama-3.2-1B-Instruct-Q4_K_M.gguf` (800MB). These models fit comfortably in RAM, support system prompts, and are highly responsive on CPU.

### 3.2 System Prompt for Structured Extraction
To ensure the SLM outputs valid JSON matching our schema, we use a strict system prompt and grammar constraints (via `llama.cpp`'s GBNF grammar or `llama-cpp-python`'s JSON schema support):

```text
You are an expert academic assistant. Your task is to analyze the following lecture transcript (which contains timestamps) and extract structured study notes.
You must output a JSON object containing:
1. "topic": A short title of the lecture.
2. "key_points": An array of the most important concepts discussed.
3. "timestamped_highlights": An array of objects, each containing "timestamp" (in MM:SS format) and a "summary" of the specific topic introduced at that timestamp.
4. "open_questions": An array of complex questions or topics that require further research or weren't fully resolved.

Only return valid JSON. Do not write any conversational text before or after the JSON.
```

---

## 4. Performance & Resource Targets

To ensure the "CPU-First" story is compelling, we establish the following benchmark targets on a standard 4-Core Intel Core i5 / AMD Ryzen 5 laptop with 8GB RAM:

- **Max RAM Usage**: `< 2.0 GB` (Whisper + SLM combined).
- **CPU Utilization**: Up to 85% during transcription, 90% during LLM inference (using 4 threads).
- **Real-Time Factor (RTF)**:
  - Whisper Transcription: `< 0.15` (e.g., 10 minutes of audio processed in < 1.5 minutes).
  - SLM Inference: `< 0.05` (e.g., 10 minutes of transcript processed in < 30 seconds).
  - Combined RTF: `< 0.20` (1 hour of audio processed in less than 12 minutes).

---

## 5. Offline Verification Plan

To verify that the application operates 100% offline with no external network calls:
1. **Network Disconnect Test**:
   - Turn off Wi-Fi and unplug ethernet.
   - Boot the application.
   - Process a 15-minute sample lecture WAV file.
   - Verify that transcription and structured extraction complete successfully.
2. **Network Traffic Monitoring**:
   - Run the application while monitoring ports with a tool like `netstat` or Wireshark.
   - Verify that zero requests are sent to external domains (e.g., Hugging Face, OpenAI, or external telemetry).
   - Only local loopback connections (`127.0.0.1`) are permitted for the Web UI communicating with the local FastAPI server.
