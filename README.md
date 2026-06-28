# Lectura: CPU-First Offline Lecture & Podcast Study Note Extractor

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![CPU-First](https://img.shields.io/badge/Inference-CPU--Only-orange.svg)](#)
[![Offline-First](https://img.shields.io/badge/Offline-100%25--No--Cloud-green.svg)](#)

> **"Build AI that runs anywhere."**
> **Lectura** is an offline-first, CPU-optimized desktop & CLI application that transforms long audio and video recordings (lectures, podcasts, meetings) into clean, structured, and timestamped study notes. It requires **zero GPU/CUDA** and **zero internet connectivity** to perform its core AI features.

---

## 🚀 The Core Idea

Long lectures and podcasts contain massive amounts of knowledge, but reviewing them is highly inefficient. Standard transcription tools only give you a wall of text. 

**Lectura** solves this by using a two-stage local pipeline:
1. **High-Speed Transcription**: Transcribe long audio/video using `whisper.cpp` to generate structured segments with precise word/phrase-level timestamps.
2. **Structured SLM Extraction**: Run a quantized Small Language Model (SLM) via `llama.cpp` to analyze the transcript and extract:
   - **Topic & Overview**: High-level context of the recording.
   - **Key Points**: Summary of core concepts.
   - **Timestamped Highlights**: Crucial moments mapped directly to audio timestamps (clicking a highlight jumps to that exact moment in the player).
   - **Open Questions**: Unresolved or complex questions raised in the lecture.

---

## 🛠️ Tech Stack & Declared Models

To run efficiently on standard laptop CPUs, **Lectura** relies on bare-metal C/C++ runtimes and highly quantized models:

| Component | Technology / Runtime | Model | Memory Footprint | CPU Optimizations |
| :--- | :--- | :--- | :--- | :--- |
| **Transcription** | [whisper.cpp](https://github.com/ggerganov/whisper.cpp) | `whisper-base.en` (140MB) or `whisper-tiny.en` (75MB) | ~200 MB RAM | AVX2, AVX-512, NEON, Multithreading |
| **Structured LLM** | [llama.cpp](https://github.com/ggerganov/llama.cpp) | `Qwen-2.5-1.5B-Instruct-Q4_K_M` or `Llama-3.2-1B-Instruct-Q4_K_M` | ~1.2 GB RAM | Quantized GGUF, AVX2 vectorization |
| **Orchestrator** | Python 3.10+ / FastAPI | - | ~50 MB RAM | Subprocess execution / native bindings |
| **User Interface** | HTML5 / CSS3 / Vanilla JS | Local Web Player | Browser-native | Local media streaming, interactive scrubbing |

---

## 📊 Resource Efficiency & Performance Targets

By bypassing heavy Python deep learning frameworks and running native C++ inference, **Lectura** achieves outstanding Real-Time Factors (RTF) on consumer-grade CPUs:

* **Transcription Target (Whisper.cpp)**: 
  - **RTF**: `~0.13` (1 hour of audio processed in **~8 minutes** on a standard 4-core Intel/AMD CPU).
* **Extraction Target (Llama.cpp)**:
  - **Speed**: `~15-25 tokens/second` on a standard 4-core CPU (Q4_K_M quantization).
  - **Total Processing Time**: Less than **2 minutes** for a 1-hour lecture transcript.
* **Total End-to-End Time**: Under **10 minutes** for a 1-hour lecture, running fully offline on a standard laptop.

---

## ⚙️ How it Works (System Architecture)

```mermaid
graph TD
    A[Input: Audio/Video File] --> B[FFmpeg: Audio Extraction & Resampling to 16kHz WAV]
    B --> C[whisper.cpp: C++ High-Speed Transcription]
    C --> D[Raw Transcript with Timestamps]
    D --> E[llama.cpp: Quantized SLM Inference]
    E --> F[Structured Output: JSON / Markdown]
    F --> G[Local Web UI: Interactive Media Player + Study Notes]
    G -->|Interactive click on Highlight| G
```

---

## 📦 Installation & Local Setup

### Prerequisites
- **Python 3.10+**
- **FFmpeg** (required for audio extraction and resampling)
- **C++ Compiler** (for compiling `whisper.cpp` / `llama.cpp` bindings if not using pre-built binaries)

### Setup Steps
1. **Clone the Repository**:
   ```bash
   git clone https://code.swecha.org/sweety28/hackathon3.git
   cd hackathon3
   ```
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Download Models (Offline Preparation)**:
   We provide a helper script to download the models. This must be run once while online:
   ```bash
   python scripts/download_models.py
   ```
   *This downloads the Whisper `base.en` model and the Qwen-2.5-1.5B GGUF model and saves them locally.*

4. **Run the App (Offline)**:
   Disconnect your Wi-Fi and run:
   ```bash
   # CLI Mode
   python -m lectura.cli --input my_lecture.mp3 --output notes.md

   # Web UI Mode (Launches local server)
   python -m lectura.web
   ```

---

## 📋 Phase 1 Planning Documents

Detailed planning and specifications are located in the [docs/](file:///c:/Users/hp/Desktop/hackathon3/hackathon3/docs/) directory:
* 📄 **[Specification Kit](file:///c:/Users/hp/Desktop/hackathon3/hackathon3/docs/spec_kit.md)**: Product specifications, API designs, and offline validation plans.
* 📄 **[Work Division Plan](file:///c:/Users/hp/Desktop/hackathon3/hackathon3/docs/work_division.md)**: Role distribution for **Anisha** and **Mounika**.
* 📄 **[Issue Board](file:///c:/Users/hp/Desktop/hackathon3/hackathon3/docs/issues.md)**: Full breakdown of tasks, estimates, assignees, and due dates.

---

## ⚖️ License

This project is licensed under the **GNU General Public License v3.0** (Strong Copyleft). See the [LICENSE](file:///c:/Users/hp/Desktop/hackathon3/hackathon3/LICENSE) file for details. FOSS compliance is strictly enforced.
