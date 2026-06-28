#!/bin/bash
# Start Ollama in the background
echo "Starting Ollama..."
ollama serve > /var/log/ollama.log 2>&1 &

# Wait for Ollama to start
echo "Waiting for Ollama to start..."
until curl -s http://127.0.0.1:11434/api/tags > /dev/null; do
    sleep 1
done
echo "Ollama started!"

# Pull the model
echo "Pulling Qwen model..."
ollama pull qwen2.5:1.5b

# Pre-download the Whisper model so it's cached in the Docker image
echo "Caching Whisper model..."
python -c "from faster_whisper import WhisperModel; WhisperModel('base', device='cpu', compute_type='int8')"

# Start the Streamlit web server
echo "Starting Streamlit web server..."
streamlit run streamlit_app.py --server.port 7860 --server.address 0.0.0.0
