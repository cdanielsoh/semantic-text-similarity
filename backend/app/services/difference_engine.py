import uuid
from datetime import datetime
from typing import List, Dict, Any
import logging
import time
import asyncio

from app.models.analysis_result import (
    AnalysisResult, AnalysisStatus, AnalysisSummary, 
    Difference, AnalysisMethod, AnalysisRequest
)
from app.services.pdf_extractor import PDFExtractor
from app.services.basic_analyzer import BasicAnalyzer
from app.services.ml_analyzer import MLAnalyzer
from app.services.bedrock_analyzer import BedrockAnalyzer

logger = logging.getLogger(__name__)

class DifferenceEngine:
    def __init__(self):
        self.pdf_extractor = PDFExtractor()
        self.basic_analyzer = BasicAnalyzer()
        self.ml_analyzer = None
        self.bedrock_analyzer = None
        
        self._initialize_analyzers()
        
        self.active_analyses: Dict[str, AnalysisResult] = {}
    
    def _initialize_analyzers(self):
        try:
            self.ml_analyzer = MLAnalyzer()
            logger.info("ML analyzer initialized")
        except Exception as e:
            logger.warning(f"ML analyzer initialization failed: {str(e)}")
        
        try:
            self.bedrock_analyzer = BedrockAnalyzer()
            logger.info("Bedrock analyzer initialized")
        except Exception as e:
            logger.warning(f"Bedrock analyzer initialization failed: {str(e)}")
    
    def start_analysis(self, request: AnalysisRequest, doc1_path: str, doc2_path: str) -> str:
        analysis_id = str(uuid.uuid4())
        
        analysis_result = AnalysisResult(
            analysis_id=analysis_id,
            status=AnalysisStatus.RUNNING,  # Start as running immediately
            document1_id=request.document1_id,
            document2_id=request.document2_id,
            created_at=datetime.now(),
            current_stage="Basic Text Analysis",
            progress_percentage=0
        )
        
        self.active_analyses[analysis_id] = analysis_result
        
        # Start analysis in background (simulate async with threading for now)
        import threading
        thread = threading.Thread(
            target=self._perform_analysis_with_delays,
            args=(analysis_id, request, doc1_path, doc2_path)
        )
        thread.daemon = True
        thread.start()
        
        return analysis_id
    
    def _perform_analysis_with_delays(self, analysis_id: str, request: AnalysisRequest, 
                                    doc1_path: str, doc2_path: str):
        """Perform analysis with realistic delays between stages for progress tracking"""
        try:
            self._perform_analysis(analysis_id, request, doc1_path, doc2_path)
        except Exception as e:
            logger.error(f"Analysis failed for {analysis_id}: {str(e)}")
            analysis = self.active_analyses[analysis_id]
            analysis.status = AnalysisStatus.FAILED
            analysis.error_message = str(e)
    
    def _perform_analysis(self, analysis_id: str, request: AnalysisRequest, 
                         doc1_path: str, doc2_path: str):
        
        analysis = self.active_analyses[analysis_id]
        analysis.status = AnalysisStatus.RUNNING
        
        logger.info(f"Starting analysis {analysis_id}")
        
        # Stage 1: Text Extraction and Basic Analysis
        analysis.current_stage = "Basic Text Analysis"
        analysis.progress_percentage = 25
        logger.info(f"Stage 1: Extracting text from documents")
        
        text1 = self.pdf_extractor.extract_text(doc1_path)
        text2 = self.pdf_extractor.extract_text(doc2_path)
        
        logger.info(f"Extracted text lengths: {len(text1)}, {len(text2)}")
        
        all_differences = []
        
        # Perform basic analysis
        logger.info(f"Performing basic text analysis")
        basic_differences = self.basic_analyzer.analyze_differences(text1, text2)
        basic_similarity = self.basic_analyzer.calculate_overall_similarity(text1, text2)
        
        all_differences.extend(basic_differences)
        logger.info(f"Basic analysis completed: {len(basic_differences)} differences")
        
        # Update progress after basic analysis is done
        analysis.progress_percentage = 40
        
        ml_differences = []
        ml_similarity = basic_similarity
        
        # Determine which stages will run to calculate appropriate progress increments
        will_run_ml = (request.enable_ml and self.ml_analyzer and 
                      self.basic_analyzer.should_escalate_to_ml(basic_differences, basic_similarity))
        will_run_bedrock = (request.enable_bedrock and self.bedrock_analyzer and self.ml_analyzer)
        
        # Calculate progress increments based on active stages
        if will_run_ml and will_run_bedrock:
            # All stages: Basic(40%) -> ML(60%) -> Bedrock(90%) -> Compile(100%)
            ml_progress, bedrock_progress, compile_progress = 60, 90, 95
        elif will_run_ml and not will_run_bedrock:
            # No Bedrock: Basic(40%) -> ML(80%) -> Compile(95%)  
            ml_progress, bedrock_progress, compile_progress = 80, 90, 95
        elif not will_run_ml and will_run_bedrock:
            # No ML: Basic(40%) -> Bedrock(90%) -> Compile(95%)
            ml_progress, bedrock_progress, compile_progress = 60, 90, 95
        else:
            # Only Basic: Basic(80%) -> Compile(95%)
            ml_progress, bedrock_progress, compile_progress = 80, 90, 95

        # Stage 2: ML Analysis
        if will_run_ml:
            analysis.current_stage = "ML Semantic Analysis"
            analysis.progress_percentage = 50
            logger.info("Escalating to ML analysis")
            
            ml_differences = self.ml_analyzer.analyze_semantic_differences(text1, text2, basic_differences)
            ml_similarity = self.ml_analyzer.calculate_document_similarity(text1, text2)
            all_differences.extend(ml_differences)
            logger.info(f"ML analysis completed: {len(ml_differences)} additional differences")
            
            # Mark ML as completed with adaptive progress
            analysis.progress_percentage = ml_progress
        else:
            # If ML is skipped, update to appropriate progress level
            logger.info("ML analysis skipped")
            analysis.progress_percentage = ml_progress
        
        bedrock_differences = []
        
        # Stage 3: Bedrock Analysis (the long-running stage)  
        if will_run_bedrock and self.ml_analyzer.should_escalate_to_bedrock(ml_differences, ml_similarity):
            analysis.current_stage = "Bedrock AI Analysis"
            analysis.progress_percentage = 70
            logger.info("Escalating to Bedrock analysis")
            
            # This is naturally slow - no artificial delays needed
            bedrock_differences = self.bedrock_analyzer.analyze_complex_differences(
                text1, text2, basic_differences, ml_differences
            )
            all_differences.extend(bedrock_differences)
            logger.info(f"Bedrock analysis completed: {len(bedrock_differences)} additional insights")
            
            # Mark Bedrock as completed with adaptive progress
            analysis.progress_percentage = bedrock_progress
        else:
            # If Bedrock is skipped, update to appropriate progress level
            logger.info("Bedrock analysis skipped")
            analysis.progress_percentage = bedrock_progress
        
        # Stage 4: Results Compilation
        analysis.current_stage = "Results Compilation"
        analysis.progress_percentage = compile_progress
        logger.info("Compiling results")
        
        # Add 1 second delay for compilation as requested
        time.sleep(1.0)
        
        summary = self._create_summary(all_differences, basic_similarity)
        
        analysis.differences = all_differences
        analysis.summary = summary
        analysis.current_stage = "Completed"
        analysis.progress_percentage = 100
        analysis.status = AnalysisStatus.COMPLETED
        analysis.completed_at = datetime.now()
        
        logger.info(f"Analysis {analysis_id} completed with {len(all_differences)} total differences")
    
    def _create_summary(self, differences: List[Difference], overall_similarity: float) -> AnalysisSummary:
        basic_count = sum(1 for d in differences if d.method == AnalysisMethod.BASIC)
        ml_count = sum(1 for d in differences if d.method == AnalysisMethod.ML)
        bedrock_count = sum(1 for d in differences if d.method == AnalysisMethod.BEDROCK)
        
        return AnalysisSummary(
            total_differences=len(differences),
            basic_matches=basic_count,
            ml_matches=ml_count,
            bedrock_analysis=bedrock_count,
            overall_similarity=overall_similarity
        )
    
    def get_analysis_status(self, analysis_id: str) -> AnalysisResult:
        if analysis_id not in self.active_analyses:
            raise ValueError(f"Analysis {analysis_id} not found")
        
        return self.active_analyses[analysis_id]
    
    def get_analysis_results(self, analysis_id: str) -> AnalysisResult:
        analysis = self.get_analysis_status(analysis_id)
        
        if analysis.status != AnalysisStatus.COMPLETED:
            raise ValueError(f"Analysis {analysis_id} is not completed yet")
        
        return analysis
    
    def cancel_analysis(self, analysis_id: str) -> bool:
        if analysis_id in self.active_analyses:
            analysis = self.active_analyses[analysis_id]
            if analysis.status == AnalysisStatus.RUNNING:
                analysis.status = AnalysisStatus.FAILED
                analysis.error_message = "Analysis cancelled by user"
                return True
        return False