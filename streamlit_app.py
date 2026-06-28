import streamlit as st
import os
import tempfile
import time
import json
from lectura.core import transcribe_audio, extract_study_notes

# Set page config
st.set_page_config(
    page_title="Lectura - CPU-First Offline Study Notes",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for premium styling
st.markdown("""
    <style>
    .main {
        background-color: #09090b;
        color: #f4f4f5;
    }
    .stApp {
        background-color: #09090b;
    }
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }
    .stButton>button {
        background-color: #8b5cf6;
        color: white;
        border-radius: 8px;
        font-weight: 600;
        border: none;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #7c3aed;
        box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3);
        transform: translateY(-1px);
    }
    .highlight-box {
        background-color: #18181b;
        border: 1px solid #3f3f46;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 16px;
    }
    .metadata-badge {
        background-color: rgba(139, 92, 246, 0.1);
        color: #8b5cf6;
        border: 1px solid rgba(139, 92, 246, 0.2);
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
        margin-right: 8px;
    }
    </style>
""", unsafe_allowed_html=True)

# Sidebar
st.sidebar.image("https://img.icons8.com/gradient/512/brain.png", width=80)
st.sidebar.title("Lectura")
st.sidebar.caption("CPU-First Offline Study Notes")

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ Model Configuration")

whisper_model_size = st.sidebar.selectbox(
    "Transcription Model (Whisper)",
    options=["tiny", "base", "small"],
    index=1,
    help="Base is recommended for balance of speed and accuracy. Tiny is extremely fast."
)

llm_model_name = st.sidebar.selectbox(
    "Extraction Model (SLM)",
    options=["qwen2.5:1.5b", "llama3.2:1b"],
    index=0,
    help="Make sure this model is pulled in Ollama."
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
**🔋 System Status**
- 🔌 **Offline Mode**: Active (No cloud calls)
- ⚡ **CPU Optimization**: Active (int8 quantized)
""")

# Main Page Header
st.title("🧠 Lectura: Offline Study Note Extractor")
st.markdown("Convert long lectures, podcasts, or meeting recordings into structured, timestamped study notes—running 100% locally on your CPU.")

st.markdown("---")

# File Uploader
uploaded_file = st.file_uploader(
    "Upload an audio or video file",
    type=["mp3", "wav", "m4a", "mp4", "ogg"],
    help="Supported formats: MP3, WAV, M4A, MP4"
)

if uploaded_file is not None:
    # Display file details
    st.info(f"📁 Selected file: **{uploaded_file.name}** ({uploaded_file.size / 1024 / 1024:.2f} MB)")
    
    # Process button
    if st.button("🚀 Process Recording", use_container_width=True):
        # Save uploaded file to a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as temp_file:
            temp_file.write(uploaded_file.read())
            temp_file_path = temp_file.name

        try:
            # Step 1: Transcription
            with st.spinner("⏳ Stage 1/2: Transcribing audio locally on CPU (using Whisper)..."):
                start_time = time.time()
                trans_res = transcribe_audio(temp_file_path, model_size=whisper_model_size)
                trans_time = time.time() - start_time
            
            # Step 2: Extraction
            with st.spinner("⏳ Stage 2/2: Extracting structured study notes (using local SLM)..."):
                notes = extract_study_notes(trans_res, model_name=llm_model_name)
            
            st.success("✅ Processing complete!")
            st.markdown("---")
            
            # Layout: Left column (Player & Transcript), Right column (Study Notes)
            col1, col2 = st.columns([1, 1.2])
            
            with col1:
                st.subheader("🎵 Audio Player")
                # Read audio bytes to display in player
                with open(temp_file_path, "rb") as f:
                    audio_bytes = f.read()
                st.audio(audio_bytes, format=f"audio/{os.path.splitext(uploaded_file.name)[1][1:]}")
                
                # Metadata Badges
                st.markdown(f"""
                <div style="margin-top: 10px; margin-bottom: 20px;">
                    <span class="metadata-badge">⏱️ Duration: {trans_res['duration']:.1f}s</span>
                    <span class="metadata-badge">🕒 Process Time: {trans_res['processing_time']:.1f}s</span>
                    <span class="metadata-badge">⚡ RTF: {trans_res['rtf']:.4f}</span>
                </div>
                """, unsafe_allowed_html=True)
                
                # Transcript Accordion
                with st.expander("📝 View Full Transcript", expanded=True):
                    for seg in trans_res["segments"]:
                        st.markdown(f"**`[{seg['timestamp']}]`** {seg['text']}")
            
            with col2:
                st.subheader(f"📚 {notes.get('topic', 'Study Notes')}")
                
                # Key Points
                st.markdown("### 💡 Key Takeaways")
                for point in notes.get("key_points", []):
                    st.markdown(f"- {point}")
                
                # Highlights
                st.markdown("### 📍 Key Highlights")
                for hl in notes.get("timestamped_highlights", []):
                    st.markdown(f"- **`[{hl.get('timestamp')}]`**: {hl.get('summary')}")
                
                # Open Questions
                st.markdown("### ❓ Discussion & Open Questions")
                for q in notes.get("open_questions", []):
                    st.markdown(f"- {q}")

        except Exception as e:
            st.error(f"❌ An error occurred during processing: {e}")
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
else:
    # Instructions when no file is uploaded
    st.markdown("""
    ### ⚙️ How to run locally:
    1. Make sure **Ollama** is running on your machine:
       ```bash
       ollama run qwen2.5:1.5b
       ```
    2. Start this Streamlit app:
       ```bash
       streamlit run streamlit_app.py
       ```
    3. Upload your lecture or podcast recording and click **Process Recording**.
    """)
