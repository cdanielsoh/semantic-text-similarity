import difflib
from typing import List, Tuple
from app.models.analysis_result import Difference, DifferenceType, AnalysisMethod

class BasicAnalyzer:
    def __init__(self):
        pass
    
    def analyze_differences(self, text1: str, text2: str) -> List[Difference]:
        differences = []
        
        lines1 = text1.splitlines()
        lines2 = text2.splitlines()
        
        # Use SequenceMatcher for more intelligent diff analysis
        matcher = difflib.SequenceMatcher(None, lines1, lines2)
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'delete':
                # Pure deletions - lines that were removed without replacement
                source_lines = lines1[i1:i2]
                source_text = '\n'.join(source_lines).strip()
                
                if source_text:
                    differences.append(Difference(
                        type=DifferenceType.REMOVED,
                        method=AnalysisMethod.BASIC,
                        source_text=source_text,
                        target_text="",
                        similarity_score=0.0
                    ))
            
            elif tag == 'insert':
                # Pure insertions - lines that were added without replacing anything
                target_lines = lines2[j1:j2]
                target_text = '\n'.join(target_lines).strip()
                
                if target_text:
                    differences.append(Difference(
                        type=DifferenceType.ADDED,
                        method=AnalysisMethod.BASIC,
                        source_text="",
                        target_text=target_text,
                        similarity_score=0.0
                    ))
            
            elif tag == 'replace':
                # Modifications - lines that were changed
                source_lines = lines1[i1:i2]
                target_lines = lines2[j1:j2]
                
                source_text = '\n'.join(source_lines).strip()
                target_text = '\n'.join(target_lines).strip()
                
                if source_text and target_text:
                    similarity = difflib.SequenceMatcher(None, source_text, target_text).ratio()
                    
                    differences.append(Difference(
                        type=DifferenceType.MODIFIED,
                        method=AnalysisMethod.BASIC,
                        source_text=source_text,
                        target_text=target_text,
                        similarity_score=similarity
                    ))
        
        return differences
    
    
    def calculate_overall_similarity(self, text1: str, text2: str) -> float:
        return difflib.SequenceMatcher(None, text1, text2).ratio()
    
    def should_escalate_to_ml(self, differences: List[Difference], similarity_score: float) -> bool:
        if len(differences) > 10:
            return True
        
        if similarity_score < 0.8:
            return True
        
        modified_count = sum(1 for diff in differences if diff.type == DifferenceType.MODIFIED)
        if modified_count > 3:
            return True
        
        return False