from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
import uuid
from datetime import datetime
from typing import Dict

app = FastAPI(title="Text Difference Agent - Test Version")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for testing
uploaded_documents = {}

@app.get("/")
async def root():
    return {"message": "Text Difference Agent API - Test Version"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    doc_id = str(uuid.uuid4())
    file_extension = os.path.splitext(file.filename)[1]
    stored_filename = f"{doc_id}{file_extension}"
    
    # Create uploads directory if it doesn't exist
    upload_dir = "../uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    file_path = os.path.join(upload_dir, stored_filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_size = os.path.getsize(file_path)
        
        document = {
            "id": doc_id,
            "filename": file.filename,
            "file_path": file_path,
            "upload_time": datetime.now(),
            "file_size": file_size
        }
        
        uploaded_documents[doc_id] = document
        
        return {
            "document_id": doc_id,
            "filename": file.filename,
            "file_size": file_size,
            "upload_time": document["upload_time"]
        }
    
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@app.get("/api/documents/{document_id}")
async def get_document(document_id: str):
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")
    
    document = uploaded_documents[document_id]
    return {
        "document_id": document["id"],
        "filename": document["filename"],
        "upload_time": document["upload_time"],
        "file_size": document["file_size"]
    }

@app.post("/api/analysis/start")
async def start_analysis(request: Dict):
    doc1_id = request.get("document1_id")
    doc2_id = request.get("document2_id")
    
    if doc1_id not in uploaded_documents or doc2_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="One or both documents not found")
    
    analysis_id = str(uuid.uuid4())
    
    # Simulate analysis completion for testing
    return {
        "analysis_id": analysis_id,
        "status": "completed",
        "document1": uploaded_documents[doc1_id]["filename"],
        "document2": uploaded_documents[doc2_id]["filename"]
    }

@app.get("/api/analysis/{analysis_id}/status")
async def get_analysis_status(analysis_id: str):
    return {
        "analysis_id": analysis_id,
        "status": "completed",
        "created_at": datetime.now(),
        "completed_at": datetime.now(),
        "error_message": None
    }

@app.get("/api/analysis/{analysis_id}/results")
async def get_analysis_results(analysis_id: str):
    # Return mock results for testing
    return {
        "analysis_id": analysis_id,
        "status": "completed",
        "document1_id": "test1",
        "document2_id": "test2",
        "differences": [
            {
                "type": "modified",
                "method": "basic",
                "similarity_score": 0.85,
                "source_text": "This is the original text from document 1.",
                "target_text": "This is the modified text in document 2.",
                "explanation": "Basic text comparison detected a modification in this section."
            },
            {
                "type": "added",
                "method": "ml",
                "similarity_score": 0.0,
                "source_text": "",
                "target_text": "This is completely new text that was added.",
                "explanation": "ML analysis identified this as new content not present in the source."
            }
        ],
        "summary": {
            "total_differences": 2,
            "basic_matches": 1,
            "ml_matches": 1,
            "bedrock_analysis": 0,
            "overall_similarity": 0.85
        },
        "created_at": datetime.now(),
        "completed_at": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)