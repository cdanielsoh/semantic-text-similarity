import React, { useState } from 'react';
import DocumentUpload from './components/DocumentUpload';
import AnalysisProgress from './components/AnalysisProgress';
import ResultsDisplay from './components/ResultsDisplay';
import PDFComparison from './components/PDFComparison';
import { startAnalysis, getAnalysisStatus, getAnalysisResults } from './services/api';

const ANALYSIS_STEPS = [
  {
    title: 'Basic Text Analysis',
    description: 'Performing line-by-line comparison and basic diff analysis'
  },
  {
    title: 'ML Semantic Analysis',
    description: 'Analyzing semantic similarities using machine learning models'
  },
  {
    title: 'Bedrock AI Analysis',
    description: 'Advanced contextual analysis using Amazon Bedrock'
  },
  {
    title: 'Results Compilation',
    description: 'Compiling and organizing analysis results'
  }
];

function App() {
  const [documents, setDocuments] = useState({ doc1: null, doc2: null });
  const [analysisState, setAnalysisState] = useState({
    id: null,
    status: 'idle', // idle, running, completed, failed
    currentStep: 0,
    results: null,
    error: null
  });

  // Initialize app with console log
  React.useEffect(() => {
    console.log('🚀 Text Difference Agent initialized');
    console.log('📍 API Base URL:', process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000');
  }, []);

  const handleDocumentUploaded = (docResult, docSlot) => {
    console.log(`📄 Document uploaded to ${docSlot}:`, docResult.filename);
    setDocuments(prev => ({
      ...prev,
      [docSlot]: docResult
    }));
  };

  const handleStartAnalysis = async () => {
    if (!documents.doc1 || !documents.doc2) {
      alert('Please upload both documents first');
      return;
    }

    try {
      const analysisRequest = {
        document1_id: documents.doc1.document_id,
        document2_id: documents.doc2.document_id,
        enable_ml: true,
        enable_bedrock: true,
        similarity_threshold: 0.8
      };

      const result = await startAnalysis(analysisRequest);
      
      console.log('🚀 Analysis started, setting to running state');
      setAnalysisState({
        id: result.analysis_id,
        status: 'running',
        currentStep: 0,
        results: null,
        error: null
      });

      // Start polling for status updates
      pollAnalysisStatus(result.analysis_id);
      
    } catch (error) {
      console.error('Failed to start analysis:', error);
      setAnalysisState(prev => ({
        ...prev,
        status: 'failed',
        error: error.response?.data?.detail || 'Failed to start analysis'
      }));
    }
  };

  const pollAnalysisStatus = async (analysisId) => {
    console.log(`🔄 Starting status polling for analysis: ${analysisId}`);
    
    const poll = async () => {
      try {
        const status = await getAnalysisStatus(analysisId);
        console.log('📊 Poll result:', {
          status: status.status,
          stage: status.current_stage,
          progress: status.progress_percentage
        });
        
        // Update current step based on backend progress
        let currentStep = 0;
        if (status.status === 'running') {
          // Map progress percentage to step
          const progress = status.progress_percentage || 0;
          if (progress >= 90) currentStep = 3;  // Results Compilation
          else if (progress >= 70) currentStep = 2;  // Bedrock Analysis
          else if (progress >= 50) currentStep = 1;  // ML Analysis
          else if (progress >= 25) currentStep = 0;  // Basic Analysis
          console.log(`🔄 Progress: ${progress}% -> Step ${currentStep}`);
        } else if (status.status === 'completed') {
          currentStep = 3;
          console.log('🎉 Analysis completed successfully!');
        }

        setAnalysisState(prev => ({
          ...prev,
          status: status.status,
          currentStep,
          error: status.error_message,
          actualProgress: status.progress_percentage,
          currentStage: status.current_stage
        }));

        if (status.status === 'completed') {
          // Fetch results
          const results = await getAnalysisResults(analysisId);
          setAnalysisState(prev => ({
            ...prev,
            results
          }));
        } else if (status.status === 'running') {
          // Continue polling every 1 second to catch progress updates
          setTimeout(poll, 1000);
        }
        
      } catch (error) {
        console.error('❌ Error polling analysis status:', error);
        setAnalysisState(prev => ({
          ...prev,
          status: 'failed',
          error: 'Failed to get analysis status'
        }));
      }
    };

    poll();
  };

  const handleReset = () => {
    setDocuments({ doc1: null, doc2: null });
    setAnalysisState({
      id: null,
      status: 'idle',
      currentStep: 0,
      results: null,
      error: null
    });
  };

  const canStartAnalysis = documents.doc1 && documents.doc2 && analysisState.status === 'idle';

  // Debug logging
  console.log('📊 Current analysis state:', analysisState);

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="w-full px-4 py-4">
        <div className="w-full">
          {/* Header */}
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Text Difference Agent
            </h1>
            <p className="text-gray-600">
              AI-powered document comparison using basic analysis, ML, and Amazon Bedrock
            </p>
          </div>

          {/* Document Upload Section */}
          {analysisState.status === 'idle' && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
              <div className="space-y-4">
                <h2 className="text-lg font-medium text-gray-900">Document 1</h2>
                {documents.doc1 ? (
                  <div className="bg-white border border-gray-200 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-medium text-gray-900">{documents.doc1.filename}</p>
                        <p className="text-sm text-gray-500">
                          {(documents.doc1.file_size / 1024).toFixed(1)} KB
                        </p>
                      </div>
                      <button
                        onClick={() => setDocuments(prev => ({ ...prev, doc1: null }))}
                        className="text-red-600 hover:text-red-800"
                      >
                        Remove
                      </button>
                    </div>
                  </div>
                ) : (
                  <DocumentUpload onDocumentUploaded={(doc) => handleDocumentUploaded(doc, 'doc1')} />
                )}
              </div>

              <div className="space-y-4">
                <h2 className="text-lg font-medium text-gray-900">Document 2</h2>
                {documents.doc2 ? (
                  <div className="bg-white border border-gray-200 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-medium text-gray-900">{documents.doc2.filename}</p>
                        <p className="text-sm text-gray-500">
                          {(documents.doc2.file_size / 1024).toFixed(1)} KB
                        </p>
                      </div>
                      <button
                        onClick={() => setDocuments(prev => ({ ...prev, doc2: null }))}
                        className="text-red-600 hover:text-red-800"
                      >
                        Remove
                      </button>
                    </div>
                  </div>
                ) : (
                  <DocumentUpload onDocumentUploaded={(doc) => handleDocumentUploaded(doc, 'doc2')} />
                )}
              </div>
            </div>
          )}

          {/* Analysis Controls */}
          {analysisState.status === 'idle' && (
            <div className="text-center mb-8">
              <button
                onClick={handleStartAnalysis}
                disabled={!canStartAnalysis}
                className={`
                  px-6 py-3 rounded-lg font-medium text-white
                  ${canStartAnalysis 
                    ? 'bg-blue-600 hover:bg-blue-700' 
                    : 'bg-gray-400 cursor-not-allowed'
                  }
                `}
              >
                Start Analysis
              </button>
            </div>
          )}

          {/* Analysis Progress */}
          {analysisState.status === 'running' && (
            <div className="mb-8">
              <AnalysisProgress 
                status={analysisState.status}
                currentStep={analysisState.currentStep}
                steps={ANALYSIS_STEPS}
                actualProgress={analysisState.actualProgress}
                currentStage={analysisState.currentStage}
              />
            </div>
          )}

          {/* Error Display */}
          {analysisState.status === 'failed' && (
            <div className="mb-8">
              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <div className="flex items-center">
                  <svg className="w-5 h-5 text-red-500 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <div>
                    <h3 className="text-red-800 font-medium">Analysis Failed</h3>
                    <p className="text-red-700 text-sm mt-1">{analysisState.error}</p>
                  </div>
                </div>
                <button
                  onClick={handleReset}
                  className="mt-4 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
                >
                  Start Over
                </button>
              </div>
            </div>
          )}

          {/* Results Display */}
          {analysisState.status === 'completed' && analysisState.results && (
            <div>
              <div className="mb-6">
                <AnalysisProgress 
                  status={analysisState.status}
                  currentStep={analysisState.currentStep}
                  steps={ANALYSIS_STEPS}
                />
              </div>
              
              {/* PDF Comparison - Now contains all analysis results */}
              <PDFComparison 
                analysisResult={analysisState.results}
                document1={documents.doc1}
                document2={documents.doc2}
              />
              
              <div className="text-center mt-8">
                <button
                  onClick={handleReset}
                  className="px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700"
                >
                  Analyze New Documents
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;