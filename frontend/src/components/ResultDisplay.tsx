import React from 'react';
import { ProcessResponse, CutResponse } from '../services/api';
import VideoPlayer from './VideoPlayer';
import { downloadClip } from '../services/api';

interface ResultDisplayProps {
  processResult: ProcessResponse;
  cutResult: CutResponse;
  onReset: () => void;
}

const ResultDisplay: React.FC<ResultDisplayProps> = ({ 
  processResult, 
  cutResult, 
  onReset 
}) => {
  const handleDownload = () => {
    const downloadUrl = downloadClip(cutResult.clip_url);
    const link = document.createElement('a');
    link.href = downloadUrl;
    link.download = `hook-${processResult.start_second.toFixed(1)}s.mp4`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="w-full max-w-4xl mx-auto space-y-6">
      {/* Results Header */}
      <div className="text-center">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          Hook Found! 🎯
        </h2>
        <p className="text-gray-600">
          Best 8-second segment found at {processResult.start_second.toFixed(1)}s
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-blue-50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-blue-600">
            {processResult.start_second.toFixed(1)}s
          </div>
          <div className="text-sm text-blue-800">Start Time</div>
        </div>
        
        <div className="bg-green-50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-green-600">
            {(processResult.total_score * 100).toFixed(1)}%
          </div>
          <div className="text-sm text-green-800">Hook Score</div>
        </div>
        
        <div className="bg-purple-50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-purple-600">
            {processResult.duration}s
          </div>
          <div className="text-sm text-purple-800">Duration</div>
        </div>
      </div>

      {/* Video Player */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <VideoPlayer
          videoUrl={downloadClip(cutResult.clip_url)}
          title="Your Hook Video"
          className="w-full"
        />
      </div>

      {/* Action Buttons */}
      <div className="flex flex-col sm:flex-row gap-4 justify-center">
        <button
          onClick={handleDownload}
          className="px-6 py-3 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 transition-colors flex items-center justify-center"
        >
          <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          Download Hook Video
        </button>
        
        <button
          onClick={onReset}
          className="px-6 py-3 bg-gray-600 text-white font-semibold rounded-lg hover:bg-gray-700 transition-colors flex items-center justify-center"
        >
          <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          Process Another Video
        </button>
      </div>

      {/* Score Visualization */}
      <div className="bg-gray-50 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Hook Score Analysis
        </h3>
        <div className="space-y-2">
          {processResult.scores.map((score, index) => (
            <div key={index} className="flex items-center space-x-3">
              <span className="text-sm text-gray-600 w-12">
                {index}s
              </span>
              <div className="flex-1 bg-gray-200 rounded-full h-2">
                <div
                  className={`h-2 rounded-full transition-all duration-300 ${
                    index === Math.floor(processResult.start_second)
                      ? 'bg-green-500'
                      : 'bg-blue-500'
                  }`}
                  style={{ width: `${score * 100}%` }}
                />
              </div>
              <span className="text-xs text-gray-500 w-12 text-right">
                {(score * 100).toFixed(0)}%
              </span>
            </div>
          ))}
        </div>
        <p className="text-xs text-gray-500 mt-2">
          Green bar indicates the selected hook segment
        </p>
      </div>
    </div>
  );
};

export default ResultDisplay;
