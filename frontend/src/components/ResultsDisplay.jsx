import React, { useState } from 'react';

const ResultsDisplay = ({ analysisResult }) => {
  const [selectedMethod, setSelectedMethod] = useState('all');
  const [selectedType, setSelectedType] = useState('all');

  if (!analysisResult || !analysisResult.differences) {
    return null;
  }

  const { differences, summary } = analysisResult;

  const filteredDifferences = differences.filter(diff => {
    const methodMatch = selectedMethod === 'all' || diff.method === selectedMethod;
    const typeMatch = selectedType === 'all' || diff.type === selectedType;
    return methodMatch && typeMatch;
  });

  const getMethodBadgeColor = (method) => {
    switch (method) {
      case 'basic':
        return 'bg-gray-100 text-gray-800';
      case 'ml':
        return 'bg-blue-100 text-blue-800';
      case 'bedrock':
        return 'bg-purple-100 text-purple-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getTypeBadgeColor = (type) => {
    switch (type) {
      case 'added':
        return 'bg-green-100 text-green-800';
      case 'removed':
        return 'bg-red-100 text-red-800';
      case 'modified':
        return 'bg-yellow-100 text-yellow-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getSimilarityColor = (score) => {
    if (!score) return 'text-gray-500';
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.5) return 'text-yellow-600';
    return 'text-red-600';
  };

  return (
    <div className="space-y-6">
      {/* Summary */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Analysis Summary</h2>
        
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">{summary?.total_differences || 0}</div>
            <div className="text-sm text-gray-500">Total Differences</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-600">{summary?.basic_matches || 0}</div>
            <div className="text-sm text-gray-500">Basic Analysis</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">{summary?.ml_matches || 0}</div>
            <div className="text-sm text-gray-500">ML Analysis</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-600">{summary?.bedrock_analysis || 0}</div>
            <div className="text-sm text-gray-500">Bedrock Insights</div>
          </div>
        </div>

        <div className="text-center">
          <div className="text-lg">
            <span className="text-gray-600">Overall Similarity: </span>
            <span className={`font-semibold ${getSimilarityColor(summary?.overall_similarity)}`}>
              {((summary?.overall_similarity || 0) * 100).toFixed(1)}%
            </span>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white border border-gray-200 rounded-lg p-4">
        <div className="flex flex-wrap gap-4">
          <div className="flex items-center space-x-2">
            <label className="text-sm font-medium text-gray-700">Method:</label>
            <select 
              value={selectedMethod} 
              onChange={(e) => setSelectedMethod(e.target.value)}
              className="border border-gray-300 rounded px-3 py-1 text-sm"
            >
              <option value="all">All Methods</option>
              <option value="basic">Basic</option>
              <option value="ml">ML</option>
              <option value="bedrock">Bedrock</option>
            </select>
          </div>
          
          <div className="flex items-center space-x-2">
            <label className="text-sm font-medium text-gray-700">Type:</label>
            <select 
              value={selectedType} 
              onChange={(e) => setSelectedType(e.target.value)}
              className="border border-gray-300 rounded px-3 py-1 text-sm"
            >
              <option value="all">All Types</option>
              <option value="added">Added</option>
              <option value="removed">Removed</option>
              <option value="modified">Modified</option>
            </select>
          </div>
        </div>
      </div>

      {/* Differences List */}
      <div className="bg-white border border-gray-200 rounded-lg">
        <div className="p-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">
            Differences ({filteredDifferences.length})
          </h3>
        </div>
        
        <div className="divide-y divide-gray-200">
          {filteredDifferences.length === 0 ? (
            <div className="p-6 text-center text-gray-500">
              No differences found with the current filters.
            </div>
          ) : (
            filteredDifferences.map((diff, index) => (
              <div key={index} className="p-4 hover:bg-gray-50">
                <div className="flex flex-wrap items-center gap-2 mb-3">
                  <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getMethodBadgeColor(diff.method)}`}>
                    {diff.method.toUpperCase()}
                  </span>
                  <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getTypeBadgeColor(diff.type)}`}>
                    {diff.type.toUpperCase()}
                  </span>
                  {diff.similarity_score !== null && diff.similarity_score !== undefined && (
                    <span className={`text-xs font-medium ${getSimilarityColor(diff.similarity_score)}`}>
                      Similarity: {(diff.similarity_score * 100).toFixed(1)}%
                    </span>
                  )}
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {diff.source_text && (
                    <div>
                      <div className="text-xs font-medium text-gray-500 mb-1">Source:</div>
                      <div className="text-sm bg-red-50 border border-red-200 rounded p-2">
                        {diff.source_text}
                      </div>
                    </div>
                  )}
                  
                  {diff.target_text && (
                    <div>
                      <div className="text-xs font-medium text-gray-500 mb-1">Target:</div>
                      <div className="text-sm bg-green-50 border border-green-200 rounded p-2">
                        {diff.target_text}
                      </div>
                    </div>
                  )}
                </div>
                
                {diff.explanation && (
                  <div className="mt-3">
                    <div className="text-xs font-medium text-gray-500 mb-1">Analysis:</div>
                    <div className="text-sm text-gray-700 bg-blue-50 border border-blue-200 rounded p-2">
                      {diff.explanation}
                    </div>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default ResultsDisplay;