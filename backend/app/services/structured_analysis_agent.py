import logging
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from strands import Agent
from app.config.settings import BEDROCK_MODEL_ID

logger = logging.getLogger(__name__)

class ContextualDifferenceAnalysis(BaseModel):
    """Structured output model for contextual difference analysis"""
    has_significant_difference: bool = Field(description="Whether there is a significant difference between the texts")
    difference_type: str = Field(description="Type of difference: semantic, structural, factual, or stylistic")
    significance_level: str = Field(description="Level of significance: minor, moderate, major, or critical")
    explanation: str = Field(description="Detailed explanation of the differences and their significance")
    confidence_score: float = Field(description="Confidence in the analysis (0.0 to 1.0)", ge=0.0, le=1.0)
    key_changes: List[str] = Field(description="List of specific key changes identified")

class DocumentLevelAnalysis(BaseModel):
    """Structured output model for document-level analysis"""
    overall_change_summary: str = Field(description="High-level summary of all changes between documents")
    structural_changes: List[str] = Field(description="List of structural modifications identified")
    content_changes: List[str] = Field(description="List of key content modifications")
    purpose_shift: Optional[str] = Field(description="Description of any change in document purpose or objective")
    significance_assessment: str = Field(description="Overall assessment of change significance")
    recommended_review_areas: List[str] = Field(description="Areas that require human review or attention")
    impact_assessment: str = Field(description="Assessment of the potential impact of these changes")

class OverallAnalysisSummary(BaseModel):
    """Structured output model for overall analysis summary"""
    executive_summary: str = Field(description="Executive summary of the document comparison")
    key_findings: List[str] = Field(description="List of key findings from the analysis")
    change_categories: List[str] = Field(description="Categories of changes identified")
    risk_assessment: str = Field(description="Assessment of risks associated with the changes")
    recommendations: List[str] = Field(description="Specific recommendations based on the analysis")
    stakeholder_impact: str = Field(description="Impact on stakeholders")
    next_steps: List[str] = Field(description="Recommended next steps")

class DocumentAnalysisAgent:
    """
    Main analysis agent that performs document comparison analysis.
    This agent does the actual thinking and analysis work.
    """
    
    def __init__(self):
        self.main_agent = None
        self._initialize_main_agent()
    
    def _initialize_main_agent(self):
        try:
            self.main_agent = Agent(
                system_prompt="""You are an expert document analysis assistant specializing in detecting and analyzing differences between text documents.

Your expertise includes:
1. Identifying meaningful semantic, structural, factual, and stylistic differences
2. Assessing the significance and business impact of changes
3. Providing detailed, actionable insights for stakeholders
4. Categorizing changes by type, significance, and potential impact
5. Making specific recommendations based on analysis findings

Always provide:
- Accurate assessments reflecting your analysis
- Specific, actionable insights rather than general observations
- Clear explanations that help users understand the nature and importance of changes
- Risk assessments and recommendations for next steps

Be thorough, precise, and focus on providing value to business stakeholders who need to understand document changes."""
            )
            logger.info("Main document analysis agent initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize main analysis agent: {str(e)}")
            raise
    
    def analyze_contextual_difference(self, source_text: str, target_text: str) -> str:
        """
        Analyze contextual differences between two text passages.
        Returns raw analysis context that can be structured later.
        
        Args:
            source_text: The original text passage
            target_text: The modified text passage
            
        Returns:
            Raw analysis context as string
        """
        try:
            prompt = f"""
            Analyze the contextual differences between these two text passages:
            
            Original text:
            {source_text}
            
            Modified text:
            {target_text}
            
            Provide a comprehensive analysis focusing on:
            1. Whether there are significant differences and their type (semantic, structural, factual, stylistic)
            2. The level of significance (minor, moderate, major, critical)
            3. Detailed explanation of what changed and why it matters
            4. Your confidence in this assessment
            5. Specific key changes identified
            
            Be thorough in your analysis and provide specific details about the differences you observe.
            """
            
            response = self.main_agent(prompt)
            return response.message if hasattr(response, 'message') else str(response)
            
        except Exception as e:
            logger.error(f"Error in main contextual analysis: {str(e)}")
            return f"Analysis failed: {str(e)}"
    
    def analyze_document_level_changes(self, text1: str, text2: str) -> str:
        """
        Perform comprehensive document-level analysis.
        Returns raw analysis context that can be structured later.
        
        Args:
            text1: The original document text
            text2: The modified document text
            
        Returns:
            Raw analysis context as string
        """
        try:
            prompt = f"""
            Perform a comprehensive document-level analysis of these two documents:
            
            Original document (first 1000 characters):
            {text1[:1000]}
            
            Modified document (first 1000 characters):
            {text2[:1000]}
            
            Provide a thorough analysis covering:
            1. Overall summary of changes between documents
            2. Structural modifications (formatting, organization, sections)
            3. Content changes (additions, deletions, modifications)
            4. Any shifts in document purpose or objective
            5. Assessment of overall significance
            6. Areas requiring human review or attention
            7. Impact assessment of the changes
            
            Be comprehensive and provide detailed insights about the document-level changes.
            """
            
            response = self.main_agent(prompt)
            return response.message if hasattr(response, 'message') else str(response)
            
        except Exception as e:
            logger.error(f"Error in main document analysis: {str(e)}")
            return f"Document analysis failed: {str(e)}"
    
    def generate_overall_analysis(self, text1: str, text2: str, 
                                basic_diff_count: int = 0,
                                ml_diff_count: int = 0,
                                contextual_summaries: List[str] = None) -> str:
        """
        Generate overall analysis summary.
        Returns raw analysis context that can be structured later.
        
        Args:
            text1: Original document text
            text2: Modified document text
            basic_diff_count: Number of basic differences found
            ml_diff_count: Number of ML differences found
            contextual_summaries: List of contextual analysis summaries
            
        Returns:
            Raw overall analysis context as string
        """
        try:
            contextual_info = ""
            if contextual_summaries:
                contextual_info = f"\n\nKey contextual findings:\n" + "\n".join([f"- {summary[:200]}..." for summary in contextual_summaries[:3]])
            
            prompt = f"""
            Generate a comprehensive executive summary for a document comparison analysis.
            
            Analysis Context:
            - Basic analysis differences found: {basic_diff_count}
            - ML analysis differences found: {ml_diff_count}
            - Contextual analyses performed: {len(contextual_summaries or [])}
            {contextual_info}
            
            Documents being compared:
            Original: {text1[:500]}...
            Modified: {text2[:500]}...
            
            Provide a comprehensive executive summary that includes:
            1. High-level summary suitable for executives and stakeholders
            2. Key findings that matter most to business operations
            3. Categorization of the types of changes
            4. Risk assessment of the implications
            5. Specific, actionable recommendations
            6. Assessment of stakeholder impact
            7. Clear next steps for action
            
            Make this summary comprehensive and actionable for business decision-makers.
            """
            
            response = self.main_agent(prompt)
            return response.message if hasattr(response, 'message') else str(response)
            
        except Exception as e:
            logger.error(f"Error generating overall analysis: {str(e)}")
            return f"Overall analysis failed: {str(e)}"
    
    def is_available(self) -> bool:
        """Check if the agent is available for use"""
        return self.main_agent is not None


class StructuredOutputAgent:
    """
    Separate agent specifically for converting analysis context into structured output.
    This agent takes the main agent's analysis and formats it into structured Pydantic models.
    """
    
    def __init__(self):
        self.structured_agent = None
        self._initialize_structured_agent()
    
    def _initialize_structured_agent(self):
        try:
            self.structured_agent = Agent(
                system_prompt="""You are a structured data extraction specialist. Your job is to take analysis content and extract structured information into specific formats.

You excel at:
1. Identifying key structured data points from analysis text
2. Categorizing information accurately 
3. Providing confidence scores and assessments
4. Extracting actionable recommendations and next steps
5. Organizing information into clear, structured formats

Always ensure your structured outputs are:
- Accurate to the source analysis
- Complete with all required fields
- Properly categorized and scored
- Actionable and useful for business decisions"""
            )
            logger.info("Structured output agent initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize structured output agent: {str(e)}")
            raise
    
    def extract_contextual_analysis(self, analysis_context: str) -> ContextualDifferenceAnalysis:
        """
        Extract structured contextual analysis from raw analysis context.
        
        Args:
            analysis_context: Raw analysis text from main agent
            
        Returns:
            Structured ContextualDifferenceAnalysis
        """
        try:
            prompt = f"""
            Based on the following analysis, extract structured information about contextual differences:
            
            Analysis Context:
            {analysis_context}
            
            Extract and structure this information appropriately for the contextual difference analysis format.
            """
            
            result = self.structured_agent.structured_output(ContextualDifferenceAnalysis, prompt)
            return result
            
        except Exception as e:
            logger.error(f"Error extracting structured contextual analysis: {str(e)}")
            # Return default structure on error
            return ContextualDifferenceAnalysis(
                has_significant_difference=False,
                difference_type="unknown",
                significance_level="minor",
                explanation=f"Extraction failed: {str(e)}",
                confidence_score=0.0,
                key_changes=[]
            )
    
    def extract_document_analysis(self, analysis_context: str) -> DocumentLevelAnalysis:
        """
        Extract structured document-level analysis from raw analysis context.
        
        Args:
            analysis_context: Raw analysis text from main agent
            
        Returns:
            Structured DocumentLevelAnalysis
        """
        try:
            prompt = f"""
            Based on the following document analysis, extract structured information:
            
            Analysis Context:
            {analysis_context}
            
            Extract and structure this information appropriately for the document-level analysis format.
            """
            
            result = self.structured_agent.structured_output(DocumentLevelAnalysis, prompt)
            return result
            
        except Exception as e:
            logger.error(f"Error extracting structured document analysis: {str(e)}")
            # Return default structure on error
            return DocumentLevelAnalysis(
                overall_change_summary=f"Extraction failed: {str(e)}",
                structural_changes=[],
                content_changes=[],
                purpose_shift=None,
                significance_assessment="Unable to assess",
                recommended_review_areas=["Manual review required due to extraction failure"],
                impact_assessment="Unknown impact due to extraction failure"
            )
    
    def extract_overall_summary(self, analysis_context: str) -> OverallAnalysisSummary:
        """
        Extract structured overall summary from raw analysis context.
        
        Args:
            analysis_context: Raw analysis text from main agent
            
        Returns:
            Structured OverallAnalysisSummary
        """
        try:
            prompt = f"""
            Based on the following overall analysis, extract structured summary information:
            
            Analysis Context:
            {analysis_context}
            
            Extract and structure this information appropriately for the overall analysis summary format.
            """
            
            result = self.structured_agent.structured_output(OverallAnalysisSummary, prompt)
            return result
            
        except Exception as e:
            logger.error(f"Error extracting structured overall summary: {str(e)}")
            # Return default structure on error
            return OverallAnalysisSummary(
                executive_summary=f"Analysis completed but extraction failed: {str(e)}",
                key_findings=["Analysis completed but summary extraction failed"],
                change_categories=["Unknown"],
                risk_assessment="Unable to assess due to extraction failure",
                recommendations=["Manual review recommended due to extraction error"],
                stakeholder_impact="Unknown impact",
                next_steps=["Investigate extraction failure", "Perform manual review"]
            )
    
    def is_available(self) -> bool:
        """Check if the agent is available for use"""
        return self.structured_agent is not None