# Lectura - Work Division Plan

This document outlines the roles, responsibilities, and work division between the team members, **Anisha** and **Mounika**, for the development of **Lectura**.

---

## 👥 Team Roles & Responsibilities

### 👩‍💻 Mounika: Lead ML & Backend Engineer
Mounika is responsible for the core AI pipeline, native C++ runtime integrations, and the backend orchestration server.
* **Core Responsibilities**:
  - Compiling and integrating `whisper.cpp` and `llama.cpp` for local CPU execution.
  - Developing the Python-based pipeline orchestrator (`lectura.core`).
  - Implementing prompt engineering and JSON schema/grammar constraints for structured extraction.
  - Creating the CLI interface and local model downloader script.
  - Setting up the local FastAPI server to expose endpoints for the frontend.
  - Optimizing CPU inference parameters (threading, quantization).

### 👩‍💻 Anisha: Lead Frontend & Product Engineer
Anisha is responsible for the interactive user interface, local web application, media playback, and the project's CI/CD and release pipelines.
* **Core Responsibilities**:
  - Designing and implementing the local Web UI (HTML5, Vanilla CSS, JavaScript).
  - Building the interactive audio/video player that supports seeking based on clicked timestamps.
  - Creating a responsive, premium dashboard showing transcriptions and structured summaries.
  - Setting up the project's local GitLab CI/CD configuration (`.gitlab-ci.yml`) and pre-commit hooks.
  - Implementing the 10+ automated QA checks (linting, formatting, type checking, security scanning).
  - Designing the PWA (Progressive Web App) manifest and offline caching strategies.

---

## 🤝 Collaborative Touchpoints

While the division of labor is clear, Anisha and Mounika will collaborate closely on the following integration points:
1. **API Contract**: Defining the JSON payload exchanged between the FastAPI backend and the Web UI.
2. **End-to-End Testing**: Testing the complete pipeline (Upload -> Resample -> Transcribe -> Extract -> Display) on real lecture recordings.
3. **Offline Validation**: Performing the network disconnect test together on different laptop models to measure Real-Time Factors (RTF) and memory footprints.

---

## 🛠️ Work Division Matrix

| Task / Feature | Primary Assignee | Secondary Assignee | Deliverable |
| :--- | :--- | :--- | :--- |
| **Phase 1: Specs & Planning** | Mounika | Anisha | `README.md`, `spec_kit.md`, `work_division.md`, `issues.md` |
| **Model Ingestion & Setup** | Mounika | - | `download_models.py` script & GGUF management |
| **Whisper.cpp Integration** | Mounika | - | Audio resampling (FFmpeg) + transcription pipeline |
| **Llama.cpp & SLM Extraction** | Mounika | - | Structured JSON extraction via `llama-cpp-python` |
| **Local FastAPI Backend** | Mounika | Anisha | REST API endpoints (`/upload`, `/status`, `/notes`) |
| **Interactive Web UI** | Anisha | - | HTML/CSS dashboard with responsive layouts |
| **Web Player & Audio Sync** | Anisha | Mounika | Audio scrubbing, timestamp-click seeking |
| **GitLab CI/CD & QA (Phase 3)** | Anisha | - | `.gitlab-ci.yml`, pre-commit hooks, 10+ QA checks |
| **Offline PWA Support** | Anisha | - | Service worker, manifest, and local asset caching |
| **Packaging & Executables** | Anisha & Mounika | - | CLI build version, distribution package |
