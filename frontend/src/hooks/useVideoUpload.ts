import { useState, useCallback, useEffect } from 'react';
import { uploadVideo, processVideo, cutVideo, getTaskStatus, ProcessResponse, TaskStatusResponse } from '../services/api';

export interface VideoWorkflowState {
  videoId: string | null;
  processTaskId: string | null;
  cutTaskId: string | null;
  processResult: any | null;
  cutResult: any | null;
  loading: boolean;
  error: string | null;
  progress: number;
  status: string;
}

export const useVideoWorkflow = () => {
  const [state, setState] = useState<VideoWorkflowState>({
    videoId: null,
    processTaskId: null,
    cutTaskId: null,
    processResult: null,
    cutResult: null,
    loading: false,
    error: null,
    progress: 0,
    status: 'idle',
  });

  const startWorkflow = useCallback(async (file: File) => {
    setState(prev => ({
      ...prev,
      loading: true,
      error: null,
      progress: 0,
      status: 'uploading',
    }));

    try {
      // Step 1: Upload video
      setState(prev => ({ ...prev, progress: 20 }));
      const uploadResult = await uploadVideo(file);
      
      setState(prev => ({
        ...prev,
        videoId: uploadResult.video_id,
        progress: 40,
        status: 'processing',
      }));

      // Step 2: Start background processing
      const processResult = await processVideo(uploadResult.video_id);
      
      setState(prev => ({
        ...prev,
        processTaskId: processResult.task_id,
        progress: 50,
        status: 'processing',
      }));

    } catch (error: any) {
      let errorMessage = 'An unknown error occurred';
      
      if (error.response?.data?.detail) {
        // Handle API error responses
        if (typeof error.response.data.detail === 'string') {
          errorMessage = error.response.data.detail;
        } else if (Array.isArray(error.response.data.detail)) {
          errorMessage = error.response.data.detail.map((err: any) => err.msg).join(', ');
        }
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      // User-friendly error messages
      if (errorMessage.includes('Invalid or corrupted video file')) {
        errorMessage = 'The video file appears to be corrupted or invalid. Please try a different video file.';
      } else if (errorMessage.includes('File too large')) {
        errorMessage = 'The video file is too large. Please upload a video smaller than 100MB.';
      } else if (errorMessage.includes('File is empty')) {
        errorMessage = 'The uploaded file is empty. Please select a valid video file.';
      } else if (errorMessage.includes('File must be a video')) {
        errorMessage = 'Please upload a valid video file (MP4, AVI, MOV, MKV, WebM, etc.).';
      }
      
      setState(prev => ({
        ...prev,
        error: errorMessage,
        loading: false,
        status: 'error',
      }));
    }
  }, []);

  // Polling for task status
  useEffect(() => {
    if (!state.processTaskId) return;

    const pollStatus = async () => {
      try {
        const status = await getTaskStatus(state.processTaskId!);
        
        if (status.status === 'processing') {
          setState(prev => ({
            ...prev,
            progress: status.progress || 50,
            status: 'processing',
          }));
        } else if (status.status === 'completed') {
          setState(prev => ({
            ...prev,
            processResult: status.result,
            progress: 80,
            status: 'cutting',
          }));

          // Start cutting task
          if (status.result) {
            const cutResult = await cutVideo(state.videoId!, status.result.start_second);
            setState(prev => ({
              ...prev,
              cutTaskId: cutResult.task_id,
              progress: 90,
            }));
          }
        } else if (status.status === 'failed') {
          setState(prev => ({
            ...prev,
            error: status.error || 'Processing failed',
            loading: false,
            status: 'error',
          }));
        }
      } catch (error) {
        console.error('Error polling status:', error);
      }
    };

    const interval = setInterval(pollStatus, 2000); // Poll every 2 seconds

    return () => clearInterval(interval);
  }, [state.processTaskId, state.videoId]);

  // Polling for cut task status
  useEffect(() => {
    if (!state.cutTaskId) return;

    const pollCutStatus = async () => {
      try {
        const status = await getTaskStatus(state.cutTaskId!);
        
        if (status.status === 'completed') {
          setState(prev => ({
            ...prev,
            cutResult: status.result,
            progress: 100,
            loading: false,
            status: 'completed',
          }));
        } else if (status.status === 'failed') {
          setState(prev => ({
            ...prev,
            error: status.error || 'Cutting failed',
            loading: false,
            status: 'error',
          }));
        }
      } catch (error) {
        console.error('Error polling cut status:', error);
      }
    };

    const interval = setInterval(pollCutStatus, 2000);

    return () => clearInterval(interval);
  }, [state.cutTaskId]);

  const resetWorkflow = useCallback(() => {
    setState({
      videoId: null,
      processTaskId: null,
      cutTaskId: null,
      processResult: null,
      cutResult: null,
      loading: false,
      error: null,
      progress: 0,
      status: 'idle',
    });
  }, []);

  return {
    ...state,
    startWorkflow,
    resetWorkflow,
  };
};
