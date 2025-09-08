import React from 'react';

interface ProgressBarProps {
  progress: number;
  loading: boolean;
  status: string;
  currentStep?: string;
}

const ProgressBar: React.FC<ProgressBarProps> = ({ progress, loading, status, currentStep }) => {
  if (!loading) return null;

  const getStatusMessage = () => {
    switch (status) {
      case 'uploading':
        return 'Uploading video...';
      case 'processing':
        return currentStep || 'Analyzing video in background...';
      case 'cutting':
        return 'Cutting video segment...';
      case 'completed':
        return 'Complete!';
      case 'error':
        return 'Error occurred';
      default:
        return 'Processing...';
    }
  };

  const getStatusColor = () => {
    switch (status) {
      case 'error':
        return 'bg-red-600';
      case 'completed':
        return 'bg-green-600';
      default:
        return 'bg-blue-600';
    }
  };

  return (
    <div className="w-full max-w-md mx-auto">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium text-gray-700">
          {getStatusMessage()}
        </span>
        <span className="text-sm text-gray-500">
          {Math.round(progress)}%
        </span>
      </div>
      
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className={`h-2 rounded-full transition-all duration-300 ease-out ${getStatusColor()}`}
          style={{ width: `${progress}%` }}
        />
      </div>
      
      <div className="mt-2 text-xs text-gray-500">
        {status === 'processing' && 'This may take a few minutes...'}
        {status === 'cutting' && 'Finalizing your video...'}
        {status === 'completed' && 'Your video hook is ready!'}
        {status === 'error' && 'Please try again or contact support'}
      </div>
    </div>
  );
};

export default ProgressBar;
