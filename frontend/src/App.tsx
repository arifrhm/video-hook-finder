import React from 'react';
import { useVideoWorkflow } from './hooks/useVideoUpload';
import UploadDropzone from './components/UploadDropzone';
import ProgressBar from './components/ProgressBar';
import ResultDisplay from './components/ResultDisplay';

function App() {
  const {
    videoId,
    processResult,
    cutResult,
    loading,
    error,
    progress,
    status,
    startWorkflow,
    resetWorkflow,
  } = useVideoWorkflow();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Video Hook Finder
          </h1>
          <p className="text-lg text-gray-600">
            Automatically find the most engaging 8-second segment in your videos
          </p>
        </div>

        {/* Main Content */}
        <div className="max-w-4xl mx-auto">
          {!processResult && !cutResult && (
            <div className="space-y-6">
              {/* Upload Area */}
              <div className="bg-white rounded-lg shadow-lg p-6">
                <UploadDropzone
                  onFileSelected={startWorkflow}
                  disabled={loading}
                />
              </div>

              {/* Progress Bar */}
              {loading && (
                <div className="bg-white rounded-lg shadow-lg p-6">
                  <ProgressBar
                    progress={progress}
                    loading={loading}
                    status={status}
                  />
                </div>
              )}

              {/* Error Display */}
              {error && (
                <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                  <div className="flex items-center">
                    <svg className="w-5 h-5 text-red-400 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    <div>
                      <h3 className="text-sm font-medium text-red-800">Error</h3>
                      <p className="text-sm text-red-700 mt-1">{error}</p>
                    </div>
                  </div>
                  <button
                    onClick={resetWorkflow}
                    className="mt-3 text-sm text-red-600 hover:text-red-800 underline"
                  >
                    Try again
                  </button>
                </div>
              )}
            </div>
          )}

          {/* Results Display */}
          {processResult && cutResult && (
            <ResultDisplay
              processResult={processResult}
              cutResult={cutResult}
              onReset={resetWorkflow}
            />
          )}
        </div>

        {/* Footer */}
        <div className="text-center mt-12 text-sm text-gray-500">
          <p>
            Powered by AI analysis of motion, audio, and visual content
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;
