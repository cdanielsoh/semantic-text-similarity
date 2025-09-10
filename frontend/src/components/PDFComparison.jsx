import React, { useState, useEffect } from 'react';
import { getDocumentText } from '../services/api';

const PDFComparison = ({ analysisResult, document1, document2 }) => {
  const [pdfUrls, setPdfUrls] = useState({ pdf1: null, pdf2: null });
  const [selectedDifference, setSelectedDifference] = useState(null);
  const [showDifferencePopup, setShowDifferencePopup] = useState(false);
  const [showOverlay, setShowOverlay] = useState(true);
  const [viewMode, setViewMode] = useState('pdf'); // 'pdf' or 'text'
  const [documentTexts, setDocumentTexts] = useState({ doc1: '', doc2: '' });

  useEffect(() => {
    if (document1 && document2) {
      // Create URLs for the PDFs
      const baseUrl = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8002';
      setPdfUrls({
        pdf1: `${baseUrl}/api/documents/${document1.document_id}/preview`,
        pdf2: `${baseUrl}/api/documents/${document2.document_id}/preview`
      });
      console.log('📄 PDF URLs set:', {
        pdf1: `${baseUrl}/api/documents/${document1.document_id}/preview`,
        pdf2: `${baseUrl}/api/documents/${document2.document_id}/preview`
      });

      // Fetch document texts for highlighting
      fetchDocumentTexts();
    }
  }, [document1, document2]);

  // Close popup when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (showDifferencePopup && !event.target.closest('.difference-popup')) {
        setShowDifferencePopup(false);
      }
    };

    if (showDifferencePopup) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [showDifferencePopup]);

  const fetchDocumentTexts = async () => {
    try {
      const [text1, text2] = await Promise.all([
        getDocumentText(document1.document_id),
        getDocumentText(document2.document_id)
      ]);
      
      setDocumentTexts({
        doc1: text1.text_content,
        doc2: text2.text_content
      });
    } catch (error) {
      console.error('❌ Error fetching document texts:', error);
    }
  };

  const getDifferenceColor = (type) => {
    switch (type) {
      case 'added':
        return 'bg-green-200 border-green-400';
      case 'removed':
        return 'bg-red-200 border-red-400';
      case 'modified':
        return 'bg-yellow-200 border-yellow-400';
      default:
        return 'bg-gray-200 border-gray-400';
    }
  };

  const getMethodBadge = (method) => {
    const colors = {
      'basic': 'bg-gray-500',
      'ml': 'bg-blue-500',
      'bedrock': 'bg-purple-500'
    };
    return colors[method] || 'bg-gray-500';
  };

  const highlightTextDifferences = (text, isSource = true) => {
    if (!selectedDifference || !text) return text;
    
    const diff = selectedDifference;
    let highlightedText = text;
    
    if (isSource && diff.source_text) {
      const searchText = diff.source_text.trim();
      if (searchText && text.includes(searchText)) {
        const regex = new RegExp(`(${escapeRegex(searchText)})`, 'gi');
        highlightedText = text.replace(regex, `<mark class="bg-red-200 px-1 rounded">$1</mark>`);
      }
    } else if (!isSource && diff.target_text) {
      const searchText = diff.target_text.trim();
      if (searchText && text.includes(searchText)) {
        const regex = new RegExp(`(${escapeRegex(searchText)})`, 'gi');
        highlightedText = text.replace(regex, `<mark class="bg-green-200 px-1 rounded">$1</mark>`);
      }
    }
    
    return highlightedText;
  };

  const escapeRegex = (string) => {
    return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  };

  const handleDifferenceClick = (diff) => {
    setSelectedDifference(diff);
    setShowDifferencePopup(true);
    console.log('🔍 Selected difference:', diff);
    
    // Auto-switch to text mode when highlighting
    if (viewMode === 'pdf') {
      setViewMode('text');
    }
  };

  if (!analysisResult || !document1 || !document2) {
    return null;
  }

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6 mb-4 w-full min-w-0">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-semibold text-gray-900">Document Analysis Results</h2>
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setViewMode('pdf')}
              className={`px-4 py-2 rounded text-sm font-medium ${
                viewMode === 'pdf' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              PDF View
            </button>
            <button
              onClick={() => setViewMode('text')}
              className={`px-4 py-2 rounded text-sm font-medium ${
                viewMode === 'text' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              Text View
            </button>
          </div>
          {viewMode === 'text' && (
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={showOverlay}
                onChange={(e) => setShowOverlay(e.target.checked)}
                className="mr-2"
              />
              <span className="text-sm text-gray-600">Highlight differences</span>
            </label>
          )}
        </div>
      </div>

      {/* Main Layout: Document Comparison (left) | Navigation (middle) | Summary (right) */}
      <div className="grid grid-cols-12 gap-6 h-[70vh] w-full min-w-0 overflow-hidden">
        
        {/* LEFT: Document Comparison (responsive columns) */}
        <div className="col-span-12 md:col-span-8 lg:col-span-8 xl:col-span-9 min-w-0 h-full overflow-hidden">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 h-full min-w-0 overflow-hidden">
            {/* Document 1 */}
            <div className="border border-gray-300 rounded-lg overflow-hidden flex flex-col h-full">
              <div className="bg-gray-50 px-4 py-2 border-b flex-shrink-0">
                <h3 className="font-medium text-gray-900">{document1.filename}</h3>
                <p className="text-sm text-gray-500">Original Document</p>
              </div>
              <div className="relative flex-1 overflow-hidden min-h-0">
                {viewMode === 'pdf' ? (
                  /* PDF Viewer */
                  pdfUrls.pdf1 ? (
                    <div className="w-full h-full bg-white border">
                      <object
                        data={`${pdfUrls.pdf1}#view=FitH&toolbar=0`}
                        type="application/pdf"
                        className="w-full h-full"
                      >
                        <iframe
                          src={`https://docs.google.com/gview?url=${encodeURIComponent(pdfUrls.pdf1)}&embedded=true`}
                          className="w-full h-full border-0"
                          title={`PDF: ${document1.filename}`}
                        >
                          <div className="flex items-center justify-center h-full bg-gray-50">
                            <div className="text-center">
                              <p className="text-gray-600 mb-2">PDF Preview Not Available</p>
                              <a 
                                href={pdfUrls.pdf1} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                className="text-blue-600 hover:text-blue-800 underline"
                              >
                                Open PDF in new tab
                              </a>
                            </div>
                          </div>
                        </iframe>
                      </object>
                    </div>
                  ) : (
                    <div className="h-full bg-gray-100 flex items-center justify-center">
                      <div className="text-center">
                        <svg className="w-12 h-12 text-gray-400 mx-auto mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                        </svg>
                        <p className="text-gray-500 text-sm">Loading PDF...</p>
                      </div>
                    </div>
                  )
                ) : (
                  /* Text Viewer */
                  <div className="w-full h-full bg-white p-4 overflow-y-auto text-sm scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-gray-100">
                    {documentTexts.doc1 ? (
                      showOverlay && selectedDifference ? (
                        <div 
                          dangerouslySetInnerHTML={{
                            __html: highlightTextDifferences(documentTexts.doc1, true)
                          }}
                          className="whitespace-pre-wrap"
                        />
                      ) : (
                        <div className="whitespace-pre-wrap">
                          {documentTexts.doc1}
                        </div>
                      )
                    ) : (
                      <div className="flex items-center justify-center h-full text-gray-500">
                        Loading text content...
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>

            {/* Document 2 */}
            <div className="border border-gray-300 rounded-lg overflow-hidden flex flex-col h-full">
              <div className="bg-gray-50 px-4 py-2 border-b flex-shrink-0">
                <h3 className="font-medium text-gray-900">{document2.filename}</h3>
                <p className="text-sm text-gray-500">Comparison Document</p>
              </div>
              <div className="relative flex-1 overflow-hidden min-h-0">
                {viewMode === 'pdf' ? (
                  /* PDF Viewer */
                  pdfUrls.pdf2 ? (
                    <div className="w-full h-full bg-white border">
                      <object
                        data={`${pdfUrls.pdf2}#view=FitH&toolbar=0`}
                        type="application/pdf"
                        className="w-full h-full"
                      >
                        <iframe
                          src={`https://docs.google.com/gview?url=${encodeURIComponent(pdfUrls.pdf2)}&embedded=true`}
                          className="w-full h-full border-0"
                          title={`PDF: ${document2.filename}`}
                        >
                          <div className="flex items-center justify-center h-full bg-gray-50">
                            <div className="text-center">
                              <p className="text-gray-600 mb-2">PDF Preview Not Available</p>
                              <a 
                                href={pdfUrls.pdf2} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                className="text-blue-600 hover:text-blue-800 underline"
                              >
                                Open PDF in new tab
                              </a>
                            </div>
                          </div>
                        </iframe>
                      </object>
                    </div>
                  ) : (
                    <div className="h-full bg-gray-100 flex items-center justify-center">
                      <div className="text-center">
                        <svg className="w-12 h-12 text-gray-400 mx-auto mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                        </svg>
                        <p className="text-gray-500 text-sm">Loading PDF...</p>
                      </div>
                    </div>
                  )
                ) : (
                  /* Text Viewer */
                  <div className="w-full h-full bg-white p-4 overflow-y-auto text-sm scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-gray-100">
                    {documentTexts.doc2 ? (
                      showOverlay && selectedDifference ? (
                        <div 
                          dangerouslySetInnerHTML={{
                            __html: highlightTextDifferences(documentTexts.doc2, false)
                          }}
                          className="whitespace-pre-wrap"
                        />
                      ) : (
                        <div className="whitespace-pre-wrap">
                          {documentTexts.doc2}
                        </div>
                      )
                    ) : (
                      <div className="flex items-center justify-center h-full text-gray-500">
                        Loading text content...
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* MIDDLE: Navigation Panel (responsive columns) */}
        <div className="col-span-12 md:col-span-2 lg:col-span-2 xl:col-span-2 min-w-0 h-full overflow-hidden">
          <div className="border border-gray-200 rounded-lg p-4 h-full min-w-0 flex flex-col">
            <div className="flex-shrink-0">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Differences</h3>
              <div className="text-xs text-gray-500 mb-3">
                {analysisResult.differences?.length || 0} found
              </div>
            </div>
            <div className="space-y-2 flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-gray-100 min-h-0">
              {analysisResult.differences?.map((diff, index) => (
                <button
                  key={index}
                  onClick={() => handleDifferenceClick(diff)}
                  className={`
                    w-full text-left p-3 rounded-lg border transition-colors
                    ${selectedDifference === diff 
                      ? 'border-blue-500 bg-blue-50' 
                      : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                    }
                  `}
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className={`text-xs px-2 py-1 rounded-full text-white ${getMethodBadge(diff.method)}`}>
                      {diff.method.toUpperCase()}
                    </span>
                    <span className={`text-xs px-2 py-1 rounded-full ${getDifferenceColor(diff.type)}`}>
                      {diff.type}
                    </span>
                  </div>
                  <p className="text-xs text-gray-700 leading-relaxed">
                    {diff.source_text && diff.target_text 
                      ? `"${diff.source_text.substring(0, 25)}..." → "${diff.target_text.substring(0, 25)}..."`
                      : diff.source_text 
                        ? `"${diff.source_text.substring(0, 35)}..."`
                        : `"${diff.target_text.substring(0, 35)}..."`
                    }
                  </p>
                  {diff.similarity_score && (
                    <div className="text-xs text-gray-500 mt-1">
                      {(diff.similarity_score * 100).toFixed(0)}% similarity
                    </div>
                  )}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* RIGHT: Summary Panel (responsive columns) */}
        <div className="col-span-12 md:col-span-2 lg:col-span-2 xl:col-span-1 min-w-0 h-full overflow-hidden">
          <div className="border border-gray-200 rounded-lg p-4 h-full min-w-0 flex flex-col">
            <h3 className="text-lg font-medium text-gray-900 mb-4 flex-shrink-0">Analysis Summary</h3>
            <div className="space-y-4 flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-gray-100 min-h-0">
              <div>
                <div className="text-sm text-gray-600">Overall Similarity</div>
                <div className="text-2xl font-semibold text-gray-900">
                  {analysisResult.summary?.overall_similarity 
                    ? (analysisResult.summary.overall_similarity * 100).toFixed(1) + '%' 
                    : analysisResult.overall_similarity 
                      ? (analysisResult.overall_similarity * 100).toFixed(1) + '%'
                      : 'N/A'
                  }
                </div>
              </div>
              
              <div>
                <div className="text-sm text-gray-600">Analysis Methods Used</div>
                <div className="flex flex-wrap gap-1 mt-1">
                  {[...new Set(analysisResult.differences?.map(d => d.method) || [])].map(method => (
                    <span 
                      key={method}
                      className={`text-xs px-2 py-1 rounded-full text-white ${getMethodBadge(method)}`}
                    >
                      {method.toUpperCase()}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <div className="text-sm text-gray-600">Change Types</div>
                <div className="space-y-1 mt-1">
                  {Object.entries(
                    (analysisResult.differences || []).reduce((acc, diff) => {
                      acc[diff.type] = (acc[diff.type] || 0) + 1;
                      return acc;
                    }, {})
                  ).map(([type, count]) => (
                    <div key={type} className="flex justify-between text-xs">
                      <span className="capitalize">{type}</span>
                      <span className="font-medium">{count}</span>
                    </div>
                  ))}
                </div>
              </div>

              {analysisResult.summary && (
                <div>
                  <div className="text-sm text-gray-600 mb-2">Analysis Breakdown</div>
                  <div className="space-y-2">
                    <div className="flex justify-between text-xs">
                      <span>Total Differences</span>
                      <span className="font-medium">{analysisResult.summary.total_differences}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span>Basic Analysis</span>
                      <span className="font-medium">{analysisResult.summary.basic_matches}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span>ML Analysis</span>
                      <span className="font-medium">{analysisResult.summary.ml_matches}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span>Bedrock Analysis</span>
                      <span className="font-medium">{analysisResult.summary.bedrock_analysis}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Animated Difference Details Popup */}
      <div className={`
        fixed bottom-6 right-6 z-50 max-w-2xl w-full mx-6
        transition-all duration-300 ease-in-out transform
        ${showDifferencePopup && selectedDifference 
          ? 'translate-y-0 opacity-100 scale-100' 
          : 'translate-y-full opacity-0 scale-95 pointer-events-none'
        }
      `}>
        <div className="bg-white rounded-lg shadow-2xl border border-gray-200 p-6 max-h-[70vh] overflow-y-auto difference-popup">
          <div className="flex justify-between items-start mb-4">
            <h4 className="text-lg font-semibold text-gray-900">Difference Details</h4>
            <button
              onClick={() => setShowDifferencePopup(false)}
              className="text-gray-400 hover:text-gray-600 transition-colors p-1 rounded"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
          
          {selectedDifference && (
            <div className="space-y-4">
              <div className="flex items-center space-x-3">
                <span className={`text-xs px-3 py-1 rounded-full text-white ${getMethodBadge(selectedDifference.method)}`}>
                  {selectedDifference.method.toUpperCase()}
                </span>
                <span className={`text-xs px-3 py-1 rounded-full ${getDifferenceColor(selectedDifference.type)}`}>
                  {selectedDifference.type}
                </span>
                {selectedDifference.similarity_score && (
                  <span className="text-xs text-gray-600 bg-gray-100 px-2 py-1 rounded">
                    {(selectedDifference.similarity_score * 100).toFixed(1)}% similarity
                  </span>
                )}
              </div>

              <div className="space-y-4">
                {selectedDifference.source_text && (
                  <div>
                    <div className="font-medium text-red-700 text-sm mb-2">Original Text:</div>
                    <div className="text-red-700 bg-red-50 p-3 rounded border border-red-200 max-h-48 overflow-y-auto">
                      <pre className="whitespace-pre-wrap text-xs leading-relaxed">{selectedDifference.source_text}</pre>
                    </div>
                  </div>
                )}
                {selectedDifference.target_text && (
                  <div>
                    <div className="font-medium text-green-700 text-sm mb-2">Changed Text:</div>
                    <div className="text-green-700 bg-green-50 p-3 rounded border border-green-200 max-h-48 overflow-y-auto">
                      <pre className="whitespace-pre-wrap text-xs leading-relaxed">{selectedDifference.target_text}</pre>
                    </div>
                  </div>
                )}
              </div>

              {selectedDifference.explanation && (
                <div>
                  <div className="font-medium text-blue-700 text-sm mb-2">Analysis:</div>
                  <div className="text-blue-700 bg-blue-50 p-3 rounded border border-blue-200">
                    <p className="text-xs leading-relaxed">{selectedDifference.explanation}</p>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PDFComparison;