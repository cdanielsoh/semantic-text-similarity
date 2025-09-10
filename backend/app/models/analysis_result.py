from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime

class AnalysisStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class DifferenceType(str, Enum):
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"

class AnalysisMethod(str, Enum):
    BASIC = "basic"
    ML = "ml"
    BEDROCK = "bedrock"

class Difference(BaseModel):
    type: DifferenceType
    method: AnalysisMethod
    similarity_score: Optional[float] = None
    source_text: str
    target_text: str
    explanation: Optional[str] = None
    source_position: Optional[Dict[str, int]] = None
    target_position: Optional[Dict[str, int]] = None

class AnalysisSummary(BaseModel):
    total_differences: int
    basic_matches: int
    ml_matches: int
    bedrock_analysis: int
    overall_similarity: float

class AnalysisRequest(BaseModel):
    document1_id: str
    document2_id: str
    enable_ml: bool = True
    enable_bedrock: bool = True
    similarity_threshold: float = 0.8

class AnalysisResult(BaseModel):
    analysis_id: str
    status: AnalysisStatus
    document1_id: str
    document2_id: str
    differences: List[Difference] = []
    summary: Optional[AnalysisSummary] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    current_stage: Optional[str] = None
    progress_percentage: Optional[int] = None