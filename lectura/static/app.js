document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const setupScreen = document.getElementById('setup-screen');
    const progressScreen = document.getElementById('progress-screen');
    const resultsScreen = document.getElementById('results-screen');
    
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    
    const whisperModel = document.getElementById('whisper-model');
    const llmModel = document.getElementById('llm-model');
    
    const progressStatus = document.getElementById('progress-status');
    const progressBar = document.getElementById('progress-bar');
    
    const audioPlayer = document.getElementById('audio-player');
    const lectureTitle = document.getElementById('lecture-title');
    const metaDuration = document.getElementById('meta-duration');
    const metaRtf = document.getElementById('meta-rtf');
    const metaTime = document.getElementById('meta-time');
    
    const transcriptContent = document.getElementById('transcript-content');
    const notesTopic = document.getElementById('notes-topic');
    const notesKeyPoints = document.getElementById('notes-key-points');
    const notesHighlights = document.getElementById('notes-highlights');
    const notesQuestions = document.getElementById('notes-questions');
    const newBtn = document.getElementById('new-btn');

    let pollInterval = null;

    // Helper: Parse MM:SS to seconds
    function parseTimestamp(timestamp) {
        const parts = timestamp.split(':');
        if (parts.length === 2) {
            return parseInt(parts[0], 10) * 60 + parseInt(parts[1], 10);
        }
        return 0;
    }

    // Helper: Format seconds to MM:SS
    function formatTime(seconds) {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }

    // Dropzone Events
    browseBtn.addEventListener('click', () => fileInput.click());
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            uploadFile(e.target.files[0]);
        }
    });

    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropzone.classList.add('dragover');
    });

    dropzone.addEventListener('dragleave', () => {
        dropzone.classList.remove('dragover');
    });

    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropzone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            uploadFile(e.dataTransfer.files[0]);
        }
    });

    // Upload File
    function uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('model', whisperModel.value);
        formData.append('llm', llmModel.value);

        // Switch to progress screen
        setupScreen.classList.remove('active');
        progressScreen.classList.add('active');
        progressStatus.innerText = 'Uploading file...';
        progressBar.style.width = '15%';

        fetch('/api/process', {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Upload failed');
            }
            return response.json();
        })
        .then(data => {
            const taskId = data.task_id;
            startPolling(taskId);
        })
        .catch(err => {
            alert(`Error uploading file: ${err.message}`);
            resetApp();
        });
    }

    // Polling Status
    function startPolling(taskId) {
        if (pollInterval) clearInterval(pollInterval);
        
        pollInterval = setInterval(() => {
            fetch(`/api/status/${taskId}`)
            .then(response => response.json())
            .then(task => {
                // Update progress UI
                progressBar.style.width = `${task.progress}%`;
                
                if (task.status === 'transcribing') {
                    progressStatus.innerText = 'Transcribing audio...';
                } else if (task.status === 'extracting') {
                    progressStatus.innerText = 'Extracting study notes...';
                } else if (task.status === 'completed') {
                    clearInterval(pollInterval);
                    showResults(taskId, task);
                } else if (task.status === 'failed') {
                    clearInterval(pollInterval);
                    alert(`Processing failed: ${task.error}`);
                    resetApp();
                }
            })
            .catch(err => {
                console.error('Error polling status:', err);
            });
        }, 1500);
    }

    // Show Results
    function showResults(taskId, task) {
        const result = task.result;
        const notes = result.notes;
        
        progressScreen.classList.remove('active');
        resultsScreen.classList.add('active');

        // Configure Player
        lectureTitle.innerText = task.filename;
        audioPlayer.src = `/api/audio/${taskId}`;
        
        metaDuration.innerText = formatTime(result.metadata.duration);
        metaRtf.innerText = result.metadata.rtf.toFixed(4);
        metaTime.innerText = `${result.metadata.processing_time.toFixed(1)}s`;

        // Render Transcript
        transcriptContent.innerHTML = '';
        result.segments.forEach(seg => {
            const segDiv = document.createElement('div');
            segDiv.className = 'transcript-segment';
            
            const timeSpan = document.createElement('span');
            timeSpan.className = 'segment-time';
            timeSpan.innerText = seg.timestamp;
            timeSpan.addEventListener('click', () => {
                audioPlayer.currentTime = seg.start;
                audioPlayer.play();
            });
            
            const textSpan = document.createElement('span');
            textSpan.className = 'segment-text';
            textSpan.innerText = seg.text;
            
            segDiv.appendChild(timeSpan);
            segDiv.appendChild(textSpan);
            transcriptContent.appendChild(segDiv);
        });

        // Render Study Notes
        notesTopic.innerText = notes.topic || 'Structured Study Notes';
        
        // Key Points
        notesKeyPoints.innerHTML = '';
        const keyPoints = notes.key_points || [];
        keyPoints.forEach(point => {
            const li = document.createElement('li');
            li.innerText = point;
            notesKeyPoints.appendChild(li);
        });

        // Highlights
        notesHighlights.innerHTML = '';
        const highlights = notes.timestamped_highlights || [];
        highlights.forEach(hl => {
            const hlDiv = document.createElement('div');
            hlDiv.className = 'highlight-item';
            hlDiv.addEventListener('click', () => {
                const seconds = parseTimestamp(hl.timestamp);
                audioPlayer.currentTime = seconds;
                audioPlayer.play();
            });

            const timeSpan = document.createElement('span');
            timeSpan.className = 'highlight-time';
            timeSpan.innerText = hl.timestamp;

            const descSpan = document.createElement('span');
            descSpan.className = 'highlight-desc';
            descSpan.innerText = hl.summary;

            hlDiv.appendChild(timeSpan);
            hlDiv.appendChild(descSpan);
            notesHighlights.appendChild(hlDiv);
        });

        // Open Questions
        notesQuestions.innerHTML = '';
        const questions = notes.open_questions || [];
        questions.forEach(q => {
            const li = document.createElement('li');
            li.innerText = q;
            notesQuestions.appendChild(li);
        });
    }

    // Reset App
    function resetApp() {
        if (pollInterval) clearInterval(pollInterval);
        audioPlayer.pause();
        audioPlayer.src = '';
        fileInput.value = '';
        
        resultsScreen.classList.remove('active');
        progressScreen.classList.remove('active');
        setupScreen.classList.add('active');
    }

    newBtn.addEventListener('click', resetApp);
});
