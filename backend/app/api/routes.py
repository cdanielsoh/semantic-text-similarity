import os
import uuid
import shutil
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from typing import Dict, Any

from app.models.document import Document, DocumentUpload
from app.models.analysis_result import AnalysisRequest, AnalysisResult
from app.services.difference_engine import DifferenceEngine
from app.config.settings import UPLOAD_DIR, UPLOAD_MAX_SIZE

router = APIRouter()

uploaded_documents: Dict[str, Document] = {}
difference_engine = DifferenceEngine()

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    if file.size and file.size > UPLOAD_MAX_SIZE:
        raise HTTPException(status_code=400, detail=f"File size exceeds {UPLOAD_MAX_SIZE} bytes")
    
    doc_id = str(uuid.uuid4())
    file_extension = os.path.splitext(file.filename)[1]
    stored_filename = f"{doc_id}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, stored_filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_size = os.path.getsize(file_path)
        
        document = Document(
            id=doc_id,
            filename=file.filename,
            file_path=file_path,
            upload_time=datetime.now(),
            file_size=file_size
        )
        
        uploaded_documents[doc_id] = document
        
        print(f"📄 Document stored: {doc_id} -> {file.filename}")
        print(f"📂 Total documents in memory: {len(uploaded_documents)}")
        
        return {
            "document_id": doc_id,
            "filename": file.filename,
            "file_size": file_size,
            "upload_time": document.upload_time
        }
    
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@router.get("/documents/{document_id}")
async def get_document(document_id: str):
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")
    
    document = uploaded_documents[document_id]
    return {
        "document_id": document.id,
        "filename": document.filename,
        "upload_time": document.upload_time,
        "file_size": document.file_size
    }

@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")
    
    document = uploaded_documents[document_id]
    
    try:
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
        
        del uploaded_documents[document_id]
        
        return {"message": "Document deleted successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")

@router.post("/analysis/start")
async def start_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
    if request.document1_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document 1 not found")
    
    if request.document2_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document 2 not found")
    
    doc1 = uploaded_documents[request.document1_id]
    doc2 = uploaded_documents[request.document2_id]
    
    try:
        analysis_id = difference_engine.start_analysis(request, doc1.file_path, doc2.file_path)
        
        return {
            "analysis_id": analysis_id,
            "status": "started",
            "document1": doc1.filename,
            "document2": doc2.filename
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start analysis: {str(e)}")

@router.get("/analysis/{analysis_id}/status")
async def get_analysis_status(analysis_id: str):
    try:
        analysis = difference_engine.get_analysis_status(analysis_id)
        
        return {
            "analysis_id": analysis.analysis_id,
            "status": analysis.status,
            "created_at": analysis.created_at,
            "completed_at": analysis.completed_at,
            "error_message": analysis.error_message,
            "current_stage": analysis.current_stage,
            "progress_percentage": analysis.progress_percentage
        }
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analysis status: {str(e)}")

@router.get("/analysis/{analysis_id}/results")
async def get_analysis_results(analysis_id: str):
    try:
        analysis = difference_engine.get_analysis_results(analysis_id)
        return analysis
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analysis results: {str(e)}")

@router.post("/analysis/{analysis_id}/cancel")
async def cancel_analysis(analysis_id: str):
    try:
        cancelled = difference_engine.cancel_analysis(analysis_id)
        
        if cancelled:
            return {"message": "Analysis cancelled successfully"}
        else:
            return {"message": "Analysis could not be cancelled (may have already completed)"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to cancel analysis: {str(e)}")

@router.get("/results/{analysis_id}/summary")
async def get_analysis_summary(analysis_id: str):
    try:
        analysis = difference_engine.get_analysis_results(analysis_id)
        
        return {
            "analysis_id": analysis.analysis_id,
            "summary": analysis.summary,
            "total_differences": len(analysis.differences),
            "status": analysis.status
        }
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analysis summary: {str(e)}")

@router.get("/results/{analysis_id}/differences")
async def get_analysis_differences(analysis_id: str):
    try:
        analysis = difference_engine.get_analysis_results(analysis_id)
        
        return {
            "analysis_id": analysis.analysis_id,
            "differences": analysis.differences,
            "total_count": len(analysis.differences)
        }
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analysis differences: {str(e)}")

@router.get("/documents/{document_id}/preview")
async def get_document_file(document_id: str):
    """Serve the actual PDF file for preview"""
    print(f"🔍 Looking for document: {document_id}")
    print(f"📂 Available documents: {list(uploaded_documents.keys())}")
    
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail=f"Document {document_id} not found. Available: {list(uploaded_documents.keys())}")
    
    document = uploaded_documents[document_id]
    print(f"📄 Found document: {document.filename} at {document.file_path}")
    
    if not os.path.exists(document.file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
    
    return FileResponse(
        document.file_path,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "inline; filename=" + document.filename,
            "Cache-Control": "no-cache"
        }
    )

@router.get("/documents/{document_id}/text")
async def get_document_text(document_id: str):
    """Extract and return text content from document"""
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")
    
    document = uploaded_documents[document_id]
    
    if not os.path.exists(document.file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
    
    try:
        # Use the PDF extractor to get text content
        from app.services.pdf_extractor import PDFExtractor
        extractor = PDFExtractor()
        text_content = extractor.extract_text(document.file_path)
        
        return {
            "document_id": document_id,
            "filename": document.filename,
            "text_content": text_content
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to extract text: {str(e)}")