import argparse
import os
import sys
import json
from lectura.core import transcribe_audio, extract_study_notes

def format_notes_as_markdown(notes: dict, transcription_result: dict) -> str:
    """Converts the structured notes JSON into a clean, formatted Markdown string."""
    md = []
    md.append(f"# 📚 Study Notes: {notes.get('topic', 'Untitled Lecture')}")
    md.append("\n## ⏱️ Processing Metadata")
    md.append(f"- **Audio Duration**: {transcription_result.get('duration', 0.0):.2f} seconds")
    md.append(f"- **Transcription Time**: {transcription_result.get('processing_time', 0.0):.2f} seconds")
    md.append(f"- **Real-Time Factor (RTF)**: {transcription_result.get('rtf', 0.0):.4f}")
    md.append("\n---")
    
    md.append("\n## 💡 Key Points")
    for point in notes.get("key_points", []):
        md.append(f"- {point}")
        
    md.append("\n## 📍 Timestamped Highlights")
    for highlight in notes.get("timestamped_highlights", []):
        timestamp = highlight.get("timestamp", "00:00")
        summary = highlight.get("summary", "")
        md.append(f"- **`[{timestamp}]`**: {summary}")
        
    md.append("\n## ❓ Open Questions & Deep Dives")
    for question in notes.get("open_questions", []):
        md.append(f"- {question}")
        
    md.append("\n---\n*Generated fully offline by Lectura (CPU-First AI)*")
    return "\n".join(md)

def main():
    parser = argparse.ArgumentParser(description="Lectura: CPU-First Offline Lecture & Podcast Study Note Extractor")
    parser.add_argument("--input", "-i", required=True, help="Path to the input audio/video file")
    parser.add_argument("--output", "-o", help="Path to save the output markdown notes")
    parser.add_argument("--model", "-m", default="base", help="Whisper model size (tiny, base, small, medium, large-v3)")
    parser.add_argument("--llm", "-l", default="qwen2.5:1.5b", help="Ollama model name (default: qwen2.5:1.5b)")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"[ERROR] Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)
        
    # Determine output file path if not provided
    if not args.output:
        base_name, _ = os.path.splitext(args.input)
        args.output = f"{base_name}_notes.md"
        
    print(f"Starting Lectura pipeline...")
    print(f"Input file: {args.input}")
    print(f"Output file: {args.output}")
    print(f"Whisper Model: {args.model}")
    print(f"LLM Model: {args.llm}")
    print("-" * 40)
    
    try:
        # Step 1: Transcribe
        trans_res = transcribe_audio(args.input, model_size=args.model)
        
        # Step 2: Extract notes
        notes = extract_study_notes(trans_res, model_name=args.llm)
        
        # Step 3: Format and Save
        markdown_content = format_notes_as_markdown(notes, trans_res)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(markdown_content)
            
        print("-" * 40)
        print(f"[SUCCESS] Study notes successfully generated and saved to: {args.output}")
        print(f"Real-Time Factor: {trans_res['rtf']:.4f} (1 hour of audio would take {trans_res['rtf'] * 60:.1f} minutes)")
        
    except Exception as e:
        print(f"\n[ERROR] Pipeline failed: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
