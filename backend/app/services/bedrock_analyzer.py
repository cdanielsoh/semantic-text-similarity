import logging
from typing import List, Dict, Any, Optional
from app.models.analysis_result import Difference, DifferenceType, AnalysisMethod
from app.services.structured_analysis_agent import DocumentAnalysisAgent, StructuredOutputAgent
from app.config.settings import AWS_REGION, BEDROCK_MODEL_ID

logger = logging.getLogger(__name__)

class BedrockAnalyzer:
    """
    Enhanced Bedrock analyzer using the correct structured output pattern.
    
    Uses:
    1. DocumentAnalysisAgent - Main agent that performs analysis and generates context
    2. StructuredOutputAgent - Agent that converts analysis context to structured Pydantic models
    
    Pattern: main_agent.analyze() -> context -> structured_agent.structured_output(Model, context)
    """
    
    def __init__(self):
        self.main_agent = None
        self.structured_agent = None
        self._initialize_agents()
    
    def _initialize_agents(self):
        try:
            self.main_agent = DocumentAnalysisAgent()
            self.structured_agent = StructuredOutputAgent()
            logger.info("Bedrock analyzer with main and structured agents initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize analysis agents: {str(e)}")
            raise
    
    def analyze_complex_differences(self, text1: str, text2: str, 
                                  basic_differences: List[Difference], 
                                  ml_differences: List[Difference]) -> List[Difference]:
        """
        Analyze complex differences using the main agent + structured output pattern.
        
        Args:
            text1: Original document text
            text2: Modified document text
            basic_differences: Results from basic analysis
            ml_differences: Results from ML analysis
            
        Returns:
            List of Difference objects from Bedrock analysis
        """
        if not self._agents_available():
            logger.warning("Analysis agents not available")
            return []
        
        bedrock_differences = []
        
        try:
            # Step 1: Use main agent to identify and analyze context pairs
            context_pairs = self._identify_context_dependent_changes(text1, text2)
            
            # Step 2: Analyze each context pair with main agent, then structure with structured agent
            contextual_analysis_contexts = []
            for source_context, target_context in context_pairs:
                # Main agent analyzes the difference
                analysis_context = self.main_agent.analyze_contextual_difference(source_context, target_context)
                contextual_analysis_contexts.append(analysis_context)
                
                # Structured agent extracts structured data from the analysis
                structured_analysis = self.structured_agent.extract_contextual_analysis(analysis_context)
                
                if structured_analysis.has_significant_difference:
                    difference = self._convert_to_difference(structured_analysis, source_context, target_context)
                    if difference:
                        bedrock_differences.append(difference)
            
            # Step 3: Perform document-level analysis using the same pattern
            doc_analysis_context = self.main_agent.analyze_document_level_changes(text1, text2)
            structured_doc_analysis = self.structured_agent.extract_document_analysis(doc_analysis_context)
            
            doc_difference = self._convert_doc_analysis_to_difference(structured_doc_analysis)
            if doc_difference:
                bedrock_differences.append(doc_difference)
            
            # Store contexts and structured results for overall summary
            self._last_analysis_contexts = contextual_analysis_contexts
            self._last_doc_context = doc_analysis_context
            self._last_structured_analyses = [
                self.structured_agent.extract_contextual_analysis(ctx) for ctx in contextual_analysis_contexts
            ]
            self._last_structured_doc_analysis = structured_doc_analysis
            
        except Exception as e:
            logger.error(f"Error in structured Bedrock analysis: {str(e)}")
        
        return bedrock_differences
    
    def _identify_context_dependent_changes(self, text1: str, text2: str) -> List[tuple]:
        """
        Identify context-dependent changes by finding similar paragraphs.
        
        Args:
            text1: Original text
            text2: Modified text
            
        Returns:
            List of (source, target) paragraph pairs for analysis
        """
        paragraphs1 = [p.strip() for p in text1.split('\n\n') if p.strip()]
        paragraphs2 = [p.strip() for p in text2.split('\n\n') if p.strip()]
        
        context_pairs = []
        
        # Find similar paragraphs for contextual analysis
        for i, p1 in enumerate(paragraphs1):
            for j, p2 in enumerate(paragraphs2):
                # Check if paragraphs are similar in length (potential matches)
                if len(p1) > 50 and len(p2) > 50:  # Only analyze substantial paragraphs
                    if abs(len(p1) - len(p2)) / max(len(p1), len(p2)) < 0.4:
                        context_pairs.append((p1, p2))
                        if len(context_pairs) >= 3:  # Limit to avoid too many API calls
                            break
            if len(context_pairs) >= 3:
                break
        
        return context_pairs
    
    def _convert_to_difference(self, structured_analysis, source_text: str, target_text: str) -> Optional[Difference]:
        """
        Convert structured analysis to Difference object.
        
        Args:
            structured_analysis: ContextualDifferenceAnalysis result from structured agent
            source_text: Original text
            target_text: Modified text
            
        Returns:
            Difference object or None
        """
        try:
            similarity_score = self._convert_significance_to_similarity(
                structured_analysis.significance_level, 
                structured_analysis.confidence_score
            )
            
            # Create rich explanation from structured data
            explanation = f"{structured_analysis.difference_type.title()} difference ({structured_analysis.significance_level}): {structured_analysis.explanation}"
            if structured_analysis.key_changes:
                explanation += f"\n\nKey changes identified:\n" + "\n".join([f"• {change}" for change in structured_analysis.key_changes])
            explanation += f"\n\nConfidence: {structured_analysis.confidence_score:.1%}"
            
            return Difference(
                type=DifferenceType.MODIFIED,
                method=AnalysisMethod.BEDROCK,
                source_text=source_text[:200] + "..." if len(source_text) > 200 else source_text,
                target_text=target_text[:200] + "..." if len(target_text) > 200 else target_text,
                similarity_score=similarity_score,
                explanation=explanation
            )
        except Exception as e:
            logger.error(f"Error converting structured analysis to difference: {str(e)}")
            return None
    
    def _convert_doc_analysis_to_difference(self, structured_doc_analysis) -> Optional[Difference]:
        """
        Convert structured document-level analysis to Difference object.
        
        Args:
            structured_doc_analysis: DocumentLevelAnalysis result from structured agent
            
        Returns:
            Difference object or None
        """
        try:
            explanation = f"""Document-level analysis: {structured_doc_analysis.overall_change_summary}

STRUCTURAL CHANGES:
{chr(10).join([f"• {change}" for change in structured_doc_analysis.structural_changes]) if structured_doc_analysis.structural_changes else "• None identified"}

CONTENT CHANGES:
{chr(10).join([f"• {change}" for change in structured_doc_analysis.content_changes]) if structured_doc_analysis.content_changes else "• None identified"}

PURPOSE SHIFT: {structured_doc_analysis.purpose_shift or "No significant purpose change detected"}

SIGNIFICANCE ASSESSMENT: {structured_doc_analysis.significance_assessment}

IMPACT ASSESSMENT: {structured_doc_analysis.impact_assessment}

RECOMMENDED REVIEW AREAS:
{chr(10).join([f"• {area}" for area in structured_doc_analysis.recommended_review_areas]) if structured_doc_analysis.recommended_review_areas else "• No specific areas flagged"}"""
            
            return Difference(
                type=DifferenceType.MODIFIED,
                method=AnalysisMethod.BEDROCK,
                source_text="[Document Level Analysis]",
                target_text="[Document Level Analysis]",
                similarity_score=None,
                explanation=explanation
            )
        except Exception as e:
            logger.error(f"Error converting structured document analysis to difference: {str(e)}")
            return None
    
    def _convert_significance_to_similarity(self, significance_level: str, confidence_score: float) -> float:
        """
        Convert significance level and confidence to similarity score.
        Higher significance = lower similarity.
        
        Args:
            significance_level: Level of significance (minor, moderate, major, critical)
            confidence_score: Confidence in the analysis (0.0 to 1.0)
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        base_similarity = {
            "critical": 0.1,
            "major": 0.3,
            "moderate": 0.6,
            "minor": 0.8
        }.get(significance_level.lower(), 0.5)
        
        # Adjust based on confidence - more confidence in the difference = lower similarity
        adjusted_similarity = base_similarity * (2 - confidence_score)
        return max(0.0, min(1.0, adjusted_similarity))
    
    def generate_overall_comment(self, text1: str, text2: str, all_differences: List[Difference]) -> str:
        """
        Generate an overall analysis comment using the main agent + structured output pattern.
        
        Args:
            text1: Original document text
            text2: Modified document text
            all_differences: All differences found across analysis methods
            
        Returns:
            Comprehensive analysis summary
        """
        if not self._agents_available():
            return "Analysis agents not available for generating overall comment."
        
        try:
            # Get counts by analysis method
            basic_diffs = [d for d in all_differences if d.method == AnalysisMethod.BASIC]
            ml_diffs = [d for d in all_differences if d.method == AnalysisMethod.ML]
            
            # Use stored analysis contexts from the last run
            contextual_contexts = getattr(self, '_last_analysis_contexts', [])
            
            # Step 1: Use main agent to generate overall analysis context
            overall_analysis_context = self.main_agent.generate_overall_analysis(
                text1=text1,
                text2=text2,
                basic_diff_count=len(basic_diffs),
                ml_diff_count=len(ml_diffs),
                contextual_summaries=contextual_contexts
            )
            
            # Step 2: Use structured agent to extract structured summary from the context
            structured_summary = self.structured_agent.extract_overall_summary(overall_analysis_context)
            
            # Step 3: Format the structured summary into a comprehensive comment
            comment = f"""EXECUTIVE SUMMARY
{structured_summary.executive_summary}

KEY FINDINGS
{chr(10).join([f"• {finding}" for finding in structured_summary.key_findings])}

CHANGE CATEGORIES
{', '.join(structured_summary.change_categories)}

RISK ASSESSMENT
{structured_summary.risk_assessment}

STAKEHOLDER IMPACT
{structured_summary.stakeholder_impact}

RECOMMENDATIONS
{chr(10).join([f"• {rec}" for rec in structured_summary.recommendations])}

NEXT STEPS
{chr(10).join([f"• {step}" for step in structured_summary.next_steps])}

ANALYSIS SUMMARY
• Total differences found: {len(all_differences)}
• Basic analysis: {len(basic_diffs)} differences
• ML analysis: {len(ml_diffs)} differences  
• Advanced analysis: {len([d for d in all_differences if d.method == AnalysisMethod.BEDROCK])} differences
• Contextual analyses performed: {len(contextual_contexts)}"""
            
            return comment
            
        except Exception as e:
            logger.error(f"Error generating structured overall comment: {str(e)}")
            return f"Error generating comprehensive summary: {str(e)}"
    
    def get_last_analysis_details(self) -> Dict[str, Any]:
        """
        Get detailed structured analysis results from the last run.
        
        Returns:
            Dictionary containing detailed analysis results
        """
        return {
            "raw_contextual_contexts": getattr(self, '_last_analysis_contexts', []),
            "raw_document_context": getattr(self, '_last_doc_context', None),
            "structured_contextual_analyses": getattr(self, '_last_structured_analyses', []),
            "structured_document_analysis": getattr(self, '_last_structured_doc_analysis', None)
        }
    
    def _agents_available(self) -> bool:
        """Check if both agents are available for use"""
        return (self.main_agent and self.main_agent.is_available() and 
                self.structured_agent and self.structured_agent.is_available())