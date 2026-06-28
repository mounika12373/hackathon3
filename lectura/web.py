import os
import uuid
import shutil
import threading
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from lectura.core import transcribe_audio, extract_study_notes

app = FastAPI(title="Lectura - Offline Study Note Extractor")

# Define directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
UPLOAD_DIR = os.path.join(os.path.dirname(BASE_DIR), "uploads")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

# In-memory task database
# Statuses: "uploading", "transcribing", "extracting", "completed", "failed"
TASKS = {}

def run_pipeline_background(task_id: str, file_path: str, model_size: str, llm_model: str):
    try:
        # Step 1: Transcribe
        TASKS[task_id]["status"] = "transcribing"
        TASKS[task_id]["progress"] = 30
        trans_res = transcribe_audio(file_path, model_size=model_size)
        
        # Step 2: Extract notes
        TASKS[task_id]["status"] = "extracting"
        TASKS[task_id]["progress"] = 70
        notes = extract_study_notes(trans_res, model_name=llm_model)
        
        # Step 3: Complete
        TASKS[task_id]["status"] = "completed"
        TASKS[task_id]["progress"] = 100
        TASKS[task_id]["result"] = {
            "notes": notes,
            "metadata": {
                "duration": trans_res["duration"],
                "processing_time": trans_res["processing_time"],
                "rtf": trans_res["rtf"]
            },
            "segments": trans_res["segments"]
        }
    except Exception as e:
        print(f"[ERROR] Task {task_id} failed: {e}")
        TASKS[task_id]["status"] = "failed"
        TASKS[task_id]["error"] = str(e)

@app.post("/api/process")
def process_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    model: str = "base",
    llm: str = "qwen2.5:1.5b"
):
    task_id = str(uuid.uuid4())
    file_ext = os.path.splitext(file.filename)[1]
    saved_file_name = f"{task_id}{file_ext}"
    saved_file_path = os.path.join(UPLOAD_DIR, saved_file_name)
    
    # Save the uploaded file
    try:
        with open(saved_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {e}")
        
    TASKS[task_id] = {
        "status": "pending",
        "progress": 10,
        "filename": file.filename,
        "saved_path": saved_file_path,
        "error": None,
        "result": None
    }
    
    # Start the background task
    background_tasks.add_task(
        run_pipeline_background,
        task_id,
        saved_file_path,
        model,
        llm
    )
    
    return {"task_id": task_id, "status": "pending"}

@app.get("/api/status/{task_id}")
def get_status(task_id: str):
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail="Task not found")
    return TASKS[task_id]

@app.get("/api/audio/{task_id}")
def get_audio(task_id: str):
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail="Task not found")
    file_path = TASKS[task_id]["saved_path"]
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Audio file not found on disk")
    return FileResponse(file_path)

# Serve index.html at root
@app.get("/")
def read_root():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Welcome to Lectura Web UI. Static files are missing."}

# Mount static files (HTML/CSS/JS)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

def start_server(host: str = "127.0.0.1", port: int = 8000):
    import uvicorn
    print(f"Starting Lectura Web server at http://{host}:{port}...")
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    import os
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    start_server(host=host, port=port)
