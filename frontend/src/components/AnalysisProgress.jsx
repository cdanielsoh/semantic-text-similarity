import React from 'react';

const AnalysisProgress = ({ status, currentStep, steps, actualProgress, currentStage }) => {
  const getStepStatus = (stepIndex) => {
    if (stepIndex < currentStep) return 'completed';
    if (stepIndex === currentStep) return 'current';
    return 'pending';
  };

  const getStepColor = (stepStatus) => {
    switch (stepStatus) {
      case 'completed':
        return 'bg-green-500 text-white';
      case 'current':
        return 'bg-blue-500 text-white animate-pulse';
      case 'pending':
        return 'bg-gray-200 text-gray-500';
      default:
        return 'bg-gray-200 text-gray-500';
    }
  };

  const getConnectorColor = (stepIndex) => {
    return stepIndex < currentStep ? 'bg-green-500' : 'bg-gray-200';
  };

  if (status === 'pending') {
    return (
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-yellow-800">Preparing Analysis</h3>
          <span className="text-sm text-yellow-600">0%</span>
        </div>
        
        {/* Animated progress bar */}
        <div className="mb-4">
          <div className="w-full bg-yellow-200 rounded-full h-2 overflow-hidden">
            <div className="h-2 bg-gradient-to-r from-yellow-400 to-yellow-500 rounded-full animate-pulse" style={{ width: '25%' }} />
          </div>
        </div>
        
        <div className="flex items-center">
          <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-yellow-600 mr-3"></div>
          <span className="text-yellow-700">Initializing document analysis...</span>
          <div className="ml-auto flex space-x-1">
            <div className="w-2 h-2 bg-yellow-500 rounded-full animate-bounce"></div>
            <div className="w-2 h-2 bg-yellow-500 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
            <div className="w-2 h-2 bg-yellow-500 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
          </div>
        </div>
      </div>
    );
  }

  if (status === 'failed') {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <div className="flex items-center">
          <svg className="w-5 h-5 text-red-500 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span className="text-red-700">Analysis failed</span>
        </div>
      </div>
    );
  }

  if (status === 'completed') {
    return (
      <div className="bg-green-50 border border-green-200 rounded-lg p-4">
        <div className="flex items-center">
          <svg className="w-5 h-5 text-green-500 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
          <span className="text-green-700">Analysis completed successfully</span>
        </div>
      </div>
    );
  }

  // Use actual backend progress if available, otherwise calculate from steps
  const progressPercentage = actualProgress || ((currentStep + 1) / steps.length) * 100;

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-medium text-gray-900">Analysis Progress</h3>
        <span className="text-sm text-gray-500">{Math.round(progressPercentage)}%</span>
      </div>
      
      {/* Progress Bar */}
      <div className="mb-6">
        <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
          <div 
            className="h-2 bg-gradient-to-r from-blue-500 to-blue-600 rounded-full transition-all duration-500 ease-out"
            style={{ width: `${progressPercentage}%` }}
          />
        </div>
        <div className="flex justify-between text-xs text-gray-400 mt-1">
          <span>Starting</span>
          <span>Complete</span>
        </div>
      </div>
      
      <div className="relative">
        {steps.map((step, index) => {
          const stepStatus = getStepStatus(index);
          return (
            <div key={index} className="relative flex items-center mb-6 last:mb-0">
              {/* Step number/icon */}
              <div className={`
                flex items-center justify-center w-8 h-8 rounded-full text-sm font-medium
                ${getStepColor(stepStatus)}
              `}>
                {stepStatus === 'completed' ? (
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                ) : (
                  index + 1
                )}
              </div>

              {/* Connector line */}
              {index < steps.length - 1 && (
                <div className={`
                  absolute left-4 top-8 w-0.5 h-6
                  ${getConnectorColor(index)}
                `} />
              )}

              {/* Step content */}
              <div className="ml-4 flex-1">
                <p className={`
                  text-sm font-medium
                  ${stepStatus === 'current' ? 'text-blue-600' : 
                    stepStatus === 'completed' ? 'text-green-600' : 'text-gray-500'}
                `}>
                  {step.title}
                </p>
                <p className="text-xs text-gray-400 mt-1">
                  {step.description}
                </p>
              </div>

              {/* Loading indicator for current step */}
              {stepStatus === 'current' && (
                <div className="ml-2 flex items-center">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                  <div className="ml-2 flex space-x-1">
                    <div className="w-1 h-1 bg-blue-500 rounded-full animate-pulse"></div>
                    <div className="w-1 h-1 bg-blue-500 rounded-full animate-pulse" style={{animationDelay: '0.1s'}}></div>
                    <div className="w-1 h-1 bg-blue-500 rounded-full animate-pulse" style={{animationDelay: '0.2s'}}></div>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default AnalysisProgress;