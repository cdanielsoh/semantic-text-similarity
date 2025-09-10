import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Tuple
import logging
from app.models.analysis_result import Difference, DifferenceType, AnalysisMethod

logger = logging.getLogger(__name__)

class MLAnalyzer:
    def __init__(self):
        self.model = None
        self._load_model()
    
    def _load_model(self):
        try:
            logger.info("Loading sentence transformer model...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load ML model: {str(e)}")
            raise
    
    def analyze_semantic_differences(self, text1: str, text2: str, basic_differences: List[Difference]) -> List[Difference]:
        if not self.model:
            logger.warning("ML model not available, skipping ML analysis")
            return []
        
        ml_differences = []
        
        sentences1 = self._split_into_sentences(text1)
        sentences2 = self._split_into_sentences(text2)
        
        if len(sentences1) == 0 or len(sentences2) == 0:
            return ml_differences
        
        try:
            embeddings1 = self.model.encode(sentences1)
            embeddings2 = self.model.encode(sentences2)
            
            similarity_matrix = cosine_similarity(embeddings1, embeddings2)
            
            unmatched_sentences1, unmatched_sentences2 = self._find_unmatched_sentences(
                sentences1, sentences2, similarity_matrix, threshold=0.8
            )
            
            for sentence in unmatched_sentences1:
                ml_differences.append(Difference(
                    type=DifferenceType.REMOVED,
                    method=AnalysisMethod.ML,
                    source_text=sentence,
                    target_text="",
                    similarity_score=0.0,
                    explanation="Sentence not found in target document based on semantic similarity"
                ))
            
            for sentence in unmatched_sentences2:
                ml_differences.append(Difference(
                    type=DifferenceType.ADDED,
                    method=AnalysisMethod.ML,
                    source_text="",
                    target_text=sentence,
                    similarity_score=0.0,
                    explanation="New sentence in target document based on semantic similarity"
                ))
            
            semantic_modifications = self._find_semantic_modifications(
                sentences1, sentences2, similarity_matrix, threshold_low=0.5, threshold_high=0.8
            )
            
            ml_differences.extend(semantic_modifications)
            
        except Exception as e:
            logger.error(f"Error in ML analysis: {str(e)}")
        
        return ml_differences
    
    def _split_into_sentences(self, text: str) -> List[str]:
        import re
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
        return sentences
    
    def _find_unmatched_sentences(self, sentences1: List[str], sentences2: List[str], 
                                 similarity_matrix: np.ndarray, threshold: float = 0.8) -> Tuple[List[str], List[str]]:
        
        unmatched1 = []
        unmatched2 = []
        
        matched_indices2 = set()
        
        for i, sentence1 in enumerate(sentences1):
            max_similarity = np.max(similarity_matrix[i])
            if max_similarity < threshold:
                unmatched1.append(sentence1)
            else:
                best_match_idx = np.argmax(similarity_matrix[i])
                matched_indices2.add(best_match_idx)
        
        for j, sentence2 in enumerate(sentences2):
            if j not in matched_indices2:
                max_similarity = np.max(similarity_matrix[:, j])
                if max_similarity < threshold:
                    unmatched2.append(sentence2)
        
        return unmatched1, unmatched2
    
    def _find_semantic_modifications(self, sentences1: List[str], sentences2: List[str], 
                                   similarity_matrix: np.ndarray, threshold_low: float = 0.5, 
                                   threshold_high: float = 0.8) -> List[Difference]:
        
        modifications = []
        
        for i, sentence1 in enumerate(sentences1):
            best_match_idx = np.argmax(similarity_matrix[i])
            best_similarity = similarity_matrix[i][best_match_idx]
            
            if threshold_low <= best_similarity < threshold_high:
                sentence2 = sentences2[best_match_idx]
                
                modifications.append(Difference(
                    type=DifferenceType.MODIFIED,
                    method=AnalysisMethod.ML,
                    source_text=sentence1,
                    target_text=sentence2,
                    similarity_score=float(best_similarity),
                    explanation=f"Semantically similar but different sentences (similarity: {best_similarity:.2f})"
                ))
        
        return modifications
    
    def calculate_document_similarity(self, text1: str, text2: str) -> float:
        if not self.model:
            return 0.0
        
        try:
            doc1_embedding = self.model.encode([text1])
            doc2_embedding = self.model.encode([text2])
            
            similarity = cosine_similarity(doc1_embedding, doc2_embedding)[0][0]
            return float(similarity)
        
        except Exception as e:
            logger.error(f"Error calculating document similarity: {str(e)}")
            return 0.0
    
    def should_escalate_to_bedrock(self, ml_differences: List[Difference], doc_similarity: float) -> bool:
        complex_modifications = sum(1 for diff in ml_differences 
                                  if diff.type == DifferenceType.MODIFIED and 
                                  diff.similarity_score and diff.similarity_score < 0.7)
        
        if complex_modifications > 2:
            return True
        
        if doc_similarity < 0.6:
            return True
        
        ambiguous_differences = sum(1 for diff in ml_differences 
                                  if diff.similarity_score and 0.4 < diff.similarity_score < 0.7)
        
        if ambiguous_differences > 1:
            return True
        
        return False