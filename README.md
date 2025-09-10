# Text Difference Agent

AI-powered document comparison using progressive analysis: Basic text matching → ML semantic analysis → Amazon Bedrock AI insights.

## Quick Start

### 1. Start the Backend
```bash
./start-backend.sh
```
- Runs on http://localhost:8002
- Features: PDF extraction, Basic analysis, ML analysis, Bedrock integration

### 2. Start the Frontend (in a new terminal)
```bash
./start-frontend.sh  
```
- Runs on http://localhost:3001 (or 3002 if 3001 is busy)
- Features: Drag & drop upload, Real-time progress, Interactive results

### 3. Use the Application
1. Open http://localhost:3001 in your browser
2. Upload two PDF documents using drag & drop
3. Click "Start Analysis" to begin comparison
4. View real-time progress through analysis stages
5. Explore detailed differences with filtering options
6. Check browser console (F12) for detailed logs

## Architecture

**Backend (FastAPI + Python):**
- `app/services/pdf_extractor.py` - PDF text extraction
- `app/services/basic_analyzer.py` - Basic diff analysis  
- `app/services/ml_analyzer.py` - ML semantic analysis
- `app/services/bedrock_analyzer.py` - Amazon Bedrock integration
- `app/services/difference_engine.py` - Progressive analysis orchestration

**Frontend (React + Tailwind):**
- `src/components/DocumentUpload.jsx` - File upload interface
- `src/components/AnalysisProgress.jsx` - Real-time progress tracking
- `src/components/ResultsDisplay.jsx` - Interactive results view
- `src/services/api.js` - API client with logging

## Analysis Workflow

1. **Basic Analysis** - Fast text diff using difflib
2. **ML Analysis** (if >10% differences) - Semantic similarity via sentence-transformers  
3. **Bedrock Analysis** (if complex changes detected) - Advanced AI interpretation

## Dependencies

**Backend:**
- FastAPI, uvicorn, pydantic
- boto3 (AWS Bedrock)
- sentence-transformers, scikit-learn, numpy
- PyPDF2, pdfplumber
- python-dotenv, httpx

**Frontend:**
- React 18, axios
- react-dropzone, tailwindcss
- Console logging with emojis for easy debugging

## Configuration

**Backend (.env):**
```
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
UPLOAD_MAX_SIZE=10485760
UPLOAD_DIR=../uploads
```

**Frontend (.env):**
```
REACT_APP_API_BASE_URL=http://localhost:8002
REACT_APP_MAX_FILE_SIZE=10485760
```