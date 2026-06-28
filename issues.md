# Lectura - Issue Board & Task Estimates

This document lists the project issues, descriptions, assignees, estimates, and due dates across the three phases of the hackathon on **June 28, 2026**.

---

## 📋 Phase 1: Planning & Specification (Due: 10:00 AM)

### `#1` Project Initialization & Licensing
* **Description**: Create the git repository structure, initialize the project, and add the GPL-3.0 License file to satisfy the strong copyleft FOSS requirement.
* **Assignee**: Mounika
* **Estimate**: 1.0 hour
* **Due Date**: June 28, 2026, 10:00 AM
* **Status**: **Completed** ✅

### `#2` Project README, Spec Kit, & Work Division
* **Description**: Write the project overview (`README.md`), draft the technical specifications (`spec_kit.md`), define team roles (`work_division.md`), and set up the issue board.
* **Assignee**: Anisha & Mounika
* **Estimate**: 1.5 hours
* **Due Date**: June 28, 2026, 10:00 AM
* **Status**: **Completed** ✅

---

## 🚀 Phase 2: MVP Development (Due: 1:00 PM)

### `#3` Local Model Downloader Script
* **Description**: Create a script (`scripts/download_models.py`) to download `whisper-base.en` and `Qwen-2.5-1.5B-Instruct` GGUF models. It should cache them in a local `.models/` directory so they are available offline.
* **Assignee**: Mounika
* **Estimate**: 1.0 hour
* **Due Date**: June 28, 2026, 11:30 AM
* **Status**: Open ⏳

### `#4` Core Audio Resampling & Whisper.cpp Integration
* **Description**: Write the backend logic to extract audio from video/audio files using `ffmpeg` and resample it to 16kHz WAV. Integrate `whisper.cpp` to run transcription locally on CPU and output JSON with timestamps.
* **Assignee**: Mounika
* **Estimate**: 2.0 hours
* **Due Date**: June 28, 2026, 12:30 PM
* **Status**: Open ⏳

### `#5` Llama.cpp Integration & Structured Note Extraction
* **Description**: Set up `llama-cpp-python` to run the quantized Qwen/Llama GGUF model locally. Implement prompt templates and JSON grammar constraints to extract structured study notes (`topic`, `key_points`, `timestamped_highlights`, `open_questions`) from the transcript.
* **Assignee**: Mounika
* **Estimate**: 2.0 hours
* **Due Date**: June 28, 2026, 1:00 PM
* **Status**: Open ⏳

### `#6` Local Web Backend API (FastAPI)
* **Description**: Develop a local FastAPI server to handle file uploads, run the transcription/extraction pipeline asynchronously, and serve the results via a REST API.
* **Assignee**: Mounika
* **Estimate**: 1.5 hours
* **Due Date**: June 28, 2026, 1:00 PM
* **Status**: Open ⏳

### `#7` Local Web UI Dashboard
* **Description**: Build a premium, dark-mode single-page Web UI using HTML5, Vanilla CSS, and JavaScript. It should include a file upload area, progress indicators, and a clean layout to display the structured notes.
* **Assignee**: Anisha
* **Estimate**: 3.0 hours
* **Due Date**: June 28, 2026, 1:00 PM
* **Status**: Open ⏳

### `#8` Interactive Audio Player & Timestamp Seeking
* **Description**: Integrate a browser-native audio/video player. Write JavaScript logic to parse the timestamps in the study notes so that clicking on any highlight automatically seeks the player to that exact timestamp.
* **Assignee**: Anisha
* **Estimate**: 1.5 hours
* **Due Date**: June 28, 2026, 1:00 PM
* **Status**: Open ⏳

---

## 🔍 Phase 3: Repo Audit & CI/CD (Due: 3:00 PM)

### `#9` Local GitLab Runner Setup & CI/CD Configuration
* **Description**: Configure a local GitLab Runner to run the pipeline. Create `.gitlab-ci.yml` defining the build, test, and audit stages.
* **Assignee**: Anisha
* **Estimate**: 2.0 hours
* **Due Date**: June 28, 2026, 2:30 PM
* **Status**: Open ⏳

### `#10` Implement 10+ Automated QA Checks
* **Description**: Configure pre-commit hooks and CI steps to run at least 10 real checks: code formatting (black/prettier), linting (flake8/eslint), type checking (mypy), security scans (bandit/safety), unit tests, shell checks, and licensing checks.
* **Assignee**: Anisha
* **Estimate**: 2.5 hours
* **Due Date**: June 28, 2026, 3:00 PM
* **Status**: Open ⏳

### `#11` Documentation (CONTRIBUTING, CHANGELOG) & Final Audit
* **Description**: Write `CONTRIBUTING.md` and `CHANGELOG.md`. Run the full local pipeline with Wi-Fi disabled to verify 100% offline compliance and document the Real-Time Factor (RTF) results.
* **Assignee**: Anisha & Mounika
* **Estimate**: 1.0 hour
* **Due Date**: June 28, 2026, 3:00 PM
* **Status**: Open ⏳
